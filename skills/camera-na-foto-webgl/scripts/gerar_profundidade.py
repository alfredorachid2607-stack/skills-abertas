#!/usr/bin/env python3
"""gerar_profundidade.py — gera o mapa de profundidade (claro = perto) de uma foto, no seu computador.

Usa o modelo Depth Anything V2 Small (licença Apache-2.0, ~100 MB, roda em CPU).
Atenção: as versões Base e Large do Depth Anything V2 têm licença NÃO comercial (CC-BY-NC-4.0);
para site de cliente use a Small (padrão aqui) ou o MiDaS (MIT).

Instalação (uma vez):
    python3 -m venv .venv && . .venv/bin/activate
    pip install torch --index-url https://download.pytorch.org/whl/cpu
    pip install transformers pillow numpy

Uso:
    python3 gerar_profundidade.py sala.webp                 # cria sala-p.webp ao lado
    python3 gerar_profundidade.py fotos/*.webp --desfoque 4 --largura 1600
    python3 gerar_profundidade.py foto.jpg --modelo Intel/dpt-hybrid-midas   # alternativa MIT

O mapa sai em tons de cinza de 8 bits, do mesmo tamanho (ou largura) da foto, com
contraste esticado entre os percentis 2 e 98 e um desfoque leve (bordas macias = sem rasgos no shader).
"""
import argparse
import sys
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fotos", nargs="+", type=Path)
    ap.add_argument("--modelo", default="depth-anything/Depth-Anything-V2-Small-hf")
    ap.add_argument("--largura", type=int, default=0, help="redimensiona a saída para esta largura (0 = igual à foto)")
    ap.add_argument("--desfoque", type=float, default=3.0, help="raio do desfoque gaussiano em px (0 = sem)")
    ap.add_argument("--gama", type=float, default=1.0, help="<1 puxa o meio para perto, >1 para longe")
    ap.add_argument("--inverter", action="store_true", help="use se o modelo devolver claro = longe")
    ap.add_argument("--sufixo", default="-p")
    ap.add_argument("--formato", choices=["webp", "png"], default="webp")
    a = ap.parse_args()

    try:
        import numpy as np
        from PIL import Image, ImageFilter
        from transformers import pipeline
    except ImportError as e:
        sys.exit(f"Falta dependência ({e.name}). Veja a instalação no topo deste arquivo.")

    estimar = pipeline("depth-estimation", model=a.modelo, device=-1)  # CPU; troque para 0 se tiver GPU

    for caminho in a.fotos:
        foto = Image.open(caminho).convert("RGB")
        r = estimar(foto)
        d = r["predicted_depth"]
        d = d.squeeze().cpu().numpy().astype("float32")
        # volta ao tamanho da foto (o modelo trabalha em resolução menor)
        d = np.array(Image.fromarray(d).resize(foto.size, Image.BICUBIC))
        lo, hi = np.percentile(d, 2), np.percentile(d, 98)
        d = np.clip((d - lo) / max(hi - lo, 1e-6), 0, 1)
        if a.inverter:
            d = 1 - d
        if a.gama != 1.0:
            d = d ** a.gama
        mapa = Image.fromarray((d * 255).round().astype("uint8"), "L")
        if a.desfoque > 0:
            mapa = mapa.filter(ImageFilter.GaussianBlur(a.desfoque))
        if a.largura:
            alt = round(mapa.height * a.largura / mapa.width)
            mapa = mapa.resize((a.largura, alt), Image.LANCZOS)
        saida = caminho.with_name(f"{caminho.stem}{a.sufixo}.{a.formato}")
        mapa.save(saida, quality=90) if a.formato == "webp" else mapa.save(saida)
        print(f"{caminho.name} → {saida.name} ({mapa.width}×{mapa.height})")


if __name__ == "__main__":
    main()
