#!/usr/bin/env python3
"""Ferramentas offline do prospector-de-clientes: pontua, confere e exporta a lista de prospecção.

Só biblioteca padrão. Não acessa a internet, não pede chave, não envia nada. Subcomandos:
  modelo     escreve um prospects.json vazio para preencher
  importar   CSV do clientes-no-google -> prospects.json (esqueleto com fonte e sinais públicos)
  pontuar    calcula pontuação e faixa de cada prospect e mostra o ranking
  conferir   checa as regras: linha de saída em toda mensagem, nada de urgência falsa ou promessa,
             nada de CPF, aviso de e-mail pessoal e de dado não verificado
  pipeline   prospects.json -> pipeline.csv (planilha/CRM) + pipeline.md (leitura rápida)
  ics        rascunho de convite (.ics) de 15 min para o DONO importar na agenda dele

Este script só RASCUNHA. Quem envia cada mensagem e cada convite é a pessoa, à mão.
"""

import argparse
import csv
import datetime as dt
import json
import re
import sys
import uuid

SITE_PONTOS = {"nenhum": 25, "so_rede_social": 20, "desatualizado": 15, "ok": 5, "bom": 0}
CELULAR_PONTOS = {"ruim": 20, "ok": 8, "bom": 0}
PONTOS_MAX = 25 + 20 + 15 + 10 + 5 + 5
STATUS = ["novo", "rascunho", "enviado_pelo_dono", "respondeu", "reuniao_marcada",
          "sem_interesse", "descadastrado"]
CANAIS = ["email", "instagram", "whatsapp", "telefone", "visita"]

# Uma destas marcas precisa aparecer em cada mensagem (saída fácil, LGPD).
SAIDA = re.compile(r"n[ãa]o volto a|n[ãa]o (te |lhe )?(escrevo|mando|envio) mais|tiro (seu|o seu|teu) contato"
                   r"|\bSAIR\b|parar de (te |lhe )?escrever|paro de (te |lhe )?escrever", re.I)
PROIBIDAS = [
    (r"s[óo] hoje|[úu]ltimas? vagas?|vagas? limitadas?|[úu]ltima chance|corre que|imperd[íi]vel"
     r"|promo[çc][ãa]o rel[âa]mpago|expira (hoje|amanh[ãa])|antes que acabe", "urgência falsa"),
    (r"garant(o|imos|ido|ia de) .{0,30}(resultado|vendas?|clientes|leads|primeir|topo)"
     r"|primeira p[áa]gina do google|1[ºo°] lugar no google|topo do google", "promessa que ninguém controla"),
    (r"nossos clientes (dizem|amam|aprovam)|j[áa] atendemos (dezenas|centenas|mais de)"
     r"|as maiores imobili[áa]rias", "prova social sem fonte"),
]
NUMERO = re.compile(r"\d+\s?%|\d+x mais", re.I)
CPF = re.compile(r"(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)")
EMAIL_PESSOAL = re.compile(r"@(gmail|hotmail|outlook|live|yahoo|bol|uol|icloud|terra)\.", re.I)

COLUNAS = ["prospect", "cidade", "fonte", "site", "instagram", "pontuacao", "faixa", "gancho",
           "evidencia", "nao_verificado", "canal", "whatsapp", "email_assunto", "email",
           "instagram_dm", "followup_1", "followup_2", "followup_3", "status", "proxima_acao",
           "data_coleta", "apagar_ate"]


def erro(msg, codigo=1):
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(codigo)


def ler(caminho):
    try:
        with open(caminho, encoding="utf-8") as f:
            dados = json.load(f)
    except (OSError, ValueError) as e:
        erro(f"não consegui ler {caminho}: {e}")
    if not isinstance(dados.get("prospects"), list):
        erro("o arquivo precisa ter a lista 'prospects' (gere um com o subcomando 'modelo').")
    return dados


def pontuar(p):
    """Devolve (pontos 0-100, faixa, motivos, nao_verificados). Mais pontos = mais precisa do que você vende."""
    s, pts, motivos, falta = p.get("sinais") or {}, 0, [], []
    site = s.get("site")
    if site in SITE_PONTOS:
        pts += SITE_PONTOS[site]
        if SITE_PONTOS[site]:
            motivos.append(f"site_{site}")
    else:
        falta.append("site")
    tem_site = site not in ("nenhum", "so_rede_social")  # sem site próprio, celular e velocidade não se aplicam
    cel = s.get("celular")
    if cel in CELULAR_PONTOS:
        pts += CELULAR_PONTOS[cel]
        if CELULAR_PONTOS[cel]:
            motivos.append(f"celular_{cel}")
    elif tem_site:
        falta.append("celular")
    vel = s.get("velocidade_mobile")
    if isinstance(vel, (int, float)):
        if vel < 50:
            pts += 15
            motivos.append("lento_no_celular")
        elif vel < 90:
            pts += 7
            motivos.append("velocidade_media")
    elif tem_site:
        falta.append("velocidade_mobile")
    dias = s.get("ultimo_post_dias")
    if isinstance(dias, (int, float)):
        if dias <= 30 and site in ("nenhum", "so_rede_social", "desatualizado"):
            pts += 10
            motivos.append("redes_ativas_site_parado")
        elif dias > 90:
            pts += 5
            motivos.append("redes_paradas")
    else:
        falta.append("ultimo_post_dias")
    nota, qtd = s.get("nota"), s.get("avaliacoes")
    if isinstance(nota, (int, float)):
        if nota < 4.0:
            pts += 5
            motivos.append("nota_baixa")
    else:
        falta.append("nota")
    if isinstance(qtd, int):
        if qtd < 20:
            pts += 5
            motivos.append("poucas_avaliacoes")
    else:
        falta.append("avaliacoes")
    falta += [c for c in (p.get("nao_verificado") or []) if c not in falta]
    nota100 = round(pts * 100 / PONTOS_MAX)
    faixa = "A" if nota100 >= 55 else "B" if nota100 >= 30 else "C"
    if p.get("perfil_ok") is False:
        faixa = "fora_do_perfil"
    return nota100, faixa, motivos, falta


def mensagens_de(p):
    m = p.get("mensagens") or {}
    out = [(k, m.get(k, "")) for k in ("whatsapp", "email", "instagram") if m.get(k)]
    out += [(f"followup_{i}", t) for i, t in enumerate(p.get("followups") or [], 1) if t]
    return out


def conferir(p):
    """Devolve (erros, avisos) de um prospect."""
    erros, avisos, nome = [], [], p.get("nome") or "(sem nome)"
    if not p.get("fonte"):
        erros.append("sem 'fonte' (link público de onde o dado veio)")
    if not p.get("gancho"):
        avisos.append("sem 'gancho' (o fato observado que abre a mensagem)")
    elif not p.get("evidencia"):
        avisos.append("gancho sem 'evidencia' (link ou print onde o fato foi visto)")
    tudo = json.dumps(p, ensure_ascii=False)
    if CPF.search(tudo):
        erros.append("parece haver um CPF no registro: apague (só dados públicos da empresa)")
    for campo in ("email", "contato"):
        if EMAIL_PESSOAL.search(str(p.get(campo) or "")):
            avisos.append(f"'{campo}' parece e-mail pessoal: use só o e-mail comercial que a empresa publicou")
    msgs = mensagens_de(p)
    if not msgs:
        avisos.append("nenhuma mensagem rascunhada ainda")
    for k, t in msgs:
        if not SAIDA.search(t):
            erros.append(f"{k}: falta a linha de saída (ex.: 'se não fizer sentido, me avise que não volto a escrever')")
        for padrao, motivo in PROIBIDAS:
            achou = re.search(padrao, t, re.I)
            if achou:
                erros.append(f"{k}: {motivo} ('{achou.group(0)}')")
        if NUMERO.search(t):
            avisos.append(f"{k}: tem número/percentual; confirme a fonte ou tire")
        if k == "whatsapp" and len(t) > 700:
            avisos.append("whatsapp: longo demais para primeira mensagem (passe de 700 caracteres)")
        if k == "instagram" and len(t) > 500:
            avisos.append("instagram: longo demais para DM (passe de 500 caracteres)")
    if p.get("canal") == "whatsapp" and not p.get("whatsapp_comercial_publicado") and not p.get("opt_in"):
        avisos.append("canal WhatsApp sem 'whatsapp_comercial_publicado' nem 'opt_in': prefira e-mail comercial, "
                      "DM no perfil comercial, ligação ou visita")
    if p.get("status") and p["status"] not in STATUS:
        avisos.append(f"status '{p['status']}' fora da lista {STATUS}")
    if p.get("status") == "descadastrado" and msgs:
        erros.append("descadastrado ainda tem mensagens: apague os rascunhos e não escreva de novo")
    return [f"{nome}: {e}" for e in erros], [f"{nome}: {a}" for a in avisos]


def cmd_modelo(a):
    hoje = dt.date.today().isoformat()
    modelo = {
        "oferta": {"o_que_vendo": "", "cidade_ou_regiao": "", "cliente_ideal": "", "prova_real": "",
                   "link_agenda": "", "horarios": [], "assinatura": ""},
        "prospects": [{
            "nome": "", "cidade": "", "fonte": "", "site": "", "instagram": "", "email": "",
            "canal": "email", "whatsapp_comercial_publicado": False, "opt_in": False, "perfil_ok": True,
            "sinais": {"site": None, "celular": None, "velocidade_mobile": None, "ultimo_post_dias": None,
                       "nota": None, "avaliacoes": None},
            "nao_verificado": [], "gancho": "", "evidencia": "",
            "mensagens": {"whatsapp": "", "email_assunto": "", "email": "", "instagram": ""},
            "followups": ["", "", ""], "status": "novo", "proxima_acao": "", "data_coleta": hoje,
        }],
    }
    with open(a.saida, "w", encoding="utf-8") as f:
        json.dump(modelo, f, ensure_ascii=False, indent=2)
    print(f"modelo em {a.saida}. Sinais: site={list(SITE_PONTOS)}, celular={list(CELULAR_PONTOS)}, "
          "velocidade_mobile=nota do PageSpeed (0-100), ultimo_post_dias, nota, avaliacoes. "
          "Deixe null o que não conferiu.")


def cmd_importar(a):
    try:
        with open(a.csv, encoding="utf-8-sig", newline="") as f:
            linhas = list(csv.DictReader(f))
    except OSError as e:
        erro(f"não consegui ler {a.csv}: {e}")
    hoje, prospects = dt.date.today().isoformat(), []
    for r in linhas:
        site = (r.get("site") or "").strip()
        rede = any(d in site for d in ("instagram.com", "facebook.com", "wa.me", "linktr.ee"))
        nota = r.get("nota") or ""
        try:
            qtd = int(r.get("avaliacoes") or 0)
        except ValueError:
            qtd = None
        prospects.append({
            "nome": r.get("nome", ""), "cidade": a.cidade, "fonte": r.get("maps_url", ""),
            "site": "" if rede else site, "instagram": site if "instagram.com" in site else "",
            "canal": "email", "whatsapp_comercial_publicado": False, "opt_in": False, "perfil_ok": True,
            "sinais": {"site": "nenhum" if not site else "so_rede_social" if rede else None,
                       "celular": None, "velocidade_mobile": None, "ultimo_post_dias": None,
                       "nota": float(nota) if nota else None, "avaliacoes": qtd},
            "nao_verificado": [], "gancho": "", "evidencia": "",
            "mensagens": {"whatsapp": "", "email_assunto": "", "email": "", "instagram": ""},
            "followups": ["", "", ""], "status": "novo", "proxima_acao": "conferir site no celular",
            "data_coleta": hoje,
        })
    with open(a.saida, "w", encoding="utf-8") as f:
        json.dump({"oferta": {}, "prospects": prospects}, f, ensure_ascii=False, indent=2)
    print(f"{len(prospects)} prospects em {a.saida}. Telefone do CSV não foi copiado: "
          "use só o canal comercial que a empresa divulga.")


def cmd_pontuar(a):
    dados = ler(a.entrada)
    linhas = []
    for p in dados["prospects"]:
        n, faixa, motivos, falta = pontuar(p)
        linhas.append((n, faixa, p.get("nome", ""), motivos, falta))
    linhas.sort(key=lambda x: -x[0])
    for n, faixa, nome, motivos, falta in linhas:
        extra = f" | não verificado: {', '.join(falta)}" if falta else ""
        print(f"{n:>3}  {faixa:<14} {nome} | {', '.join(motivos) or 'sem sinal de necessidade'}{extra}")


def cmd_conferir(a):
    dados = ler(a.entrada)
    erros, avisos = [], []
    for p in dados["prospects"]:
        e, w = conferir(p)
        erros += e
        avisos += w
    for w in avisos:
        print(f"AVISO  {w}")
    for e in erros:
        print(f"ERRO   {e}")
    print(f"{len(dados['prospects'])} prospects, {len(erros)} erros, {len(avisos)} avisos")
    sys.exit(1 if erros else 0)


def cmd_pipeline(a):
    dados = ler(a.entrada)
    linhas, bloqueados = [], 0
    for p in dados["prospects"]:
        e, _ = conferir(p)
        if e and not a.mesmo_com_erros:
            bloqueados += 1
            continue
        n, faixa, _, falta = pontuar(p)
        m = p.get("mensagens") or {}
        f = (list(p.get("followups") or []) + ["", "", ""])[:3]
        coleta = p.get("data_coleta") or dt.date.today().isoformat()
        try:
            apagar = (dt.date.fromisoformat(coleta) + dt.timedelta(days=a.reter_dias)).isoformat()
        except ValueError:
            apagar = ""
        linhas.append({
            "prospect": p.get("nome", ""), "cidade": p.get("cidade", ""), "fonte": p.get("fonte", ""),
            "site": p.get("site", ""), "instagram": p.get("instagram", ""), "pontuacao": n, "faixa": faixa,
            "gancho": p.get("gancho", ""), "evidencia": p.get("evidencia", ""),
            "nao_verificado": ", ".join(falta), "canal": p.get("canal", ""),
            "whatsapp": m.get("whatsapp", ""), "email_assunto": m.get("email_assunto", ""),
            "email": m.get("email", ""), "instagram_dm": m.get("instagram", ""),
            "followup_1": f[0], "followup_2": f[1], "followup_3": f[2],
            "status": p.get("status", "novo"), "proxima_acao": p.get("proxima_acao", ""),
            "data_coleta": coleta, "apagar_ate": apagar,
        })
    linhas.sort(key=lambda r: -r["pontuacao"])
    with open(a.csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS)
        w.writeheader()
        w.writerows(linhas)
    oferta = dados.get("oferta") or {}
    md = [f"# Pipeline de prospecção — {oferta.get('cidade_ou_regiao') or 'sem região'}", "",
          f"Oferta: {oferta.get('o_que_vendo') or '-'}  ", f"Cliente ideal: {oferta.get('cliente_ideal') or '-'}", "",
          "Rascunhos. Quem envia é você, um por um, pelo canal indicado.", "",
          "| # | Prospect | Pontos | Faixa | Gancho | Canal | Status |", "|---|---|---|---|---|---|---|"]
    lim = lambda t, k=90: (t[:k - 1] + "…") if len(t) > k else t
    for i, r in enumerate(linhas, 1):
        md.append(f"| {i} | [{r['prospect']}]({r['fonte']}) | {r['pontuacao']} | {r['faixa']} | "
                  f"{lim(r['gancho']).replace('|', '/')} | {r['canal']} | {r['status']} |")
    for r in linhas:
        md += ["", f"## {r['prospect']} ({r['pontuacao']} pontos, faixa {r['faixa']})", "",
               f"- Fonte: {r['fonte']}", f"- Gancho: {r['gancho'] or '-'} (evidência: {r['evidencia'] or '-'})",
               f"- Não verificado: {r['nao_verificado'] or 'nada'}", f"- Apagar até: {r['apagar_ate']} se não virar conversa"]
        for rot, k in (("WhatsApp", "whatsapp"), ("E-mail", "email"), ("DM no Instagram", "instagram_dm"),
                       ("Follow-up 1", "followup_1"), ("Follow-up 2", "followup_2"), ("Follow-up 3", "followup_3")):
            if r[k]:
                titulo = f"{rot} (assunto: {r['email_assunto']})" if k == "email" and r["email_assunto"] else rot
                md += ["", f"**{titulo}**", "", "> " + r[k].replace("\n", "\n> ")]
    with open(a.md, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print(f"{len(linhas)} prospects em {a.csv} e {a.md}"
          + (f"; {bloqueados} ficaram de fora por erro (rode 'conferir')" if bloqueados else ""))


def esc_ics(t):
    return str(t).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def dobra(linha):
    b, partes = linha.encode("utf-8"), []
    while len(b) > 74:
        corte = 74
        while corte > 0 and (b[corte] & 0xC0) == 0x80:
            corte -= 1
        partes.append(b[:corte].decode("utf-8"))
        b = b" " + b[corte:]
    partes.append(b.decode("utf-8"))
    return "\r\n".join(partes)


def cmd_ics(a):
    try:
        inicio = dt.datetime.fromisoformat(a.inicio)
    except ValueError:
        erro("--inicio no formato 2026-12-21T10:00 (hora local) ou com fuso, ex.: 2026-12-21T10:00-03:00")
    if inicio.tzinfo is None:
        h, m = a.fuso.split(":") if ":" in a.fuso else (a.fuso, "0")
        sinal = -1 if h.strip().startswith("-") else 1
        inicio = inicio.replace(tzinfo=dt.timezone(sinal * dt.timedelta(hours=abs(int(h)), minutes=int(m))))
    ini = inicio.astimezone(dt.timezone.utc)
    fim = ini + dt.timedelta(minutes=a.minutos)
    f = lambda d: d.strftime("%Y%m%dT%H%M%SZ")
    desc = a.descricao or f"Conversa de {a.minutos} minutos sobre {a.assunto}."
    if a.link:
        desc += f"\nLink da chamada: {a.link}"
    linhas = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//skills-abertas//prospector-de-clientes//PT-BR",
              "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "BEGIN:VEVENT",
              f"UID:{uuid.uuid4()}@prospector-de-clientes", f"DTSTAMP:{f(dt.datetime.now(dt.timezone.utc))}",
              f"DTSTART:{f(ini)}", f"DTEND:{f(fim)}",
              f"SUMMARY:{esc_ics(a.titulo or f'{a.assunto} | {a.com}')}", f"DESCRIPTION:{esc_ics(desc)}"]
    if a.link:
        linhas += [f"LOCATION:{esc_ics(a.link)}", f"URL:{a.link}"]
    linhas += ["STATUS:TENTATIVE", "TRANSP:OPAQUE", "BEGIN:VALARM", "ACTION:DISPLAY",
               "DESCRIPTION:Lembrete da conversa", "TRIGGER:-PT15M", "END:VALARM", "END:VEVENT", "END:VCALENDAR"]
    with open(a.saida, "w", encoding="utf-8", newline="") as arq:
        arq.write("\r\n".join(dobra(l) for l in linhas) + "\r\n")
    print(f"rascunho em {a.saida}: {inicio.isoformat()} por {a.minutos} min. Importe na SUA agenda, confira "
          "e convide a pessoa por lá. Este arquivo não tem convidados e não envia nada.")


def main(argv=None):
    p = argparse.ArgumentParser(prog="prospector.py",
                                description="Pontua, confere e exporta prospecção. Offline; só rascunha.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("modelo", help="cria um prospects.json para preencher")
    s.add_argument("--saida", default="prospects.json")
    s = sub.add_parser("importar", help="CSV do clientes-no-google -> prospects.json")
    s.add_argument("--csv", required=True)
    s.add_argument("--cidade", default="")
    s.add_argument("--saida", default="prospects.json")
    s = sub.add_parser("pontuar", help="ranking por necessidade (0-100) e faixa A/B/C")
    s.add_argument("--entrada", default="prospects.json")
    s = sub.add_parser("conferir", help="regras de LGPD e de mensagem; sai com código 1 se houver erro")
    s.add_argument("--entrada", default="prospects.json")
    s = sub.add_parser("pipeline", help="gera pipeline.csv e pipeline.md")
    s.add_argument("--entrada", default="prospects.json")
    s.add_argument("--csv", default="pipeline.csv")
    s.add_argument("--md", default="pipeline.md")
    s.add_argument("--reter-dias", type=int, default=90, help="prazo para apagar quem não virou conversa")
    s.add_argument("--mesmo-com-erros", action="store_true", help="inclui prospects que falharam em 'conferir'")
    s = sub.add_parser("ics", help="rascunho de convite de reunião (.ics) para importar na sua agenda")
    s.add_argument("--com", required=True, help="nome da empresa ou da pessoa")
    s.add_argument("--inicio", required=True, help="ex.: 2026-12-21T10:00")
    s.add_argument("--minutos", type=int, default=15)
    s.add_argument("--fuso", default="-03:00", help="usado se --inicio não tiver fuso (Brasília = -03:00)")
    s.add_argument("--assunto", default="site novo")
    s.add_argument("--titulo", default="")
    s.add_argument("--descricao", default="")
    s.add_argument("--link", default="", help="link da chamada (Meet, Zoom) ou da sua página de agenda")
    s.add_argument("--saida", default="reuniao.ics")
    a = p.parse_args(argv)
    {"modelo": cmd_modelo, "importar": cmd_importar, "pontuar": cmd_pontuar, "conferir": cmd_conferir,
     "pipeline": cmd_pipeline, "ics": cmd_ics}[a.cmd](a)


if __name__ == "__main__":
    main()
