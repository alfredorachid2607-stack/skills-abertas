#!/usr/bin/env python3
"""checar_conformidade.py - pente-fino de publicidade por nicho e LGPD em formulários.

Uso:
  python3 checar_conformidade.py pasta-do-site --nicho psicologia
  python3 checar_conformidade.py index.html --nicho imobiliaria --producao --relatorio conformidade.md
  python3 checar_conformidade.py --listar

Procura (em .html, .js, .json e .md da pasta):
  - número de registro profissional INVENTADO/de exemplo à mostra (CRECI 0000, CRO-XX 00000, OAB/XX 000.000…)
  - registro do conselho do nicho que não aparece em lugar nenhum
  - "a preencher" (ok em demonstração; com --producao vira falha)
  - preço, desconto, grátis, antes e depois, depoimentos e promessas onde o nicho costuma proibir ou restringir
  - promessas que o Código de Defesa do Consumidor não aceita em nenhum nicho (garantido, 100%, o melhor…)
  - formulários sem aviso de privacidade, caixa de consentimento pré-marcada, campos de dado sensível

É um pente-fino por palavras: aponta onde olhar, não substitui ler a norma vigente.
Sai com código 1 se houver FALHA. Só biblioteca padrão; offline.
"""
import argparse
import os
import re
import sys
import unicodedata

SIGLAS = r"(?:CRECI|CRO|CRM|CRMV|CREFITO|CRP|OAB|CRN|CREF|CRBM|COREN|CRF)"
# Severidade por regra: "falha", "aviso" ou None (não se aplica)
NICHOS = {
    "imobiliaria": {"registro": "CRECI", "preco": None, "desconto": None, "gratis": None, "antes_depois": None, "depoimento": None},
    "odontologia": {"registro": "CRO", "preco": "falha", "desconto": "falha", "gratis": "falha", "antes_depois": "aviso", "depoimento": "aviso"},
    "medicina": {"registro": "CRM", "preco": "aviso", "desconto": "falha", "gratis": "aviso", "antes_depois": "aviso", "depoimento": "aviso"},
    "veterinaria": {"registro": "CRMV", "preco": None, "desconto": None, "gratis": "aviso", "antes_depois": None, "depoimento": None},
    "fisioterapia": {"registro": "CREFITO", "preco": "aviso", "desconto": "falha", "gratis": "falha", "antes_depois": "falha", "depoimento": "aviso"},
    "psicologia": {"registro": "CRP", "preco": "falha", "desconto": "falha", "gratis": "falha", "antes_depois": "falha", "depoimento": "aviso"},
    "advocacia": {"registro": "OAB", "preco": "falha", "desconto": "falha", "gratis": "falha", "antes_depois": None, "depoimento": "aviso"},
    "nutricao": {"registro": "CRN", "preco": "aviso", "desconto": "aviso", "gratis": "aviso", "antes_depois": "falha", "depoimento": "aviso"},
    "educacao-fisica": {"registro": "CREF", "preco": None, "desconto": None, "gratis": None, "antes_depois": "aviso", "depoimento": None},
    "estetica": {"registro": None, "preco": "aviso", "desconto": "aviso", "gratis": "aviso", "antes_depois": "aviso", "depoimento": "aviso"},
    "sem-conselho": {"registro": None, "preco": None, "desconto": None, "gratis": None, "antes_depois": None, "depoimento": None},
}
APELIDOS = {"imoveis": "imobiliaria", "corretor": "imobiliaria", "dentista": "odontologia", "clinica-medica": "medicina",
            "pet-shop": "veterinaria", "pet": "veterinaria", "fisioterapia-nutricao": "fisioterapia", "academia": "educacao-fisica",
            "pilates": "fisioterapia", "restaurante": "sem-conselho", "pizzaria": "sem-conselho", "hamburgueria": "sem-conselho",
            "perfumaria": "sem-conselho", "loja": "sem-conselho", "oficina": "sem-conselho", "energia-solar": "sem-conselho",
            "salao": "sem-conselho", "barbearia": "sem-conselho"}

RE_REG_FALSO = re.compile(r"\b" + SIGLAS + r"[\s\-/]*(?:[A-Z]{2})?[\s\-/:nº°.]*(?:\d{2}\s*[/\-]\s*)?(?:0{2,}(?:[.\-/]0+)*(?!\d)|X{3,}|123456(?:7|78|789)?(?!\d)|9{4,}(?!\d))", re.I)
RE_PREENCHER = re.compile(r"\b" + SIGLAS + r"[^<\n]{0,20}a preencher", re.I)
REGRAS_TEXTO = {
    "preco": (re.compile(r"R\$\s*\d|a partir de\s*R\$|\bpre[cç]os?\b|\bvalores?\s+(?:da|do|das|dos)\s+(?:consulta|sess[aã]o|servi[cç]o)", re.I), "preço/valor anunciado"),
    "desconto": (re.compile(r"\bdescontos?\b|\bpromo[cç][aãõ]o|\boff\b|% de desconto|black friday|parcel(?:e|amos|amento)", re.I), "desconto, promoção ou parcelamento"),
    "gratis": (re.compile(r"\bgr[aá]tis\b|\bgratuit[ao]s?\b|avalia[cç][aã]o gratuita|consulta gratuita|primeira (?:consulta|sess[aã]o) (?:gr[aá]tis|free)", re.I), "gratuidade como chamariz"),
    "antes_depois": (re.compile(r"antes\s*(?:e|x|/|&)\s*depois", re.I), "antes e depois"),
    "depoimento": (re.compile(r"\bdepoimentos?\b|o que (?:dizem|nossos (?:clientes|pacientes) dizem)|\bavalia[cç][oõ]es de (?:clientes|pacientes)", re.I), "depoimentos"),
}
RE_PROMESSA = re.compile(r"resultado garantido|garantimos (?:o )?resultado|\b100\s?% (?:garantid|eficaz|seguro|natural)|cura definitiva|\bsem dor\b|o melhor (?:da cidade|do brasil|do estado)|\bn[uú]mero 1\b|\bn[ºo°]\.?\s?1 (?:da|do|em)\b|(?:perca|emagre[cç]a) \d+\s?kg|ganhe (?:sua|a) (?:causa|a[cç][aã]o)", re.I)
RE_SENSIVEL = re.compile(r"name=[\"']?(cpf|rg|diagnostic\w*|doenca\w*|doença\w*|religi\w*|orientac\w*|raca|etnia|medicament\w*|queixa\w*)", re.I)


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def texto_visivel(html):
    """Remove <script>/<style> e tags; mantém as quebras de linha para numerar."""
    h = re.sub(r"<(script|style)\b.*?</\1>", lambda m: "\n" * m.group(0).count("\n"), html, flags=re.S | re.I)
    h = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), h, flags=re.S)
    return re.sub(r"<[^>]+>", " ", h)


def strings_js(js):
    """Mantém só o conteúdo de strings (o que pode virar texto na página)."""
    out = []
    for nl, linha in enumerate(js.split("\n"), 1):
        partes = re.findall(r"\"([^\"\\]*(?:\\.[^\"\\]*)*)\"|'([^'\\]*(?:\\.[^'\\]*)*)'|`([^`]*)`", linha)
        out.append(" ".join(a or b or c for a, b, c in partes))
    return "\n".join(out)


def arquivos(alvo):
    if os.path.isfile(alvo):
        yield alvo
        return
    for base, pastas, nomes in os.walk(alvo):
        pastas[:] = [p for p in pastas if p not in ("node_modules", ".git") and not p.startswith(".")]
        for n in sorted(nomes):
            if os.path.splitext(n)[1].lower() in (".html", ".htm", ".js", ".json", ".md", ".txt"):
                yield os.path.join(base, n)


def main():
    ap = argparse.ArgumentParser(description="Pente-fino de publicidade por nicho e LGPD em formulários.")
    ap.add_argument("alvo", nargs="?")
    ap.add_argument("--nicho", help="nicho/conselho (use --listar)")
    ap.add_argument("--producao", action="store_true", help="'a preencher' e dados de exemplo viram falha")
    ap.add_argument("--relatorio", help="grava o relatório em .md")
    ap.add_argument("--listar", action="store_true")
    a = ap.parse_args()
    if a.listar:
        print("nichos:", ", ".join(NICHOS))
        print("apelidos:", ", ".join(f"{k}->{v}" for k, v in APELIDOS.items()))
        return 0
    if not a.alvo or not a.nicho:
        ap.error("informe o alvo e --nicho (ou --listar)")
    nicho = APELIDOS.get(a.nicho, a.nicho)
    if nicho not in NICHOS:
        sys.exit(f"nicho desconhecido: {a.nicho}. Use --listar.")
    regra = NICHOS[nicho]

    falhas, avisos, infos = [], [], []
    viu_registro = False
    forms = 0
    for arq in arquivos(a.alvo):
        rel = os.path.relpath(arq, a.alvo if os.path.isdir(a.alvo) else os.path.dirname(arq) or ".")
        if rel.upper().startswith(("README", "LICENSE")) or "/referencias/" in "/" + rel:
            continue
        bruto = open(arq, encoding="utf-8", errors="replace").read()
        ext = os.path.splitext(arq)[1].lower()
        if ext in (".html", ".htm"):
            texto = texto_visivel(bruto)
            texto += "\n" + strings_js("\n".join(re.findall(r"<script\b[^>]*>(.*?)</script>", bruto, flags=re.S | re.I)))
        elif ext == ".js":
            texto = strings_js(bruto)
        else:
            texto = bruto
        for nl, linha in enumerate(texto.split("\n"), 1):
            trecho = " ".join(linha.split())[:120]
            if not trecho:
                continue
            onde = f"`{rel}:{nl}` {trecho}"
            if RE_REG_FALSO.search(linha):
                falhas.append(f"registro profissional de exemplo à mostra — {onde} (use '<sigla> a preencher' ou esconda até o cliente informar)")
            if RE_PREENCHER.search(linha):
                (falhas if a.producao else infos).append(f"registro 'a preencher' — {onde}")
                viu_registro = True
            if regra["registro"] and re.search(r"\b" + regra["registro"] + r"[\s\-/]*(?:[A-Z]{2})?[\s\-/:nº°.]*\d", linha, re.I) and not RE_REG_FALSO.search(linha):
                viu_registro = True
            for chave, (rx, nome) in REGRAS_TEXTO.items():
                sev = regra.get(chave)
                if sev and rx.search(linha):
                    (falhas if sev == "falha" else avisos).append(f"{nome} ({nicho}) — {onde}")
            if RE_PROMESSA.search(linha):
                avisos.append(f"promessa/superlativo arriscado (CDC e conselhos) — {onde}")
        # formulários (LGPD)
        if ext in (".html", ".htm"):
            for m in re.finditer(r"<form\b.*?</form>", bruto, flags=re.S | re.I):
                forms += 1
                bloco = m.group(0)
                depois = bruto[m.end(): m.end() + 600]
                nl = bruto[: m.start()].count("\n") + 1
                if not re.search(r"privacidade|lgpd|dados pessoais|seus dados|tratamento de dados", sem_acento(bloco + depois), re.I):
                    falhas.append(f"formulário sem aviso de privacidade/uso dos dados — `{rel}:{nl}` (ver referencias/lgpd-formularios.md)")
                for cb in re.finditer(r"<input\b[^>]*type=[\"']?checkbox[^>]*>", bloco, flags=re.I):
                    if re.search(r"\schecked\b", cb.group(0), re.I):
                        falhas.append(f"caixa de consentimento pré-marcada — `{rel}:{nl}` {cb.group(0)[:90]}")
                for s in RE_SENSIVEL.finditer(bloco):
                    avisos.append(f"campo '{s.group(1)}' no formulário: é mesmo necessário? (dado sensível/excessivo) — `{rel}:{nl}`")

    if regra["registro"] and not viu_registro:
        avisos.append(f"o registro {regra['registro']} não aparece no site: mostre '<{regra['registro']}> nº …' do responsável (ou '{regra['registro']} a preencher' na demonstração)")

    out = [f"# Conformidade · nicho: {nicho}", "", f"Alvo: `{a.alvo}` · formulários: {forms}" + (" · modo produção" if a.producao else ""), "",
           "> Pente-fino por palavras. Confira a norma vigente do conselho (referencias/conselhos.md) antes de publicar.", ""]
    out += [f"## Falhas ({len(falhas)})"] + ([f"- {x}" for x in dict.fromkeys(falhas)] or ["- nenhuma"])
    out += ["", f"## Avisos ({len(avisos)})"] + ([f"- {x}" for x in dict.fromkeys(avisos)] or ["- nenhum"])
    out += ["", f"## Informações ({len(infos)})"] + ([f"- {x}" for x in dict.fromkeys(infos)] or ["- nenhuma"])
    out += ["", f"**Resultado: {'REPROVADO' if falhas else 'APROVADO (revise os avisos)'}**"]
    texto = "\n".join(out)
    print(texto)
    if a.relatorio:
        open(a.relatorio, "w", encoding="utf-8").write(texto + "\n")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
