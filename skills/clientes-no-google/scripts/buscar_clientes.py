#!/usr/bin/env python3
"""Acha empresas locais pelo Google Places API (New) e separa as que mais precisam de ajuda.

Só biblioteca padrão. Subcomandos:
  buscar    (rede)    Text Search de "<nicho> em <cidade>", salva o JSON bruto
  detalhes  (rede)    Place Details de um place_id
  filtrar   (offline) JSON -> CSV com motivo e prioridade (sem site, nota baixa, poucas avaliações)
  resumo    (offline) CSV -> resumo em Markdown com abordagem sugerida

Chave: variável de ambiente GOOGLE_PLACES_API_KEY (nunca no chat, nunca no CSV).
Só dados públicos de empresas. Nada de e-mails pessoais, nada de disparo em massa.
"""

import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://places.googleapis.com/v1"
CAMPOS_BUSCA = ",".join([
    "places.id", "places.displayName", "places.formattedAddress", "places.nationalPhoneNumber",
    "places.websiteUri", "places.rating", "places.userRatingCount", "places.googleMapsUri",
    "places.businessStatus", "places.primaryTypeDisplayName", "nextPageToken",
])
CAMPOS_DETALHES = ("id,displayName,formattedAddress,nationalPhoneNumber,websiteUri,rating,"
                   "userRatingCount,googleMapsUri,businessStatus,primaryTypeDisplayName,"
                   "regularOpeningHours")
COLUNAS = ["prioridade", "motivos", "nome", "categoria", "nota", "avaliacoes", "site",
           "telefone", "endereco", "maps_url", "place_id"]


def erro(msg, codigo=1):
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(codigo)


def chave():
    k = os.environ.get("GOOGLE_PLACES_API_KEY", "").strip()
    if not k:
        erro("defina GOOGLE_PLACES_API_KEY nas configurações do ambiente (não cole a chave no chat).")
    return k


def chamar(metodo, url, mascara, corpo=None):
    headers = {"X-Goog-Api-Key": chave(), "X-Goog-FieldMask": mascara}
    data = None
    if corpo is not None:
        data = json.dumps(corpo).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=metodo, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        corpo_erro = e.read().decode("utf-8", "replace")[:600]
        if e.code == 429:
            erro("cota excedida (HTTP 429). Espere e reduza --paginas.")
        erro(f"HTTP {e.code}: {corpo_erro}")
    except urllib.error.URLError as e:
        erro(f"falha de rede: {e.reason}")


def cmd_buscar(a):
    consulta = f"{a.nicho} em {a.cidade}"
    todos, token = [], None
    for pagina in range(a.paginas):
        corpo = {"textQuery": consulta, "languageCode": "pt-BR", "regionCode": a.regiao,
                 "pageSize": 20}
        if token:
            corpo["pageToken"] = token
        resp = chamar("POST", f"{BASE}/places:searchText", CAMPOS_BUSCA, corpo) or {}
        todos.extend(resp.get("places", []))
        token = resp.get("nextPageToken")
        print(f"página {pagina + 1}: {len(resp.get('places', []))} lugares", file=sys.stderr)
        if not token:
            break
        time.sleep(2)  # ritmo gentil com a API
    with open(a.saida, "w", encoding="utf-8") as f:
        json.dump({"consulta": consulta, "places": todos}, f, ensure_ascii=False, indent=2)
    print(f"{len(todos)} lugares salvos em {a.saida}")


def cmd_detalhes(a):
    url = f"{BASE}/places/{urllib.parse.quote(a.place_id)}?languageCode=pt-BR"
    print(json.dumps(chamar("GET", url, CAMPOS_DETALHES), ensure_ascii=False, indent=2))


def texto(valor):
    if isinstance(valor, dict):
        return valor.get("text", "")
    return valor or ""


def classificar(lugar, nota_max, min_avaliacoes):
    """Devolve (prioridade, motivos). Prioridade maior = mais chance de precisar de ajuda."""
    motivos, pontos = [], 0
    site = (lugar.get("websiteUri") or "").strip()
    nota = lugar.get("rating")
    qtd = lugar.get("userRatingCount") or 0
    if not site:
        motivos.append("sem_site")
        pontos += 3
    elif any(d in site for d in ("instagram.com", "facebook.com", "wa.me", "linktr.ee")):
        motivos.append("site_e_rede_social")
        pontos += 2
    if nota is not None and nota < nota_max:
        motivos.append("nota_baixa")
        pontos += 2
    if qtd < min_avaliacoes:
        motivos.append("poucas_avaliacoes")
        pontos += 1
    return pontos, motivos


def linhas_de(places, nota_max, min_avaliacoes, so_sem_site, incluir_todos):
    vistos, linhas = set(), []
    for p in places:
        pid = p.get("id")
        if not pid or pid in vistos:
            continue
        vistos.add(pid)
        if p.get("businessStatus") not in (None, "OPERATIONAL"):
            continue  # fechada temporária ou definitivamente
        prioridade, motivos = classificar(p, nota_max, min_avaliacoes)
        if so_sem_site and "sem_site" not in motivos:
            continue
        if not motivos and not incluir_todos:
            continue
        linhas.append({
            "prioridade": prioridade,
            "motivos": ";".join(motivos),
            "nome": texto(p.get("displayName")),
            "categoria": texto(p.get("primaryTypeDisplayName")),
            "nota": "" if p.get("rating") is None else p.get("rating"),
            "avaliacoes": p.get("userRatingCount") or 0,
            "site": p.get("websiteUri") or "",
            "telefone": p.get("nationalPhoneNumber") or "",
            "endereco": p.get("formattedAddress") or "",
            "maps_url": p.get("googleMapsUri") or "",
            "place_id": pid,
        })
    linhas.sort(key=lambda r: (-r["prioridade"], r["avaliacoes"]))
    return linhas


def cmd_filtrar(a):
    with open(a.entrada, encoding="utf-8") as f:
        dados = json.load(f)
    places = dados.get("places", dados if isinstance(dados, list) else [])
    linhas = linhas_de(places, a.nota_max, a.min_avaliacoes, a.sem_site, a.todos)
    with open(a.csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS)
        w.writeheader()
        w.writerows(linhas)
    print(f"{len(linhas)} empresas em {a.csv} (de {len(places)} encontradas)")


ABORDAGENS = {
    "sem_site": "Mostrar como clientes procuram '{nicho} perto de mim' e caem no concorrente com site; "
                "oferecer uma página simples com WhatsApp, mapa e horários.",
    "site_e_rede_social": "Elogiar o perfil e mostrar o que um site próprio resolve (aparecer no "
                          "Google, agendamento, cardápio/catálogo) sem depender do algoritmo.",
    "nota_baixa": "Abordar com cuidado: oferecer rotina de pedir avaliação a clientes satisfeitos e "
                  "responder às negativas. Nunca prometer apagar avaliações nem comprar avaliações.",
    "poucas_avaliacoes": "Sugerir um cartão/QR code pedindo avaliação no balcão e no pós-atendimento.",
}


def ler_csv(caminho):
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        linhas = list(csv.DictReader(f))
    faltando = [c for c in ("nome", "motivos", "prioridade") if c not in (linhas[0] if linhas else {})]
    if linhas and faltando:
        erro(f"CSV sem as colunas {faltando}. Gere-o com o subcomando 'filtrar'.")
    return linhas


def cmd_resumo(a):
    linhas = ler_csv(a.csv)
    contagem = {}
    for r in linhas:
        for m in filter(None, r["motivos"].split(";")):
            contagem[m] = contagem.get(m, 0) + 1
    print(f"# Clientes potenciais — {a.nicho}\n")
    print(f"Total na lista: **{len(linhas)}**\n")
    for m, n in sorted(contagem.items(), key=lambda x: -x[1]):
        print(f"- {m.replace('_', ' ')}: {n}")
    print(f"\n## Top {min(a.top, len(linhas))} por prioridade\n")
    for r in linhas[:a.top]:
        nota = r.get("nota") or "sem nota"
        print(f"- **{r['nome']}** — nota {nota} ({r.get('avaliacoes', 0)} avaliações); "
              f"{r['motivos'].replace(';', ', ')}. {r.get('maps_url', '')}")
    print("\n## Abordagem sugerida\n")
    for m in contagem:
        if m in ABORDAGENS:
            print(f"- **{m.replace('_', ' ')}**: {ABORDAGENS[m].format(nicho=a.nicho)}")
    print("\nContato: um por empresa, pelo canal comercial público (telefone/WhatsApp do negócio), "
          "se apresentando e oferecendo sair da lista. Sem disparo em massa.")


def main(argv=None):
    p = argparse.ArgumentParser(prog="buscar_clientes.py",
                                description="Prospecção de empresas locais com Google Places API (New).")
    sub = p.add_subparsers(dest="comando", required=True)

    s = sub.add_parser("buscar", help="(rede) Text Search por nicho + cidade")
    s.add_argument("--nicho", required=True, help="ex.: dentista, pet shop, oficina mecânica")
    s.add_argument("--cidade", required=True, help='ex.: "Campinas, SP"')
    s.add_argument("--paginas", type=int, default=3, help="páginas de até 20 resultados (padrão 3)")
    s.add_argument("--regiao", default="BR")
    s.add_argument("--saida", default="lugares.json")
    s.set_defaults(func=cmd_buscar)

    s = sub.add_parser("detalhes", help="(rede) Place Details de um place_id")
    s.add_argument("--place-id", required=True)
    s.set_defaults(func=cmd_detalhes)

    s = sub.add_parser("filtrar", help="(offline) JSON da busca -> CSV priorizado")
    s.add_argument("--entrada", default="lugares.json")
    s.add_argument("--csv", default="clientes.csv")
    s.add_argument("--nota-max", type=float, default=4.0, help="nota abaixo disso conta como baixa")
    s.add_argument("--min-avaliacoes", type=int, default=20)
    s.add_argument("--sem-site", action="store_true", help="manter só quem não tem site")
    s.add_argument("--todos", action="store_true", help="incluir também quem não tem nenhum motivo")
    s.set_defaults(func=cmd_filtrar)

    s = sub.add_parser("resumo", help="(offline) CSV -> resumo em Markdown com abordagem")
    s.add_argument("--csv", default="clientes.csv")
    s.add_argument("--nicho", default="empresas locais")
    s.add_argument("--top", type=int, default=10)
    s.set_defaults(func=cmd_resumo)

    a = p.parse_args(argv)
    a.func(a)


if __name__ == "__main__":
    main()
