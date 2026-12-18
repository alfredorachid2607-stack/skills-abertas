#!/usr/bin/env python3
"""Lista o que está instalado no Claude Code: agentes, skills, comandos, plugins e servidores MCP.

Somente leitura. Lê apenas o cabeçalho (frontmatter) dos arquivos .md e o nome/descrição dos
manifestos de plugin. Não abre arquivos de configuração: servidores MCP vêm de `claude mcp list`.

Uso:
  python3 inventario.py                 # Markdown
  python3 inventario.py --json          # JSON
  python3 inventario.py --raiz ./proj   # outro projeto
"""

import argparse
import json
import os
import sys

MAX_DESC = 160


def frontmatter(caminho):
    """Lê name/description do bloco --- ... --- no começo do arquivo (sem dependências)."""
    dados = {}
    try:
        with open(caminho, encoding="utf-8", errors="replace") as f:
            primeira = f.readline()
            if primeira.strip() != "---":
                return dados
            chave_atual = None
            for _ in range(80):
                linha = f.readline()
                if not linha or linha.strip() == "---":
                    break
                if not linha.startswith((" ", "\t")) and ":" in linha:
                    chave, valor = linha.split(":", 1)
                    chave_atual = chave.strip()
                    dados[chave_atual] = valor.strip().strip('"').strip("'")
                elif chave_atual and linha.strip():
                    dados[chave_atual] = (dados[chave_atual] + " " + linha.strip()).strip()
    except OSError:
        pass
    return dados


def curto(texto):
    texto = " ".join((texto or "").split())
    for marcador in (">-", "|-", ">", "|"):  # escalares YAML dobrados/literais
        if texto == marcador or texto.startswith(marcador + " "):
            texto = texto[len(marcador):].strip()
            break
    return texto if len(texto) <= MAX_DESC else texto[:MAX_DESC - 1] + "…"


def item(tipo, nome, descricao, origem):
    return {"tipo": tipo, "nome": nome, "descricao": curto(descricao), "origem": origem}


def varrer_base(base, origem, saida):
    """base = uma pasta .claude (ou a raiz de um plugin)."""
    pasta = os.path.join(base, "agents")
    if os.path.isdir(pasta):
        for arq in sorted(os.listdir(pasta)):
            if arq.endswith(".md"):
                fm = frontmatter(os.path.join(pasta, arq))
                saida.append(item("agente", fm.get("name") or arq[:-3], fm.get("description"), origem))
    pasta = os.path.join(base, "skills")
    if os.path.isdir(pasta):
        for d in sorted(os.listdir(pasta)):
            skill_md = os.path.join(pasta, d, "SKILL.md")
            if os.path.isfile(skill_md):
                fm = frontmatter(skill_md)
                saida.append(item("skill", fm.get("name") or d, fm.get("description"), origem))
    pasta = os.path.join(base, "commands")
    if os.path.isdir(pasta):
        for raiz, _dirs, arqs in os.walk(pasta):
            for arq in sorted(arqs):
                if arq.endswith(".md"):
                    rel = os.path.relpath(os.path.join(raiz, arq), pasta)[:-3].replace(os.sep, ":")
                    fm = frontmatter(os.path.join(raiz, arq))
                    saida.append(item("comando", "/" + rel, fm.get("description"), origem))


def varrer_plugins(pasta_plugins, saida, limite_profundidade=6):
    if not os.path.isdir(pasta_plugins):
        return
    vistos = set()
    base_nivel = pasta_plugins.rstrip(os.sep).count(os.sep)
    for raiz, dirs, _arqs in os.walk(pasta_plugins):
        if raiz.count(os.sep) - base_nivel >= limite_profundidade:
            dirs[:] = []
            continue
        dirs[:] = [d for d in dirs if d not in ("node_modules", ".git")]
        manifesto = os.path.join(raiz, ".claude-plugin", "plugin.json")
        if os.path.isfile(manifesto):
            try:
                with open(manifesto, encoding="utf-8") as f:
                    m = json.load(f)
            except (OSError, ValueError):
                m = {}
            nome = m.get("name") or os.path.basename(raiz)
            if nome in vistos:
                continue
            vistos.add(nome)
            saida.append(item("plugin", nome, m.get("description"), raiz))
            varrer_base(raiz, f"plugin:{nome}", saida)
            dirs[:] = []



def inventariar(raiz, home):
    saida = []
    varrer_base(os.path.join(home, ".claude"), "usuário (~/.claude)", saida)
    proj = os.path.join(raiz, ".claude")
    if os.path.abspath(proj) != os.path.abspath(os.path.join(home, ".claude")):
        varrer_base(proj, "projeto (.claude)", saida)
    varrer_plugins(os.path.join(home, ".claude", "plugins"), saida)
    return saida


TITULOS = {"agente": "Agentes (subagents)", "skill": "Skills", "comando": "Comandos (slash commands)",
           "plugin": "Plugins"}


def em_markdown(itens, limite):
    linhas = ["# Inventário do Claude Code", ""]
    for tipo, titulo in TITULOS.items():
        grupo = [i for i in itens if i["tipo"] == tipo]
        linhas.append(f"## {titulo} ({len(grupo)})")
        for i in grupo[:limite]:
            desc = f" — {i['descricao']}" if i["descricao"] else ""
            linhas.append(f"- `{i['nome']}`{desc} [{i['origem']}]")
        if len(grupo) > limite:
            linhas.append(f"- … e mais {len(grupo) - limite} (use --limite ou --json)")
        linhas.append("")
    linhas.append("Servidores MCP e conectores não aparecem aqui: confira com `claude mcp list` "
                  "ou pela lista de ferramentas da sessão (nomes mcp__<servidor>__...).")
    return "\n".join(linhas)


def main(argv=None):
    p = argparse.ArgumentParser(prog="inventario.py",
                                description="Lista agentes, skills, comandos e plugins instalados "
                                            "(somente leitura, sem segredos).")
    p.add_argument("--raiz", default=".", help="pasta do projeto (padrão: atual)")
    p.add_argument("--home", default=os.path.expanduser("~"), help=argparse.SUPPRESS)
    p.add_argument("--json", action="store_true", help="saída em JSON")
    p.add_argument("--limite", type=int, default=60, help="máximo de itens por grupo no Markdown")
    p.add_argument("--filtro", default="", help="só itens cujo nome/descrição contém este texto")
    a = p.parse_args(argv)
    itens = inventariar(os.path.abspath(a.raiz), a.home)
    if a.filtro:
        f = a.filtro.lower()
        itens = [i for i in itens if f in i["nome"].lower() or f in i["descricao"].lower()]
    if a.json:
        json.dump(itens, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        print(em_markdown(itens, a.limite))


if __name__ == "__main__":
    main()
