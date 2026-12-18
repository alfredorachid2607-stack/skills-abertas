#!/usr/bin/env python3
"""Monta roteiros de prompts de vídeo para anúncios (gancho 3 s, produto, prova, chamada).

Totalmente offline, só biblioteca padrão. NÃO chama a Higgsfield: gera os prompts que você
envia pelo conector/MCP da Higgsfield ou pela API oficial, conforme a documentação.

Subcomandos:
  roteiro       gera as 4 cenas com prompt de vídeo, duração, câmera e texto na tela
  checar-chave  diz se a variável de ambiente da chave existe (sem mostrar o valor)
"""

import argparse
import json
import os
import sys

FORMATOS = {"vertical": "9:16", "quadrado": "1:1", "horizontal": "16:9", "feed": "4:5"}

GANCHOS = {
    "problema": "close-up dramático de {publico} que {dor}, expressão de frustração, luz natural",
    "curiosidade": "objeto inesperado revelado em câmera lenta: {produto} surgindo de {cenario}",
    "resultado": "resultado final impressionante primeiro: {beneficio}, câmera girando ao redor",
    "pergunta": "pessoa olhando direto para a câmera, gesto de pergunta, cenário {cenario}",
}


def cenas(a):
    contexto = {"produto": a.produto, "dor": a.dor or f"sofre com o problema que {a.produto} resolve",
                "beneficio": a.beneficio, "cenario": a.cenario, "publico": a.publico}
    estilo = f"{a.estilo}, {a.cenario}, proporção {FORMATOS[a.formato]}"
    gancho = GANCHOS[a.gancho].format(**contexto)
    total = a.duracao
    d_gancho = 3
    d_chamada = max(2, round(total * 0.15))
    d_prova = max(2, round((total - d_gancho - d_chamada) * 0.4))
    d_produto = max(2, total - d_gancho - d_chamada - d_prova)
    return [
        {"cena": 1, "papel": "gancho", "segundos": d_gancho,
         "prompt": f"{gancho}. Movimento rápido nos primeiros frames, {estilo}",
         "camera": "push-in rápido ou whip pan",
         "texto_na_tela": a.texto_gancho or f"Você ainda {contexto['dor']}?"},
        {"cena": 2, "papel": "produto", "segundos": d_produto,
         "prompt": f"{a.produto} em uso por {a.publico}, mãos interagindo, detalhes do produto em "
                   f"foco, {estilo}",
         "camera": "dolly lateral suave, macro nos detalhes",
         "texto_na_tela": a.beneficio},
        {"cena": 3, "papel": "prova", "segundos": d_prova,
         "prompt": f"antes e depois lado a lado mostrando {a.beneficio}, reação genuína de "
                   f"{a.publico}, {estilo}",
         "camera": "corte seco entre antes e depois, plano médio",
         "texto_na_tela": a.prova or "[prova real: número, depoimento ou demonstração — não inventar]"},
        {"cena": 4, "papel": "chamada", "segundos": d_chamada,
         "prompt": f"{a.produto} em destaque centralizado, fundo limpo, espaço livre para texto, {estilo}",
         "camera": "câmera parada, leve zoom-out",
         "texto_na_tela": a.chamada},
    ]


def cmd_roteiro(a):
    if a.duracao < 9:
        print("ERRO: duração mínima de 9 s para caber gancho, produto, prova e chamada.", file=sys.stderr)
        sys.exit(1)
    resultado = {"produto": a.produto, "formato": FORMATOS[a.formato], "duracao_total_s": a.duracao,
                 "cenas": cenas(a),
                 "observacoes": [
                     "Gere cada cena como um clipe separado e monte na edição: fica mais controlável.",
                     "Use a mesma descrição de personagem/estilo em todas as cenas para manter consistência.",
                     "Texto na tela entra na edição, não no prompt: modelos de vídeo erram letras.",
                     "A prova precisa ser verdadeira (dado, depoimento autorizado ou demonstração real).",
                 ]}
    if a.json:
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
        return
    print(f"# Roteiro — {a.produto} ({FORMATOS[a.formato]}, {a.duracao} s)\n")
    for c in resultado["cenas"]:
        print(f"## Cena {c['cena']} — {c['papel']} ({c['segundos']} s)")
        print(f"- Prompt: {c['prompt']}")
        print(f"- Câmera: {c['camera']}")
        print(f"- Texto na tela: {c['texto_na_tela']}\n")
    print("## Observações")
    for o in resultado["observacoes"]:
        print(f"- {o}")


def cmd_checar_chave(a):
    faltando = []
    for nome in a.nome:
        valor = os.environ.get(nome, "")
        if valor.strip():
            print(f"{nome}: definida ({len(valor)} caracteres)")
        else:
            print(f"{nome}: NÃO definida")
            faltando.append(nome)
    if faltando:
        print("Configure a chave nas configurações do ambiente (não cole no chat).", file=sys.stderr)
        sys.exit(2)


def main(argv=None):
    p = argparse.ArgumentParser(prog="roteiro_anuncio.py",
                                description="Roteiro de prompts de vídeo para anúncios (offline).")
    sub = p.add_subparsers(dest="comando", required=True)
    s = sub.add_parser("roteiro", help="gera as cenas gancho/produto/prova/chamada")
    s.add_argument("--produto", required=True)
    s.add_argument("--beneficio", required=True, help="o resultado principal para o cliente")
    s.add_argument("--publico", default="uma pessoa comum")
    s.add_argument("--dor", default="", help='verbo + problema, ex.: "toma café frio no meio da manhã"')
    s.add_argument("--prova", default="", help="prova real (número, depoimento autorizado)")
    s.add_argument("--chamada", default="Peça já pelo link", help="chamada para ação (CTA)")
    s.add_argument("--cenario", default="ambiente realista e bem iluminado")
    s.add_argument("--estilo", default="fotorrealista, cinematográfico, cores naturais")
    s.add_argument("--gancho", choices=sorted(GANCHOS), default="problema")
    s.add_argument("--texto-gancho", default="")
    s.add_argument("--formato", choices=sorted(FORMATOS), default="vertical")
    s.add_argument("--duracao", type=int, default=15, help="segundos (mín. 9)")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_roteiro)
    s = sub.add_parser("checar-chave", help="confere se a variável da chave existe (não mostra o valor)")
    s.add_argument("--nome", action="append", default=None,
                   help="nome da variável (padrão HIGGSFIELD_API_KEY; repita para várias)")
    s.set_defaults(func=cmd_checar_chave)
    a = p.parse_args(argv)
    if a.comando == "checar-chave" and not a.nome:
        a.nome = ["HIGGSFIELD_API_KEY"]
    a.func(a)


if __name__ == "__main__":
    main()
