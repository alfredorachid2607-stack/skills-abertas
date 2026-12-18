#!/usr/bin/env python3
"""checar_tema.py - acha cores fixas fora dos tokens e contrastes ruins.

Uso:
  python3 checar_tema.py estilo.css            # um CSS
  python3 checar_tema.py index.html            # lê os <style> do HTML
  python3 checar_tema.py pasta/ --js           # todos os .css/.html (e .js) da pasta
  python3 checar_tema.py estilo.css --matriz   # contraste de todo token contra os fundos
  python3 checar_tema.py estilo.css --par "--preco:--papel" --relatorio tema.md

O que aponta:
  1. Cor fixa (hex, rgb, hsl, oklch, nome de cor) fora dos blocos de tema
     (:root, html, [data-tema...], .tema-...). Ex.: o gradiente dourado fixo
     no botão que vaza para o nicho seguinte.
  2. Token redefinido com cor fixa dentro de um componente.
  3. Preto ou branco puros como cor sólida de token.
  4. Mais de um bloco :root (CSS em camadas de versões).
  5. Pares de contraste abaixo do mínimo WCAG AA (4,5:1 texto normal,
     3:1 texto grande/ícone), para os papéis padrão da skill, para pares
     pedidos com --par e para regras que declaram color + background.
  6. Com --js: cores fixas dentro de JS (canvas, partículas, sombras).

Sai com código 1 se achar erro (bom para rodar antes de publicar).
Só usa a biblioteca padrão do Python; funciona offline.
"""
import argparse
import colorsys
import os
import re
import sys

# --------------------------------------------------------------------------
# Cores nomeadas do CSS (lista completa) - para reconhecer "gold", "white"...
NOMEADAS = {
    "aliceblue": "f0f8ff", "antiquewhite": "faebd7", "aqua": "00ffff", "aquamarine": "7fffd4",
    "azure": "f0ffff", "beige": "f5f5dc", "bisque": "ffe4c4", "black": "000000",
    "blanchedalmond": "ffebcd", "blue": "0000ff", "blueviolet": "8a2be2", "brown": "a52a2a",
    "burlywood": "deb887", "cadetblue": "5f9ea0", "chartreuse": "7fff00", "chocolate": "d2691e",
    "coral": "ff7f50", "cornflowerblue": "6495ed", "cornsilk": "fff8dc", "crimson": "dc143c",
    "cyan": "00ffff", "darkblue": "00008b", "darkcyan": "008b8b", "darkgoldenrod": "b8860b",
    "darkgray": "a9a9a9", "darkgreen": "006400", "darkgrey": "a9a9a9", "darkkhaki": "bdb76b",
    "darkmagenta": "8b008b", "darkolivegreen": "556b2f", "darkorange": "ff8c00",
    "darkorchid": "9932cc", "darkred": "8b0000", "darksalmon": "e9967a", "darkseagreen": "8fbc8f",
    "darkslateblue": "483d8b", "darkslategray": "2f4f4f", "darkslategrey": "2f4f4f",
    "darkturquoise": "00ced1", "darkviolet": "9400d3", "deeppink": "ff1493",
    "deepskyblue": "00bfff", "dimgray": "696969", "dimgrey": "696969", "dodgerblue": "1e90ff",
    "firebrick": "b22222", "floralwhite": "fffaf0", "forestgreen": "228b22", "fuchsia": "ff00ff",
    "gainsboro": "dcdcdc", "ghostwhite": "f8f8ff", "gold": "ffd700", "goldenrod": "daa520",
    "gray": "808080", "grey": "808080", "green": "008000", "greenyellow": "adff2f",
    "honeydew": "f0fff0", "hotpink": "ff69b4", "indianred": "cd5c5c", "indigo": "4b0082",
    "ivory": "fffff0", "khaki": "f0e68c", "lavender": "e6e6fa", "lavenderblush": "fff0f5",
    "lawngreen": "7cfc00", "lemonchiffon": "fffacd", "lightblue": "add8e6", "lightcoral": "f08080",
    "lightcyan": "e0ffff", "lightgoldenrodyellow": "fafad2", "lightgray": "d3d3d3",
    "lightgreen": "90ee90", "lightgrey": "d3d3d3", "lightpink": "ffb6c1", "lightsalmon": "ffa07a",
    "lightseagreen": "20b2aa", "lightskyblue": "87cefa", "lightslategray": "778899",
    "lightslategrey": "778899", "lightsteelblue": "b0c4de", "lightyellow": "ffffe0",
    "lime": "00ff00", "limegreen": "32cd32", "linen": "faf0e6", "magenta": "ff00ff",
    "maroon": "800000", "mediumaquamarine": "66cdaa", "mediumblue": "0000cd",
    "mediumorchid": "ba55d3", "mediumpurple": "9370db", "mediumseagreen": "3cb371",
    "mediumslateblue": "7b68ee", "mediumspringgreen": "00fa9a", "mediumturquoise": "48d1cc",
    "mediumvioletred": "c71585", "midnightblue": "191970", "mintcream": "f5fffa",
    "mistyrose": "ffe4e1", "moccasin": "ffe4b5", "navajowhite": "ffdead", "navy": "000080",
    "oldlace": "fdf5e6", "olive": "808000", "olivedrab": "6b8e23", "orange": "ffa500",
    "orangered": "ff4500", "orchid": "da70d6", "palegoldenrod": "eee8aa", "palegreen": "98fb98",
    "paleturquoise": "afeeee", "palevioletred": "db7093", "papayawhip": "ffefd5",
    "peachpuff": "ffdab9", "peru": "cd853f", "pink": "ffc0cb", "plum": "dda0dd",
    "powderblue": "b0e0e6", "purple": "800080", "rebeccapurple": "663399", "red": "ff0000",
    "rosybrown": "bc8f8f", "royalblue": "4169e1", "saddlebrown": "8b4513", "salmon": "fa8072",
    "sandybrown": "f4a460", "seagreen": "2e8b57", "seashell": "fff5ee", "sienna": "a0522d",
    "silver": "c0c0c0", "skyblue": "87ceeb", "slateblue": "6a5acd", "slategray": "708090",
    "slategrey": "708090", "snow": "fffafa", "springgreen": "00ff7f", "steelblue": "4682b4",
    "tan": "d2b48c", "teal": "008080", "thistle": "d8bfd8", "tomato": "ff6347",
    "turquoise": "40e0d0", "violet": "ee82ee", "wheat": "f5deb3", "white": "ffffff",
    "whitesmoke": "f5f5f5", "yellow": "ffff00", "yellowgreen": "9acd32",
}

# Propriedades em que um nome de cor nunca é cor (evita falso positivo).
PROPS_SEM_COR = (
    "font-family", "font", "grid-area", "grid-template-areas", "grid-row", "grid-column",
    "animation-name", "animation", "content", "transition-property", "transition",
    "will-change", "counter-reset", "counter-increment", "list-style-type", "view-transition-name",
    "container-name", "quotes", "src",
)

# Pares padrão da skill: (frente, fundo, mínimo, descrição)
PARES_PADRAO = [
    ("--texto", "--papel", 4.5, "texto corrido no claro"),
    ("--texto-2", "--papel", 4.5, "texto secundário no claro"),
    ("--acento-texto", "--papel", 4.5, "palavra de destaque/link no claro"),
    ("--sobre-escuro", "--escuro", 4.5, "texto corrido no escuro"),
    ("--sobre-escuro-2", "--escuro", 4.5, "texto secundário no escuro"),
    ("--metal-claro", "--escuro", 4.5, "destaque em metal no escuro"),
    ("--metal", "--escuro", 3.0, "ícone/fio/título grande em metal no escuro"),
    ("--sobre-metal", "--metal", 4.5, "texto do botão de metal (ponta escura)"),
    ("--sobre-metal", "--metal-claro", 4.5, "texto do botão de metal (ponta clara)"),
]

RE_HEX = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_-])")
RE_FUNC = re.compile(r"\b(rgba?|hsla?|oklch|oklab|lab|lch|hwb)\(\s*([^()]*)\)", re.I)
RE_VAR = re.compile(r"var\(\s*(--[\w-]+)\s*(?:,\s*([^()]*(?:\([^()]*\)[^()]*)*))?\)")
RE_URL = re.compile(r"url\((?:[^()\"']|\"[^\"]*\"|'[^']*')*\)", re.I)
RE_STR = re.compile(r"\"[^\"]*\"|'[^']*'")
RE_NOME = re.compile(r"(?<![\w-])(" + "|".join(sorted(NOMEADAS, key=len, reverse=True)) + r")(?![\w-])", re.I)


# --------------------------------------------------------------------------
# Leitura do CSS
def sem_comentarios(css):
    """Troca comentários por espaços mantendo as quebras de linha (linhas certas)."""
    return re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), css, flags=re.S)


def blocos_style_html(html):
    """Devolve o CSS dos <style> mantendo o número de linha original."""
    saida = []
    for m in re.finditer(r"<style[^>]*>(.*?)</style>", html, flags=re.S | re.I):
        antes = html[: m.start(1)].count("\n")
        saida.append("\n" * antes + m.group(1))
    # atributos style="" também contam como "fora do tema"
    inline = []
    for m in re.finditer(r"\sstyle\s*=\s*\"([^\"]*)\"", html, flags=re.I):
        linha = html[: m.start()].count("\n") + 1
        inline.append((linha, m.group(1)))
    return saida, inline


def declaracoes(css):
    """Varre o CSS e devolve (pilha_de_seletores, propriedade, valor, linha)."""
    css = sem_comentarios(css)
    pilha, buf, inicio_buf = [], [], 0
    i, n, par, aspas = 0, len(css), 0, None
    linha = 1
    linha_buf = 1
    out = []

    def fecha_decl(texto, lin):
        texto = texto.strip()
        if not texto or not pilha or ":" not in texto:
            return
        prop, _, val = texto.partition(":")
        out.append((list(pilha), prop.strip().lower(), val.strip(), lin))

    while i < n:
        c = css[i]
        if c == "\n":
            linha += 1
        if aspas:
            buf.append(c)
            if c == aspas and css[i - 1] != "\\":
                aspas = None
        elif c in "\"'":
            aspas = c
            buf.append(c)
        elif c == "(":
            par += 1
            buf.append(c)
        elif c == ")":
            par = max(0, par - 1)
            buf.append(c)
        elif par == 0 and c == "{":
            pilha.append(" ".join("".join(buf).split()))
            buf = []
        elif par == 0 and c == ";":
            fecha_decl("".join(buf), linha_buf)
            buf = []
        elif par == 0 and c == "}":
            fecha_decl("".join(buf), linha_buf)
            buf = []
            if pilha:
                pilha.pop()
        else:
            if not "".join(buf).strip() and not c.isspace():
                linha_buf = linha
            buf.append(c)
        i += 1
    return out


def e_bloco_de_tema(pilha, extras):
    for sel in pilha:
        for parte in sel.split(","):
            p = parte.strip()
            if p in (":root", "html", ":host") or p.startswith(":root") or p.startswith("html.") \
                    or p.startswith("html[") or p.startswith("[data-tema") or p.startswith(".tema-") \
                    or p.startswith(":root[") or any(p.startswith(e) for e in extras):
                return True
    return False


# --------------------------------------------------------------------------
# Cores
def limpar_valor(val):
    v = RE_URL.sub(" ", val)
    v = RE_STR.sub(" ", v)
    return v


def cores_literais(val, prop=""):
    """Lista de cores fixas escritas no valor (sem contar var())."""
    v = limpar_valor(val)
    v_sem_var = re.sub(r"var\([^()]*\)", " ", v)
    achou = [m.group(0) for m in RE_HEX.finditer(v_sem_var)]
    for m in RE_FUNC.finditer(v_sem_var):
        args = m.group(2)
        if re.match(r"\s*(from\b|var\b)", args) or "var(" in m.group(0):
            continue
        if re.search(r"\d", args):
            achou.append(m.group(0))
    if prop not in PROPS_SEM_COR and not prop.startswith("--fonte") and not prop.startswith("--f-"):
        for m in RE_NOME.finditer(v_sem_var):
            achou.append(m.group(1))
    return achou


def parse_cor(txt):
    """Devolve (r, g, b, a) com r,g,b em 0..255 ou None."""
    t = txt.strip().lower()
    if t in NOMEADAS:
        h = NOMEADAS[t]
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 1.0)
    if t.startswith("#"):
        h = t[1:]
        if len(h) in (3, 4):
            h = "".join(ch * 2 for ch in h)
        if len(h) == 6:
            h += "ff"
        if len(h) != 8 or not re.fullmatch(r"[0-9a-f]{8}", h):
            return None
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16) / 255)
    m = re.fullmatch(r"(rgba?|hsla?)\((.*)\)", t)
    if not m:
        return None
    partes = [p for p in re.split(r"[\s,/]+", m.group(2).strip()) if p]
    if len(partes) < 3:
        return None

    def num(p, escala=1.0):
        if p.endswith("%"):
            return float(p[:-1]) / 100 * escala
        return float(p)

    try:
        a = 1.0
        if len(partes) >= 4:
            a = num(partes[3], 1.0) if partes[3].endswith("%") else float(partes[3])
        if m.group(1).startswith("rgb"):
            r, g, b = (num(p, 255) for p in partes[:3])
            return (r, g, b, a)
        hh = float(re.sub(r"deg$", "", partes[0])) / 360
        s = num(partes[1], 1.0) if partes[1].endswith("%") else float(partes[1]) / 100
        l = num(partes[2], 1.0) if partes[2].endswith("%") else float(partes[2]) / 100
        r, g, b = colorsys.hls_to_rgb(hh % 1, l, s)
        return (r * 255, g * 255, b * 255, a)
    except ValueError:
        return None


def luminancia(rgb):
    def canal(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb[:3]
    return 0.2126 * canal(r) + 0.7152 * canal(g) + 0.0722 * canal(b)


def compor(frente, fundo):
    a = frente[3]
    return tuple(frente[i] * a + fundo[i] * (1 - a) for i in range(3)) + (1.0,)


def contraste(c1, c2):
    if c2[3] < 1:
        c2 = compor(c2, (251, 247, 241, 1.0))  # fundo papel de referência
    if c1[3] < 1:
        c1 = compor(c1, c2)
    l1, l2 = luminancia(c1), luminancia(c2)
    claro, escuro = max(l1, l2), min(l1, l2)
    return (claro + 0.05) / (escuro + 0.05)


def resolver(valor, tokens, profundidade=0):
    """Substitui var(--x) pelos valores dos tokens (recursivo)."""
    if profundidade > 12:
        return valor
    def troca(m):
        nome, reserva = m.group(1), m.group(2)
        if nome in tokens:
            return resolver(tokens[nome], tokens, profundidade + 1)
        return resolver(reserva, tokens, profundidade + 1) if reserva else m.group(0)
    novo = RE_VAR.sub(troca, valor)
    return novo


def cores_do_valor(valor, tokens):
    v = limpar_valor(resolver(valor, tokens))
    cores = []
    for m in RE_HEX.finditer(v):
        cores.append(m.group(0))
    for m in RE_FUNC.finditer(v):
        if m.group(1).lower() in ("rgb", "rgba", "hsl", "hsla"):
            cores.append(m.group(0))
    for m in RE_NOME.finditer(v):
        cores.append(m.group(1))
    return [c for c in (parse_cor(x) for x in cores) if c]


def cor_unica(valor, tokens):
    v = resolver(valor, tokens).strip()
    return parse_cor(v)


def hexa(c):
    return "#%02X%02X%02X" % tuple(int(round(x)) for x in c[:3])


# --------------------------------------------------------------------------
def coletar_arquivos(alvo, com_js):
    if os.path.isfile(alvo):
        return [alvo]
    arqs = []
    for raiz, pastas, nomes in os.walk(alvo):
        pastas[:] = [p for p in pastas if p not in ("node_modules", ".git")]
        for n in sorted(nomes):
            ext = os.path.splitext(n)[1].lower()
            if ext in (".css", ".html", ".htm") or (com_js and ext in (".js", ".mjs")):
                arqs.append(os.path.join(raiz, n))
    return arqs


def eh_neutra(lit):
    c = parse_cor(lit)
    if not c:
        return False
    r, g, b, a = c
    puro = (round(r), round(g), round(b)) in ((0, 0, 0), (255, 255, 255))
    return puro and (a < 1 or lit.lower() in ("transparent",))


def main():
    ap = argparse.ArgumentParser(description="Acha cores fixas fora dos tokens e contrastes ruins.")
    ap.add_argument("alvo", help="arquivo .css/.html ou pasta do site")
    ap.add_argument("--js", action="store_true", help="também procurar cores fixas em .js")
    ap.add_argument("--par", action="append", default=[], help='par extra "--frente:--fundo[:minimo]"')
    ap.add_argument("--matriz", action="store_true", help="contraste de todo token sólido contra --escuro e --papel")
    ap.add_argument("--tema-sel", default="", help="prefixos extras de seletor de tema, separados por vírgula")
    ap.add_argument("--estrito", action="store_true", help="conta preto/branco com transparência (sombras) como erro")
    ap.add_argument("--relatorio", help="grava o relatório em .md")
    args = ap.parse_args()

    extras = [s.strip() for s in args.tema_sel.split(",") if s.strip()]
    arquivos = coletar_arquivos(args.alvo, args.js)
    if not arquivos:
        print("Nenhum arquivo .css/.html encontrado em", args.alvo)
        return 2

    erros, avisos, neutras = [], [], []
    tokens = {}
    roots = 0
    regras_com_par = {}  # (arquivo, seletor) -> [arquivo, linha, seletor, color, background]

    for arq in arquivos:
        texto = open(arq, encoding="utf-8", errors="replace").read()
        ext = os.path.splitext(arq)[1].lower()
        rel = os.path.relpath(arq, args.alvo if os.path.isdir(args.alvo) else os.path.dirname(arq) or ".")
        if ext in (".js", ".mjs"):
            limpo = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), texto, flags=re.S)
            for nl, lin in enumerate(limpo.split("\n"), 1):
                s = lin.split("//")[0] if "://" not in lin else lin
                for m in re.finditer(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b|rgba?\(\s*\d[^)]*\)|hsla?\(\s*\d[^)]*\)", s):
                    if eh_neutra(m.group(0)):
                        continue
                    avisos.append(f"{rel}:{nl} cor fixa no JS `{m.group(0)}` (leia de getComputedStyle(document.documentElement).getPropertyValue('--token'))")
                for m in re.finditer(r"['\"`](\d{1,3}\s*,\s*\d{1,3}\s*,\s*\d{1,3})['\"`]", s):
                    avisos.append(f"{rel}:{nl} trinca RGB fixa no JS `{m.group(1)}` (crie um token --x-rgb)")
            continue
        if ext in (".html", ".htm"):
            blocos, inline = blocos_style_html(texto)
            css_total = blocos
            for lin, estilo in inline:
                for lit in cores_literais(estilo):
                    (neutras if eh_neutra(lit) else erros).append(f"{rel}:{lin} cor fixa em style=\"\" `{lit}`")
        else:
            css_total = [texto]
        for css in css_total:
            roots += len(re.findall(r"(?:^|[{};\s]):root\s*\{", sem_comentarios(css)))
            for pilha, prop, val, lin in declaracoes(css):
                tema = e_bloco_de_tema(pilha, extras)
                sel = " › ".join(pilha)
                if tema:
                    if prop.startswith("--") and not any(p.startswith("@media") or p.startswith("@supports") for p in pilha) \
                            and not any(("data-tema" in p or ".tema-" in p) for p in pilha):
                        tokens[prop] = val
                        c = parse_cor(val.strip())
                        if c and c[3] == 1 and (round(c[0]), round(c[1]), round(c[2])) in ((0, 0, 0), (255, 255, 255)):
                            avisos.append(f"{rel}:{lin} token {prop} é {'preto' if c[0] < 1 else 'branco'} puro `{val}` (use um escuro tingido / um claro papel)")
                    continue
                lits = cores_literais(val, prop)
                for lit in lits:
                    msg = f"{rel}:{lin} `{sel}` {{ {prop}: … `{lit}` … }}"
                    if eh_neutra(lit) and not args.estrito:
                        neutras.append(msg)
                    elif prop.startswith("--"):
                        erros.append(msg + " ← token redefinido com cor fixa fora do tema")
                    else:
                        erros.append(msg)
                if prop in ("color", "background", "background-color"):
                    item = regras_com_par.setdefault((rel, sel), [rel, lin, sel, None, None])
                    if prop == "color":
                        item[3], item[1] = val, lin
                    else:
                        item[4] = val

    if roots > 1:
        avisos.append(f"há {roots} blocos `:root` — junte num só (versões empilhadas confundem qual token vale)")

    # ---------------- contraste
    linhas_contraste = []
    falhas_contraste = []
    pares = list(PARES_PADRAO)
    for p in args.par:
        partes = p.split(":")
        if len(partes) >= 2:
            minimo = float(partes[2]) if len(partes) > 2 else 4.5
            pares.append((partes[0], partes[1], minimo, "par pedido"))
    for frente, fundo, minimo, desc in pares:
        if frente not in tokens or fundo not in tokens:
            continue
        c1, c2 = cor_unica(tokens[frente], tokens), cor_unica(tokens[fundo], tokens)
        if not c1 or not c2:
            continue
        r = contraste(c1, c2)
        ok = r >= minimo
        linhas_contraste.append(f"{'OK  ' if ok else 'FALHA'} {frente} ({hexa(c1)}) sobre {fundo} ({hexa(c2)}): {r:.2f}:1 (mín. {minimo}) — {desc}")
        if not ok:
            falhas_contraste.append(linhas_contraste[-1])

    for rel, lin, sel, cor, fundo in regras_com_par.values():
        if not fundo or not cor:
            continue
        c1 = cor_unica(cor, tokens)
        fundos = cores_do_valor(fundo, tokens)
        if not c1 or not fundos:
            continue
        pior = min(contraste(c1, f) for f in fundos)
        if pior < 4.5:
            msg = f"{rel}:{lin} `{sel}` color {hexa(c1)} sobre fundo da própria regra: {pior:.2f}:1 (mín. 4,5 para texto normal; 3 se for texto grande)"
            falhas_contraste.append(msg)
            linhas_contraste.append("FALHA " + msg)

    matriz = []
    if args.matriz and "--escuro" in tokens and "--papel" in tokens:
        esc, pap = cor_unica(tokens["--escuro"], tokens), cor_unica(tokens["--papel"], tokens)
        for nome in sorted(tokens):
            c = cor_unica(tokens[nome], tokens)
            if not c or not esc or not pap or c[3] < 1:
                continue
            re_, rp = contraste(c, esc), contraste(c, pap)
            def uso(x):
                return "texto" if x >= 4.5 else ("grande/ícone" if x >= 3 else "só decoração")
            matriz.append(f"{nome:22s} {hexa(c)}  no escuro {re_:5.2f} ({uso(re_)})  |  no papel {rp:5.2f} ({uso(rp)})")

    # ---------------- relatório
    out = ["# Checagem de tema", "", f"Alvo: `{args.alvo}` · {len(arquivos)} arquivo(s) · {len(tokens)} token(s) lidos do tema", ""]
    out.append(f"## Erros: cores fixas fora dos tokens ({len(erros)})")
    out += [f"- {e}" for e in erros] or ["- nenhuma"]
    out += ["", f"## Contraste ({len(falhas_contraste)} falha(s))"]
    out += [f"- {l}" for l in linhas_contraste] or ["- nenhum par conhecido encontrado (use os nomes da skill ou --par)"]
    if matriz:
        out += ["", "## Matriz de uso por token", "```"] + matriz + ["```"]
    out += ["", f"## Avisos ({len(avisos)})"] + ([f"- {a}" for a in avisos] or ["- nenhum"])
    out += ["", f"## Preto/branco transparentes (sombras e véus; ok, mas prefira token) ({len(neutras)})"]
    out += [f"- {x}" for x in neutras[:40]] or ["- nenhum"]
    if len(neutras) > 40:
        out.append(f"- … e mais {len(neutras) - 40}")
    total_erros = len(erros) + len(falhas_contraste)
    out += ["", f"**Resultado: {'REPROVADO' if total_erros else 'APROVADO'}** — {len(erros)} cor(es) fixa(s), {len(falhas_contraste)} contraste(s) abaixo do mínimo, {len(avisos)} aviso(s)."]
    texto = "\n".join(out)
    print(texto)
    if args.relatorio:
        with open(args.relatorio, "w", encoding="utf-8") as f:
            f.write(texto + "\n")
    return 1 if total_erros else 0


if __name__ == "__main__":
    sys.exit(main())
