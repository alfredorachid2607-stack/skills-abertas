#!/usr/bin/env python3
"""vazamento_de_modelo.py - acha restos de outro nicho num site gerado a partir de um molde.

Uso:
  python3 vazamento_de_modelo.py pasta-do-site --nicho imobiliaria
  python3 vazamento_de_modelo.py pasta --nicho pizzaria --extra "Nome do cliente anterior,11999990000"
  python3 vazamento_de_modelo.py pasta --nicho oficina --permitir "chapa" --relatorio vazamento.md
  python3 vazamento_de_modelo.py --listar                # nichos e grupos da lista

O que procura:
  1. Palavras de OUTROS nichos (lista configurável em referencias/palavras-por-nicho.json,
     ou --lista outro.json) em HTML, CSS, JS, JSON, SVG e TXT: textos, ids, classes,
     nomes de variáveis (camelCase e BEM são quebrados), comentários e nomes de arquivo.
  2. Palavras extras (--extra): nome, telefone, domínio ou @ do cliente anterior.
  3. Imagens/mídias referenciadas que não existem e arquivos de mídia que ninguém usa.
  4. preload/fetchpriority de imagem que só aparece no próprio preload (download jogado fora).
  5. Mais de um bloco :root e marcadores "TROCAR" ainda no site.

Sai com código 1 se achar vazamento de palavra ou mídia quebrada.
Só biblioteca padrão do Python; funciona offline.
"""
import argparse
import json
import os
import re
import sys
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
LISTA_PADRAO = os.path.join(AQUI, "..", "referencias", "palavras-por-nicho.json")
EXT_TEXTO = {".html", ".htm", ".css", ".js", ".mjs", ".json", ".svg", ".txt", ".webmanifest", ".xml"}
EXT_MIDIA = {".webp", ".png", ".jpg", ".jpeg", ".gif", ".avif", ".svg", ".mp4", ".webm", ".mp3", ".ogg", ".woff2", ".ico"}
RE_MIDIA = re.compile(r"[\w%@()\-./]+?\.(?:webp|png|jpe?g|gif|avif|svg|mp4|webm|mp3|ogg|woff2|ico)\b", re.I)


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def normalizar(linha):
    """'planoSeringas mini--dente Tratamentos' -> 'plano seringas mini dente tratamentos'."""
    s = re.sub(r"([a-zà-ÿ0-9])([A-ZÀ-Þ])", r"\1 \2", linha)
    s = sem_acento(s).lower()
    s = re.sub(r"[_\-./#\\:]+", " ", s)
    return s


def padrao(palavra):
    p = sem_acento(palavra).lower().strip()
    prefixo = p.endswith("*")
    p = p.rstrip("*")
    corpo = r"\s+".join(re.escape(x) for x in re.split(r"[\s\-]+", p) if x)
    return re.compile(r"(?<![a-z0-9])" + corpo + (r"[a-z0-9]*" if prefixo else r"(?![a-z0-9])"))


def carregar_lista(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def palavras_permitidas(lista, nicho, usa_extra):
    cfg = lista["nichos"].get(nicho)
    if cfg is None:
        sys.exit(f"Nicho '{nicho}' não está na lista. Use --listar, ou acrescente-o no JSON.")
    grupos = set(cfg.get("usa", [])) | set(usa_extra)
    ok = {sem_acento(w).lower() for w in cfg.get("palavras", [])}
    for g in grupos:
        ok |= {sem_acento(w).lower() for w in lista["grupos"].get(g, [])}
    return ok, grupos


def proibidas(lista, nicho, permitidas, permitir_extra):
    """[(palavra, origem, regex)] de outros nichos e grupos não usados."""
    saida, vistas = [], set()
    perm = permitidas | {sem_acento(w).lower() for w in permitir_extra}
    for outro, cfg in lista["nichos"].items():
        if outro == nicho:
            continue
        for w in cfg.get("palavras", []):
            k = sem_acento(w).lower()
            if k in perm or k in vistas:
                continue
            vistas.add(k)
            saida.append((w, f"nicho {outro}", padrao(w)))
    for g, palavras in lista["grupos"].items():
        for w in palavras:
            k = sem_acento(w).lower()
            if k in perm or k in vistas:
                continue
            vistas.add(k)
            saida.append((w, f"grupo {g} (não usado por este nicho)", padrao(w)))
    return saida


def arquivos_do_site(raiz, ignorar):
    for base, pastas, nomes in os.walk(raiz):
        pastas[:] = [p for p in pastas if p not in ("node_modules", ".git", ".claude") and not p.startswith(".")]
        for n in sorted(nomes):
            caminho = os.path.join(base, n)
            rel = os.path.relpath(caminho, raiz)
            if any(re.search(i, rel) for i in ignorar):
                continue
            yield caminho, rel


def main():
    ap = argparse.ArgumentParser(description="Acha restos de outro nicho num site gerado de molde.")
    ap.add_argument("site", nargs="?", help="pasta do site")
    ap.add_argument("--nicho", help="nicho alvo (o que o site DEVE ser)")
    ap.add_argument("--lista", default=LISTA_PADRAO, help="JSON de palavras por nicho")
    ap.add_argument("--usa", default="", help="grupos extras que este site usa, separados por vírgula (ex.: agendamento)")
    ap.add_argument("--extra", default="", help="palavras proibidas extras, separadas por vírgula (cliente anterior, telefone…)")
    ap.add_argument("--permitir", default="", help="palavras liberadas neste site, separadas por vírgula")
    ap.add_argument("--ignorar", action="append", default=[], help="regex de caminho a ignorar (pode repetir)")
    ap.add_argument("--relatorio", help="grava o relatório em .md")
    ap.add_argument("--listar", action="store_true", help="mostra nichos e grupos da lista")
    args = ap.parse_args()

    lista = carregar_lista(args.lista)
    if args.listar:
        for n, cfg in lista["nichos"].items():
            print(f"{n:24s} usa: {', '.join(cfg.get('usa', [])) or '-'}")
        print("\ngrupos:", ", ".join(lista["grupos"]))
        return 0
    if not args.site or not args.nicho:
        ap.error("informe a pasta do site e --nicho (ou use --listar)")

    sep = lambda s: [x.strip() for x in s.split(",") if x.strip()]
    permitidas, grupos = palavras_permitidas(lista, args.nicho, sep(args.usa))
    regras = proibidas(lista, args.nicho, permitidas, sep(args.permitir))
    for w in sep(args.extra):
        regras.append((w, "extra (--extra)", padrao(w) if not w.isdigit() else re.compile(re.escape(w))))

    achados = []           # (rel, linha, palavra, origem, trecho)
    refs = {}              # nome de mídia -> set de arquivos que citam
    linhas_preload = {}    # nome de mídia -> nº de citações em linhas de preload
    roots, trocar = 0, []
    midias = {}            # basename -> rel
    textos = 0

    for caminho, rel in arquivos_do_site(args.site, args.ignorar):
        ext = os.path.splitext(rel)[1].lower()
        nome_norm = normalizar(rel)
        for w, origem, rx in regras:
            if rx.search(nome_norm):
                achados.append((rel, 0, w, origem, "(nome do arquivo)"))
        if ext in EXT_MIDIA:
            midias.setdefault(os.path.basename(rel).lower(), rel)
        if ext not in EXT_TEXTO:
            continue
        textos += 1
        try:
            conteudo = open(caminho, encoding="utf-8").read()
        except UnicodeDecodeError:
            continue
        if ext == ".svg" and len(conteudo) > 200_000:
            continue
        if ext == ".css" or ext in (".html", ".htm"):
            roots += len(re.findall(r"(?:^|[{};\s]):root\s*\{", re.sub(r"/\*.*?\*/", "", conteudo, flags=re.S)))
        for nl, linha in enumerate(conteudo.split("\n"), 1):
            if len(linha) > 4000:          # minificado: corta para não travar
                linha = linha[:4000]
            if "TROCAR" in linha:
                trocar.append(f"{rel}:{nl}")
            for m in RE_MIDIA.finditer(linha):
                if m.group(0).startswith(("http://", "https://", "//")):
                    continue
                base = os.path.basename(m.group(0)).lower()
                refs.setdefault(base, set()).add(rel)
                if re.search(r"rel=[\"']?preload|fetchpriority", linha, re.I):
                    linhas_preload[base] = linhas_preload.get(base, 0) + 1
            norm = normalizar(linha)
            for w, origem, rx in regras:
                if rx.search(norm):
                    achados.append((rel, nl, w, origem, linha.strip()[:140]))

    # mídia
    quebradas = sorted(b for b in refs if b not in midias and not b.startswith("data:"))
    sobras = sorted(rel for b, rel in midias.items() if b not in refs and not rel.lower().endswith(".ico"))
    preload_inutil = []
    for b, n in linhas_preload.items():
        total = 0
        for caminho, rel in arquivos_do_site(args.site, args.ignorar):
            if os.path.splitext(rel)[1].lower() in EXT_TEXTO:
                try:
                    total += open(caminho, encoding="utf-8").read().lower().count(b)
                except UnicodeDecodeError:
                    pass
        if total <= n:
            preload_inutil.append(b)

    out = [f"# Vazamento de modelo · nicho alvo: {args.nicho}", "",
           f"Pasta: `{args.site}` · {textos} arquivo(s) de texto · grupos aceitos: {', '.join(sorted(grupos)) or 'nenhum'}", ""]
    out.append(f"## Palavras de outro nicho ({len(achados)})")
    if achados:
        por_palavra = {}
        for a in achados:
            por_palavra.setdefault((a[2], a[3]), []).append(a)
        for (w, origem), itens in sorted(por_palavra.items(), key=lambda x: -len(x[1])):
            out.append(f"- **{w}** ({origem}) · {len(itens)}x")
            for rel, nl, _, _, trecho in itens[:6]:
                out.append(f"  - `{rel}:{nl}` {trecho}")
            if len(itens) > 6:
                out.append(f"  - … e mais {len(itens) - 6}")
    else:
        out.append("- nenhuma")
    out += ["", f"## Mídia referenciada que não existe ({len(quebradas)})"] + ([f"- `{q}` (citada em {', '.join(sorted(refs[q]))})" for q in quebradas] or ["- nenhuma"])
    out += ["", f"## Mídia que ninguém usa — provável sobra do nicho anterior ({len(sobras)})"] + ([f"- `{s}`" for s in sobras] or ["- nenhuma"])
    out += ["", f"## preload/fetchpriority de imagem usada só ali ({len(preload_inutil)})"] + ([f"- `{p}`" for p in preload_inutil] or ["- nenhum"])
    out += ["", "## Outros avisos"]
    out.append(f"- blocos `:root`: {roots}" + (" ← junte num só" if roots > 1 else ""))
    out.append(f"- marcadores TROCAR: {len(trocar)}" + (f" (ex.: {', '.join(trocar[:5])}) ← confira com a skill dados-do-cliente" if trocar else ""))
    reprovado = bool(achados or quebradas)
    out += ["", f"**Resultado: {'REPROVADO' if reprovado else 'APROVADO'}** — {len(achados)} palavra(s) de outro nicho, {len(quebradas)} mídia(s) quebrada(s), {len(sobras)} sobra(s)."]
    texto = "\n".join(out)
    print(texto)
    if args.relatorio:
        with open(args.relatorio, "w", encoding="utf-8") as f:
            f.write(texto + "\n")
    return 1 if reprovado else 0


if __name__ == "__main__":
    sys.exit(main())
