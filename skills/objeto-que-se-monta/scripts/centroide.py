#!/usr/bin/env python3
"""centroide.py — mesma medida do centroide.mjs, para PNG e WebP (precisa de Pillow).

Mede o centro de massa do alfa de cada recorte numa miniatura de 48 px e imprime os
atributos data-cx / data-cy prontos para colar no HTML.

Uso:
    pip install pillow
    python3 centroide.py pecas/*.webp            # tabela + atributos
    python3 centroide.py pecas/*.png --json      # JSON
"""
import argparse
import json
import math
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("Instale o Pillow: pip install pillow")


def medir(caminho: Path, lado: int, limiar: int) -> dict:
    img = Image.open(caminho)
    tem_alfa = img.mode in ("RGBA", "LA", "PA") or (img.mode == "P" and "transparency" in img.info)
    alfa = img.convert("RGBA").getchannel("A")
    w, h = alfa.size
    L, A = lado, max(8, round(lado / (w / h)))
    mini = alfa.resize((L, A), Image.BOX)  # média de caixa, como o navegador
    px = mini.load()
    sx = sy = s = 0.0
    xs, ys = [], []
    for y in range(A):
        for x in range(L):
            a = px[x, y]
            if a > limiar:
                sx += x * a
                sy += y * a
                s += a
                xs.append(x)
                ys.append(y)
    cx = sx / s / L - 0.5 if s else 0.0
    cy = sy / s / A - 0.5 if s else 0.0
    full = alfa.load()
    borda = [full[x, 0] for x in range(w)] + [full[x, h - 1] for x in range(w)]
    borda += [full[0, y] for y in range(h)] + [full[w - 1, y] for y in range(h)]
    borda_opaca = sum(1 for a in borda if a > limiar) / len(borda)
    avisos = []
    if not tem_alfa:
        avisos.append("sem canal alfa: não é um recorte")
    if not s:
        avisos.append("peça vazia (nenhum pixel acima do limiar)")
    if borda_opaca > 0.25:
        avisos.append(f"borda do quadro {round(borda_opaca * 100)}% opaca: o recorte vai aparecer como retângulo")
    concentrica = bool(s) and math.hypot(cx, cy) < 0.04
    if concentrica:
        avisos.append("peça concêntrica: afaste na vertical pela ordem de empilhamento")
    return {
        "arquivo": caminho.name, "largura": w, "altura": h,
        "cx": round(cx, 3), "cy": round(cy, 3), "concentrica": concentrica,
        "caixa": [round(min(xs) / L, 3), round(min(ys) / A, 3), round((max(xs) + 1) / L, 3), round((max(ys) + 1) / A, 3)] if s else None,
        "bordaOpaca": round(borda_opaca, 3),
        "atributos": f'data-cx="{round(cx, 3)}" data-cy="{round(cy, 3)}"',
        "avisos": avisos,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivos", nargs="+", type=Path)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--lado", type=int, default=48)
    ap.add_argument("--limiar", type=int, default=40)
    a = ap.parse_args()
    saida, quadro = [], None
    for arq in a.arquivos:
        try:
            m = medir(arq, a.lado, a.limiar)
        except Exception as e:  # noqa: BLE001
            saida.append({"arquivo": arq.name, "erro": str(e)})
            continue
        if quadro and (quadro != (m["largura"], m["altura"])):
            m["avisos"].append(f"tamanho {m['largura']}×{m['altura']} diferente do primeiro ({quadro[0]}×{quadro[1]}): as peças precisam ser do MESMO quadro")
        quadro = quadro or (m["largura"], m["altura"])
        saida.append(m)
    if a.json:
        print(json.dumps(saida, ensure_ascii=False, indent=2))
        return
    for s in saida:
        if "erro" in s:
            print(f"✗ {s['arquivo']}: {s['erro']}")
            continue
        print(f"{s['arquivo']}  {s['atributos']}" + ("  (concêntrica)" if s["concentrica"] else ""))
        for av in s["avisos"]:
            print(f"   ! {av}")


if __name__ == "__main__":
    main()
