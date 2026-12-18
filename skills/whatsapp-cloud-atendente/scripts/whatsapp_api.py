#!/usr/bin/env python3
"""Atendente pela WhatsApp Cloud API oficial (Meta), só com biblioteca padrão.

- Opt-in obrigatório: mensagem de modelo (template) só sai para quem está na lista de opt-in
  e não pediu para sair.
- Resposta livre só dentro da janela de 24 h desde a última mensagem do cliente.
- Nada é enviado sem --confirmar.

Variáveis de ambiente (nunca no chat):
  WHATSAPP_TOKEN            token de acesso (usuário do sistema)
  WHATSAPP_PHONE_NUMBER_ID  ID do número remetente
  WHATSAPP_WABA_ID          ID da conta WhatsApp Business (para listar modelos)
  WHATSAPP_APP_SECRET       segredo do app (validar assinatura do webhook)
  WHATSAPP_VERIFY_TOKEN     texto combinado para verificar o webhook
  WHATSAPP_GRAPH_VERSION    ex. v23.0 (conferir a versão atual)
  WHATSAPP_OPTIN_CSV        caminho da lista de opt-in (padrão ./optin.csv)
  WHATSAPP_LOG              caminho do log de mensagens recebidas (padrão ./mensagens.jsonl)
"""

import argparse
import csv
import hashlib
import hmac
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

JANELA_S = 24 * 3600
PALAVRAS_SAIDA = {"parar", "pare", "sair", "stop", "cancelar", "descadastrar"}
OPTIN_CSV = os.environ.get("WHATSAPP_OPTIN_CSV", "optin.csv")
LOG = os.environ.get("WHATSAPP_LOG", "mensagens.jsonl")
COLUNAS_OPTIN = ["telefone", "optin_em", "origem", "optout_em"]


def erro(msg, codigo=1):
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(codigo)


def env(nome):
    v = os.environ.get(nome, "").strip()
    if not v:
        erro(f"defina {nome} nas configurações do ambiente (não cole o valor no chat).")
    if nome.endswith("_ID") and not re.fullmatch(r"\d{1,40}", v):
        erro(f"{nome} deve conter só dígitos.")
    return v


def abrir_privado(caminho, modo):
    """Opt-in e log têm telefone e conversa de clientes (dados pessoais): arquivo só do dono (600)."""
    flags = os.O_WRONLY | os.O_CREAT | (os.O_APPEND if modo == "a" else os.O_TRUNC)
    return os.fdopen(os.open(caminho, flags, 0o600), modo, encoding="utf-8", newline="")


def agora_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ------------------------------------------------------------ telefone e opt-in

def normalizar(telefone, pais="55"):
    """Só dígitos, com código do país. '(11) 98888-7777' -> '5511988887777'."""
    d = re.sub(r"\D", "", telefone or "")
    if d.startswith("00"):
        d = d[2:]
    if pais == "55" and len(d) in (10, 11):
        d = "55" + d
    if not 10 <= len(d) <= 15:
        erro(f"telefone inválido: {telefone!r}")
    return d


def variantes(numero):
    """No Brasil, o wa_id do webhook às vezes vem sem o 9 do celular. Trata os dois como o mesmo."""
    v = {numero}
    if numero.startswith("55") and len(numero) == 13 and numero[4] == "9":
        v.add(numero[:4] + numero[5:])
    elif numero.startswith("55") and len(numero) == 12 and numero[4] in "6789":
        v.add(numero[:4] + "9" + numero[4:])
    return v


def ler_optin():
    if not os.path.exists(OPTIN_CSV):
        return {}
    with open(OPTIN_CSV, encoding="utf-8", newline="") as f:
        return {r["telefone"]: r for r in csv.DictReader(f)}


def gravar_optin(tabela):
    with abrir_privado(OPTIN_CSV, "w") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS_OPTIN)
        w.writeheader()
        for r in tabela.values():
            w.writerow({c: r.get(c, "") for c in COLUNAS_OPTIN})


def tem_optin(numero):
    t = ler_optin()
    regs = [t[v] for v in variantes(numero) if v in t]
    if any(r.get("optout_em") for r in regs):
        return False
    return any(r.get("optin_em") for r in regs)


def registrar_optout(numero):
    t = ler_optin()
    r = t.get(numero, {"telefone": numero, "optin_em": "", "origem": ""})
    r["optout_em"] = agora_iso()
    t[numero] = r
    gravar_optin(t)


def cmd_optin_adicionar(a):
    if not a.origem.strip():
        erro("informe --origem: onde e como a pessoa aceitou receber mensagens.")
    n = normalizar(a.telefone)
    t = ler_optin()
    for v in variantes(n):  # novo consentimento substitui registros antigos (inclusive opt-out)
        t.pop(v, None)
    t[n] = {"telefone": n, "optin_em": agora_iso(), "origem": a.origem.strip(), "optout_em": ""}
    gravar_optin(t)
    print(f"opt-in registrado para {n} ({a.origem.strip()})")


def cmd_optout(a):
    n = normalizar(a.telefone)
    registrar_optout(n)
    print(f"{n} marcado como opt-out: não receberá modelos.")


def cmd_optin_listar(_a):
    for r in ler_optin().values():
        estado = "SAIU" if r.get("optout_em") else "ativo"
        print(f"{r['telefone']}\t{estado}\t{r.get('origem', '')}\t{r.get('optin_em', '')}")


# ------------------------------------------------------------ janela de 24 h

def ultima_entrada(numero):
    """Timestamp (epoch) da última mensagem recebida desse número, segundo o log do webhook."""
    if not os.path.exists(LOG):
        return None
    ultimo = None
    with open(LOG, encoding="utf-8") as f:
        for linha in f:
            try:
                m = json.loads(linha)
            except ValueError:
                continue
            if m.get("de") in variantes(numero):
                ts = int(m.get("timestamp") or 0)
                ultimo = max(ultimo or 0, ts)
    return ultimo


def janela_aberta(numero, agora=None):
    ts = ultima_entrada(numero)
    if ts is None:
        return None
    return (agora or time.time()) - ts < JANELA_S


# ------------------------------------------------------------ API

def api(metodo, caminho, corpo=None):
    token = env("WHATSAPP_TOKEN")
    versao = os.environ.get("WHATSAPP_GRAPH_VERSION", "v23.0").strip()
    if not re.fullmatch(r"v\d+\.\d+", versao):
        erro("WHATSAPP_GRAPH_VERSION deve ter o formato vNN.N (ex.: v23.0).")
    url = f"https://graph.facebook.com/{versao}/{caminho}"
    data = json.dumps(corpo).encode() if corpo is not None else None
    req = urllib.request.Request(url, data=data, method=metodo,
                                 headers={"Authorization": f"Bearer {token}",
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            info = json.loads(e.read().decode("utf-8")).get("error", {})
        except ValueError:
            info = {}
        dica = ""
        if info.get("code") == 131047:
            dica = " (janela de 24 h fechada: use um modelo aprovado)"
        erro(f"HTTP {e.code}: {info.get('message', '')} (code {info.get('code')}){dica}")
    except urllib.error.URLError as e:
        erro(f"falha de rede: {e.reason}")


def montar_modelo(para, nome, idioma, variaveis):
    corpo = {"messaging_product": "whatsapp", "to": para, "type": "template",
             "template": {"name": nome, "language": {"code": idioma}}}
    if variaveis:
        corpo["template"]["components"] = [{
            "type": "body",
            "parameters": [{"type": "text", "text": v} for v in variaveis]}]
    return corpo


def montar_texto(para, texto, responder_a=None):
    corpo = {"messaging_product": "whatsapp", "recipient_type": "individual", "to": para,
             "type": "text", "text": {"body": texto, "preview_url": False}}
    if responder_a:
        corpo["context"] = {"message_id": responder_a}
    return corpo


def enviar(corpo, confirmar):
    if not confirmar:
        print("=== PRÉVIA — nada foi enviado ===")
        print(json.dumps(corpo, ensure_ascii=False, indent=2))
        print("\nMostre ao usuário. Só depois do 'pode enviar', rode de novo com --confirmar.")
        return
    pid = env("WHATSAPP_PHONE_NUMBER_ID")
    r = api("POST", f"{pid}/messages", corpo)
    ids = [m.get("id") for m in r.get("messages", [])]
    print(json.dumps({"enviado": True, "ids": ids}, indent=2))


def cmd_modelos(_a):
    waba = env("WHATSAPP_WABA_ID")
    r = api("GET", f"{waba}/message_templates?fields=name,language,status,category&limit=100")
    for t in r.get("data", []):
        print(f"{t.get('name')}\t{t.get('language')}\t{t.get('status')}\t{t.get('category')}")


def cmd_enviar_modelo(a):
    n = normalizar(a.para)
    if not tem_optin(n):
        erro(f"{n} não tem opt-in ativo. Registre o consentimento com 'optin-adicionar' (com a origem) "
             "antes de enviar qualquer modelo. Não há atalho para isso.", codigo=4)
    enviar(montar_modelo(n, a.modelo, a.idioma, a.variavel), a.confirmar)


def cmd_responder(a):
    n = normalizar(a.para)
    aberta = janela_aberta(n)
    if aberta is False:
        erro("a última mensagem desse cliente tem mais de 24 h: resposta livre não é permitida. "
             "Use 'enviar-modelo' (se houver opt-in).", codigo=5)
    if aberta is None:
        print("Aviso: não achei mensagem desse número no log; se a janela de 24 h estiver fechada "
              "a API vai recusar.", file=sys.stderr)
    enviar(montar_texto(n, a.texto, a.responder_a), a.confirmar)


def cmd_marcar_lida(a):
    if not re.fullmatch(r"[\w.=+/-]{1,200}", a.mensagem_id):
        erro("id de mensagem inválido.")
    pid = env("WHATSAPP_PHONE_NUMBER_ID")
    print(json.dumps(api("POST", f"{pid}/messages", {"messaging_product": "whatsapp",
                                                    "status": "read", "message_id": a.mensagem_id})))


def cmd_caixa(a):
    if not os.path.exists(LOG):
        print("Sem mensagens no log ainda.")
        return
    por_numero = {}
    with open(LOG, encoding="utf-8") as f:
        for linha in f:
            try:
                m = json.loads(linha)
            except ValueError:
                continue
            por_numero.setdefault(m.get("de"), []).append(m)
    agora = time.time()
    for numero, msgs in por_numero.items():
        ult = max(msgs, key=lambda m: int(m.get("timestamp") or 0))
        resta = JANELA_S - (agora - int(ult.get("timestamp") or 0))
        janela = f"janela aberta ({int(resta // 3600)}h{int(resta % 3600 // 60):02d} restantes)" \
            if resta > 0 else "janela FECHADA"
        print(f"\n{numero} ({ult.get('nome', '')}) — {janela}")
        for m in msgs[-a.ultimas:]:
            print(f"  [{m.get('id')}] {m.get('texto')}")


# ------------------------------------------------------------ webhook

def assinatura_valida(corpo_bytes, cabecalho, segredo):
    if not cabecalho or not cabecalho.startswith("sha256="):
        return False
    esperado = hmac.new(segredo.encode(), corpo_bytes, hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperado, cabecalho.split("=", 1)[1])


def extrair_mensagens(payload):
    saida = []
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            valor = change.get("value", {})
            nomes = {c.get("wa_id"): c.get("profile", {}).get("name", "")
                     for c in valor.get("contacts", [])}
            for m in valor.get("messages", []):
                tipo = m.get("type")
                texto = (m.get("text", {}).get("body") if tipo == "text"
                         else m.get("button", {}).get("text") if tipo == "button"
                         else f"[{tipo}]")
                saida.append({"id": m.get("id"), "de": m.get("from"), "nome": nomes.get(m.get("from"), ""),
                              "timestamp": m.get("timestamp"), "tipo": tipo, "texto": texto})
    return saida


def processar(payload):
    novas = extrair_mensagens(payload)
    with abrir_privado(LOG, "a") as f:
        for m in novas:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
            if (m.get("texto") or "").strip().lower() in PALAVRAS_SAIDA:
                registrar_optout(m["de"])
                print(f"opt-out automático: {m['de']}", file=sys.stderr)
    return novas


class Webhook(BaseHTTPRequestHandler):
    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        token = os.environ.get("WHATSAPP_VERIFY_TOKEN", "")
        if (q.get("hub.mode", [""])[0] == "subscribe" and token
                and hmac.compare_digest(q.get("hub.verify_token", [""])[0], token)):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(q.get("hub.challenge", [""])[0].encode())
        else:
            self.send_response(403)
            self.end_headers()

    def do_POST(self):
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
        except ValueError:
            tamanho = -1
        if not 0 < tamanho <= 1_000_000:
            self.send_response(400 if tamanho <= 0 else 413)
            self.end_headers()
            return
        corpo = self.rfile.read(tamanho)
        if not assinatura_valida(corpo, self.headers.get("X-Hub-Signature-256", ""),
                                 os.environ.get("WHATSAPP_APP_SECRET", "")):
            self.send_response(401)
            self.end_headers()
            return
        try:
            for m in processar(json.loads(corpo.decode("utf-8"))):
                print(f"<- {m['de']} ({m['nome']}): {m['texto']}")
        except ValueError:
            pass
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


def cmd_webhook(a):
    env("WHATSAPP_APP_SECRET")
    env("WHATSAPP_VERIFY_TOKEN")
    print(f"Webhook ouvindo em {a.host}:{a.porta} (exponha por HTTPS). Log: {LOG}")
    HTTPServer((a.host, a.porta), Webhook).serve_forever()


def cmd_processar_arquivo(a):
    with open(a.arquivo, encoding="utf-8") as f:
        for m in processar(json.load(f)):
            print(f"<- {m['de']} ({m['nome']}): {m['texto']}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="whatsapp_api.py",
                                description="WhatsApp Cloud API oficial: modelos com opt-in, respostas na "
                                            "janela de 24 h, webhook. Envio só com --confirmar.")
    sub = p.add_subparsers(dest="comando", required=True)

    s = sub.add_parser("optin-adicionar", help="registra consentimento (com origem)")
    s.add_argument("--telefone", required=True)
    s.add_argument("--origem", required=True, help='ex.: "formulário do site 17/12, caixa marcada"')
    s.set_defaults(func=cmd_optin_adicionar)
    s = sub.add_parser("optout", help="marca que a pessoa pediu para sair")
    s.add_argument("--telefone", required=True)
    s.set_defaults(func=cmd_optout)
    sub.add_parser("optin-listar", help="mostra a lista de opt-in").set_defaults(func=cmd_optin_listar)

    sub.add_parser("modelos", help="lista modelos aprovados da conta").set_defaults(func=cmd_modelos)

    s = sub.add_parser("enviar-modelo", help="envia mensagem de modelo (exige opt-in)")
    s.add_argument("--para", required=True)
    s.add_argument("--modelo", required=True)
    s.add_argument("--idioma", default="pt_BR")
    s.add_argument("--variavel", action="append", default=[], help="{{1}}, {{2}}... na ordem")
    s.add_argument("--confirmar", action="store_true")
    s.set_defaults(func=cmd_enviar_modelo)

    s = sub.add_parser("responder", help="resposta livre (só na janela de 24 h)")
    s.add_argument("--para", required=True)
    s.add_argument("--texto", required=True)
    s.add_argument("--responder-a", help="id da mensagem do cliente (cita a mensagem)")
    s.add_argument("--confirmar", action="store_true")
    s.set_defaults(func=cmd_responder)

    s = sub.add_parser("marcar-lida", help="marca uma mensagem recebida como lida")
    s.add_argument("--mensagem-id", required=True)
    s.set_defaults(func=cmd_marcar_lida)

    s = sub.add_parser("caixa", help="(offline) conversas do log e janela de 24 h de cada uma")
    s.add_argument("--ultimas", type=int, default=5)
    s.set_defaults(func=cmd_caixa)

    s = sub.add_parser("webhook", help="servidor local que recebe mensagens (valida assinatura)")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--porta", type=int, default=8080)
    s.set_defaults(func=cmd_webhook)

    s = sub.add_parser("processar-arquivo", help="(offline) processa um payload de webhook salvo")
    s.add_argument("--arquivo", required=True)
    s.set_defaults(func=cmd_processar_arquivo)

    a = p.parse_args(argv)
    a.func(a)


if __name__ == "__main__":
    main()
