#!/usr/bin/env python3
"""Acha skills, agentes e comandos da biblioteca (biblioteca/skills, biblioteca/agentes, biblioteca/comandos, .claude/agents) sem carregar tudo no contexto.

  buscar.py "site de pizzaria com cardápio"     -> as 8 melhores skills e agentes, com caminho
  buscar.py --ativar nome [nome...]              -> copia a skill para .claude/skills (fica sempre à mão)
  buscar.py --desativar nome [nome...]           -> tira de .claude/skills (continua na biblioteca)
  buscar.py --indice                             -> refaz biblioteca/INDICE.md
Sem dependências."""
import os, re, sys, shutil, unicodedata, pathlib

RAIZ = pathlib.Path(__file__).resolve()
while RAIZ != RAIZ.parent and not (RAIZ / "biblioteca").is_dir():
    RAIZ = RAIZ.parent
BIB_SK, BIB_AG, ATIVAS = RAIZ / "biblioteca/skills", RAIZ / "biblioteca/agentes", RAIZ / ".claude/skills"

def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")

def cab(p):
    try:
        t = p.read_text(encoding="utf-8", errors="ignore")[:4000]
    except OSError:
        return "", ""
    n = re.search(r"^name:\s*(.+)$", t, re.M); d = re.search(r"^description:\s*(.+)$", t, re.M)
    return (n.group(1).strip().strip("\"'") if n else ""), (d.group(1).strip().strip("\"'") if d else "")

def itens():
    for p in sorted(BIB_SK.glob("*/SKILL.md")):
        _, d = cab(p); yield "skill", p.parent.name, d, p
    for base in (RAIZ / ".claude/agents", BIB_AG):
        for p in sorted(base.rglob("*.md")):
            if p.name.upper() == p.name or p.name.startswith(("LICEN", "README")):
                continue
            _, d = cab(p); yield "agente", p.stem, d, p
    for p in sorted((RAIZ / "biblioteca/comandos").rglob("*.md")):
        _, d = cab(p); yield "comando", p.stem, d, p

def buscar(pedido, n=8):
    palavras = [w[:-1] if len(w) > 4 and w.endswith("s") else w for w in re.findall(r"[a-z0-9]+", norm(pedido)) if len(w) > 2]
    res = []
    for tipo, nome, desc, p in itens():
        nn, dd = norm(nome), norm(desc)
        s = sum(3 * (w in nn) + (w in dd) for w in palavras)
        if s:
            res.append((s, tipo, nome, desc[:140], p))
    res.sort(key=lambda r: (-r[0], r[2]))
    sk = [r for r in res if r[1] == "skill"][:n]; ag = [r for r in res if r[1] == "agente"][: max(3, n // 2)]
    cm = [r for r in res if r[1] == "comando"][:3]
    for s, tipo, nome, desc, p in sk + ag + cm:
        print(f"{tipo:6} {s:>2}  {nome}  —  {desc}\n           {p.relative_to(RAIZ)}")
    if not res:
        print("Nada encontrado. Tente outras palavras ou veja biblioteca/INDICE.md.")

def indice():
    linhas = ["# Índice da biblioteca (gerado por carregar-skill/scripts/buscar.py --indice)", "",
              "Só nome e resumo. Para usar: leia o SKILL.md/agente indicado (ou `buscar.py --ativar nome`).", ""]
    atual = None
    for tipo, nome, desc, p in itens():
        if tipo != atual:
            linhas += ["", f"## {dict(skill='Skills', agente='Agentes', comando='Comandos (biblioteca/comandos: leia o .md e siga)')[tipo]}", ""]; atual = tipo
        linhas.append(f"- {nome}: {desc[:110]}")
    (RAIZ / "biblioteca/INDICE.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("índice:", len(linhas), "linhas")

def ativar(nomes, liga=True):
    for n in nomes:
        src, dst = BIB_SK / n, ATIVAS / n
        if liga:
            if not (src / "SKILL.md").is_file():
                print("não existe na biblioteca:", n); continue
            shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst); print("ativada:", n)
        else:
            if dst.is_dir() and n != "carregar-skill":
                shutil.rmtree(dst); print("desativada:", n)

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__)
    elif a[0] == "--indice": indice()
    elif a[0] == "--ativar": ativar(a[1:])
    elif a[0] == "--desativar": ativar(a[1:], False)
    else: buscar(" ".join(a))
