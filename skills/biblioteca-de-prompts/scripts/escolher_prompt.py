#!/usr/bin/env python3
"""Escolhe, na biblioteca de prompts, o prompt que combina com um pedido em texto.

Uso:
    python3 escolher_prompt.py "quero criar um site de perfume"
    python3 escolher_prompt.py --json "site para minha pizzaria"
    python3 escolher_prompt.py --pasta /caminho/prompts --n 5 "advogado trabalhista"

Funciona offline e sem dependências. Lê o cabeçalho (entre linhas ---) de cada .md em
prompts/<assunto>/ (titulo, assunto, tipo, palavras-chave, uso). Se não achar cabeçalhos,
lê o prompts/INDICE.md. Normaliza acentos, pontua o pedido pelas palavras-chave, pelo título
e pelo nome do arquivo, e devolve os melhores com caminho e pontuação.

Onde procura a pasta prompts/: --pasta, depois a variável PROMPTS_DIR, depois subindo a partir
da pasta atual e, por fim, subindo a partir deste script.

Licença: MIT (original do escritório).
"""
import argparse
import json
import os
import re
import sys
import unicodedata

FORA = {"INDICE.md", "LEIA.md", "README.md"}

# Palavras que não ajudam a escolher (artigos, preposições e verbos de pedido).
VAZIAS = set("""
a o as os um uma uns umas de da do das dos d em no na nos nas num numa para pra pro por pelo pela
com sem e ou que se ao aos à às meu minha meus minhas seu sua nosso nossa eu voce você me mim
quero queria gostaria preciso precisa fazer faz faca faça criar crie cria montar monte monta
desenvolver construir gerar novo nova site sites pagina página web online landing um uma tipo
favor ajuda ajudar ideia algo coisa bem muito mais
""".split())


def sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def raiz(palavra: str) -> str:
    """Reduz plural simples do português (cafés -> cafe, pães -> pao, animais -> animal)."""
    if len(palavra) > 4 and palavra.endswith(("oes", "aes")):
        return palavra[:-3] + "ao"
    if len(palavra) > 4 and palavra.endswith("ais"):
        return palavra[:-2] + "l"
    if len(palavra) > 3 and palavra.endswith("s") and not palavra.endswith("ss"):
        return palavra[:-1]
    return palavra


def fichas(texto: str, tirar_vazias: bool = True) -> list:
    texto = sem_acento(texto.lower())
    texto = re.sub(r"[^a-z0-9]+", " ", texto)
    out = []
    for p in texto.split():
        if tirar_vazias and p in VAZIAS:
            continue
        out.append(raiz(p))
    return out


def parecidas(a: str, b: str) -> bool:
    """Quase iguais: prefixo comum de pelo menos 90% da menor (odontologia ~ odontologica)."""
    if a == b:
        return True
    menor = min(len(a), len(b))
    if menor < 5:
        return False
    comum = 0
    for x, y in zip(a, b):
        if x != y:
            break
        comum += 1
    return comum >= max(5, 0.9 * menor)


def lista(valor: str) -> list:
    valor = valor.strip()
    if valor.startswith("[") and valor.endswith("]"):
        valor = valor[1:-1]
    return [v.strip().strip("\"'") for v in re.split(r"[,;]", valor) if v.strip().strip("\"'")]


def ler_cabecalho(caminho: str) -> dict:
    with open(caminho, encoding="utf-8") as fh:
        bruto = fh.read().replace("\r\n", "\n").lstrip("\ufeff")
    m = re.match(r"---\n(.*?)\n---", bruto, re.S)
    if not m:
        return {}
    campos = {}
    for linha in m.group(1).split("\n"):
        kv = re.match(r"\s*([^:#]+?)\s*:\s*(.*)$", linha)
        if kv:
            chave = sem_acento(kv.group(1).strip().lower()).replace(" ", "-").replace("_", "-")
            campos[chave] = kv.group(2).strip().strip("\"'")
    return campos


def achar_pasta(indicada: str = "") -> str:
    candidatas = []
    if indicada:
        candidatas.append(indicada)
    if os.environ.get("PROMPTS_DIR"):
        candidatas.append(os.environ["PROMPTS_DIR"])
    for inicio in (os.getcwd(), os.path.dirname(os.path.abspath(__file__))):
        atual = inicio
        while True:
            candidatas.append(os.path.join(atual, "prompts"))
            pai = os.path.dirname(atual)
            if pai == atual:
                break
            atual = pai
    for c in candidatas:
        if os.path.isfile(os.path.join(c, "INDICE.md")) or os.path.isfile(os.path.join(c, "LEIA.md")):
            return os.path.abspath(c)
    return ""


def carregar(pasta: str) -> list:
    itens = []
    for base, _, arquivos in os.walk(pasta):
        for nome in sorted(arquivos):
            if not nome.endswith(".md") or nome in FORA:
                continue
            caminho = os.path.join(base, nome)
            cab = ler_cabecalho(caminho)
            if not cab:
                continue
            itens.append({
                "caminho": os.path.relpath(caminho, pasta),
                "titulo": cab.get("titulo", nome),
                "assunto": cab.get("assunto", ""),
                "tipo": cab.get("tipo", ""),
                "uso": cab.get("uso", "privado") or "privado",
                "palavras": lista(cab.get("palavras-chave", "")),
            })
    if itens:
        return itens
    return carregar_indice(os.path.join(pasta, "INDICE.md"))


def carregar_indice(arquivo: str) -> list:
    """Plano B: lê o INDICE.md gerado por ferramentas/prompts_indice.py."""
    if not os.path.isfile(arquivo):
        return []
    itens, atual = [], None
    with open(arquivo, encoding="utf-8") as fh:
        for linha in fh:
            m = re.match(r"- \*\*(.+?)\*\* — `(.+?)`", linha)
            if m:
                atual = {"caminho": m.group(2), "titulo": m.group(1), "assunto": m.group(2).split("/")[0],
                         "tipo": "", "uso": "privado", "palavras": []}
                itens.append(atual)
                continue
            if atual is None:
                continue
            m = re.match(r"\s+- tipo: (.*?) · uso: (.*?) ·", linha)
            if m:
                atual["tipo"], atual["uso"] = m.group(1), m.group(2)
            m = re.match(r"\s+- palavras-chave: (.*)", linha)
            if m:
                atual["palavras"] = lista(m.group(1))
    return itens


def generico(item: dict) -> bool:
    return "generic" in sem_acento(item["tipo"].lower())


def pontuar(pedido: str, item: dict) -> tuple:
    pf = fichas(pedido)
    if not pf:
        return 0.0, []
    texto_pedido = " " + " ".join(pf) + " "
    pontos, motivos = 0.0, []
    for chave in item["palavras"]:
        kf = fichas(chave)
        if not kf:
            continue
        if " " + " ".join(kf) + " " in texto_pedido:
            ganho = 3.0 + 1.5 * (len(kf) - 1)
            motivos.append(chave)
        elif len(kf) == 1 and any(parecidas(kf[0], p) for p in pf):
            ganho = 2.0
            motivos.append(chave + "~")
        else:
            achou = sum(1 for k in kf if any(parecidas(k, p) for p in pf))
            ganho = 1.0 * achou / len(kf)
        pontos += ganho
    titulo = set(fichas(item["titulo"]))
    arquivo = set(fichas(os.path.splitext(os.path.basename(item["caminho"]))[0].replace("-", " ")))
    pontos += min(3, sum(1 for p in set(pf) if p in titulo)) * 1.0
    pontos += sum(1 for p in set(pf) if p in arquivo) * 1.0
    return round(pontos, 2), motivos


def escolher(pedido: str, itens: list, n: int = 3) -> list:
    notas = []
    for item in itens:
        pontos, motivos = pontuar(pedido, item)
        notas.append({**item, "pontuacao": pontos, "motivos": motivos, "reserva": False})
    melhor_especifico = max([x["pontuacao"] for x in notas if not generico(x)] or [0])
    if melhor_especifico < 3:
        # Nenhum prompt de nicho combinou de verdade: o genérico vai para o topo.
        for x in notas:
            if generico(x):
                x["pontuacao"] = round(x["pontuacao"] + 3.0, 2)
                x["reserva"] = True
    notas.sort(key=lambda x: (-x["pontuacao"], x["caminho"]))
    com_ponto = [x for x in notas if x["pontuacao"] > 0]
    return (com_ponto or notas[:1])[:n]


def main() -> int:
    ap = argparse.ArgumentParser(description="Escolhe o prompt da biblioteca que combina com o pedido.")
    ap.add_argument("pedido", nargs="+", help="o pedido em texto, como a pessoa escreveu")
    ap.add_argument("--pasta", default="", help="pasta prompts/ (padrão: procura sozinho)")
    ap.add_argument("--n", type=int, default=3, help="quantos resultados no máximo (padrão 3; prompts sem ponto não aparecem)")
    ap.add_argument("--json", action="store_true", help="saída em JSON")
    args = ap.parse_args()

    pasta = achar_pasta(args.pasta)
    if not pasta:
        print("Não achei a pasta prompts/ (com INDICE.md ou LEIA.md). Use --pasta.", file=sys.stderr)
        return 2
    itens = carregar(pasta)
    if not itens:
        print(f"Nenhum prompt com cabeçalho em {pasta}.", file=sys.stderr)
        return 2
    pedido = " ".join(args.pedido)
    melhores = escolher(pedido, itens, args.n)

    if args.json:
        print(json.dumps({"pedido": pedido, "pasta": pasta, "resultados": [
            {"caminho": os.path.join(pasta, x["caminho"]), "relativo": x["caminho"], "titulo": x["titulo"],
             "pontuacao": x["pontuacao"], "uso": x["uso"], "reserva_generica": x["reserva"],
             "combinou": x["motivos"]} for x in melhores]}, ensure_ascii=False, indent=2))
        return 0

    print(f"Pedido: {pedido}")
    for i, x in enumerate(melhores, 1):
        marca = " (genérico, nenhum nicho combinou)" if x["reserva"] else ""
        print(f"{i}. {x['pontuacao']:>5}  {os.path.join(pasta, x['caminho'])}  [uso: {x['uso']}]{marca}")
        print(f"         {x['titulo']}")
        if x["motivos"]:
            print(f"         combinou: {', '.join(x['motivos'][:6])}")
    if melhores and melhores[0]["pontuacao"] == 0:
        print("Nenhum prompt combinou. Pergunte à pessoa o assunto ou siga sem prompt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
