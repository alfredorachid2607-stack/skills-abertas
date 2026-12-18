#!/usr/bin/env node
// centroide.mjs — mede o centro de massa do alfa de cada recorte PNG numa miniatura de 48 px
// (o mesmo cálculo que a abertura faz no navegador) e devolve os atributos data-* prontos.
// Sem dependências: só Node 18+ (usa zlib para ler o PNG).
//
// Uso:  node centroide.mjs pecas/*.png            → tabela + atributos
//       node centroide.mjs pecas/*.png --json     → JSON
//       node centroide.mjs pecas/*.png --limiar 40 --lado 48
//
// Limites: PNG não entrelaçado, 8 ou 16 bits. Para WebP use centroide.py (Pillow) ou converta
// antes (dwebp peca.webp -o peca.png).

import { readFileSync } from "node:fs";
import { inflateSync } from "node:zlib";
import { basename } from "node:path";

const args = process.argv.slice(2);
const opt = (nome, padrao) => { const i = args.indexOf(nome); if (i < 0) return padrao; const v = args[i + 1]; args.splice(i, 2); return v; };
const LIMIAR = +opt("--limiar", 40);
const LADO = +opt("--lado", 48);
const comoJson = args.includes("--json");
const arquivos = args.filter((a) => !a.startsWith("--"));
if (!arquivos.length) { console.error("Uso: node centroide.mjs pecas/*.png [--json] [--limiar 40] [--lado 48]"); process.exit(1); }

function lerPng(caminho) {
  const buf = readFileSync(caminho);
  if (buf.readUInt32BE(0) !== 0x89504e47) throw new Error("não é PNG");
  let pos = 8, w = 0, h = 0, prof = 0, tipo = 0, entrel = 0, paleta = null, trns = null; const idat = [];
  while (pos < buf.length) {
    const len = buf.readUInt32BE(pos), nome = buf.toString("ascii", pos + 4, pos + 8), dados = buf.subarray(pos + 8, pos + 8 + len);
    if (nome === "IHDR") { w = dados.readUInt32BE(0); h = dados.readUInt32BE(4); prof = dados[8]; tipo = dados[9]; entrel = dados[12]; }
    else if (nome === "PLTE") paleta = dados;
    else if (nome === "tRNS") trns = dados;
    else if (nome === "IDAT") idat.push(dados);
    else if (nome === "IEND") break;
    pos += 12 + len;
  }
  if (entrel) throw new Error("PNG entrelaçado: salve sem interlace (ex.: convert -interlace none)");
  if (prof !== 8 && prof !== 16) throw new Error(`profundidade ${prof} bits não suportada (use 8 ou 16)`);
  const canais = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 }[tipo];
  const bpp = canais * (prof / 8), linha = w * bpp;
  const cru = inflateSync(Buffer.concat(idat));
  const px = Buffer.alloc(linha * h);
  for (let y = 0; y < h; y++) {                           // desfaz os filtros de linha do PNG
    const f = cru[y * (linha + 1)], src = cru.subarray(y * (linha + 1) + 1, (y + 1) * (linha + 1));
    const o = y * linha;
    for (let x = 0; x < linha; x++) {
      const a = x >= bpp ? px[o + x - bpp] : 0, b = y ? px[o - linha + x] : 0, c = x >= bpp && y ? px[o - linha + x - bpp] : 0;
      let v = src[x];
      if (f === 1) v += a; else if (f === 2) v += b; else if (f === 3) v += (a + b) >> 1;
      else if (f === 4) { const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
      px[o + x] = v & 255;
    }
  }
  // alfa 0–255 por pixel
  const alfa = new Uint8Array(w * h), passo = prof / 8;
  for (let i = 0; i < w * h; i++) {
    const o = i * bpp;
    if (tipo === 6) alfa[i] = px[o + 3 * passo];
    else if (tipo === 4) alfa[i] = px[o + passo];
    else if (tipo === 3) { const idx = px[o]; alfa[i] = trns && idx < trns.length ? trns[idx] : 255; }
    else alfa[i] = 255;                                    // sem canal alfa: recorte opaco
  }
  return { w, h, alfa, temAlfa: tipo === 6 || tipo === 4 || (tipo === 3 && !!trns) };
}

function medir({ w, h, alfa }) {
  // miniatura por média de caixa (o navegador faz algo parecido no drawImage)
  const L = LADO, A = Math.max(8, Math.round(LADO / (w / h)));
  const mini = new Float64Array(L * A);
  for (let my = 0; my < A; my++) for (let mx = 0; mx < L; mx++) {
    const x0 = Math.floor(mx * w / L), x1 = Math.max(x0 + 1, Math.floor((mx + 1) * w / L));
    const y0 = Math.floor(my * h / A), y1 = Math.max(y0 + 1, Math.floor((my + 1) * h / A));
    let s = 0; for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) s += alfa[y * w + x];
    mini[my * L + mx] = s / ((x1 - x0) * (y1 - y0));
  }
  let sx = 0, sy = 0, s = 0, minX = L, minY = A, maxX = -1, maxY = -1;
  for (let y = 0; y < A; y++) for (let x = 0; x < L; x++) {
    const a = mini[y * L + x];
    if (a > LIMIAR) { sx += x * a; sy += y * a; s += a; minX = Math.min(minX, x); maxX = Math.max(maxX, x); minY = Math.min(minY, y); maxY = Math.max(maxY, y); }
  }
  // QA: recorte com fundo (borda do quadro quase toda opaca) aparece como retângulo na tela
  let borda = 0, nb = 0;
  for (let x = 0; x < w; x++) { borda += alfa[x] > LIMIAR; borda += alfa[(h - 1) * w + x] > LIMIAR; nb += 2; }
  for (let y = 0; y < h; y++) { borda += alfa[y * w] > LIMIAR; borda += alfa[y * w + w - 1] > LIMIAR; nb += 2; }
  const cx = s ? sx / s / L - .5 : 0, cy = s ? sy / s / A - .5 : 0;
  return {
    cx: +cx.toFixed(3), cy: +cy.toFixed(3),
    vazia: !s,
    concentrica: s > 0 && Math.hypot(cx, cy) < .04,
    caixa: s ? [+(minX / L).toFixed(3), +(minY / A).toFixed(3), +((maxX + 1) / L).toFixed(3), +((maxY + 1) / A).toFixed(3)] : null,
    bordaOpaca: +(borda / nb).toFixed(3),
  };
}

const saida = [];
let quadro = null;
for (const arq of arquivos) {
  try {
    const img = lerPng(arq);
    const m = medir(img);
    const avisos = [];
    if (!img.temAlfa) avisos.push("sem canal alfa: não é um recorte");
    if (m.vazia) avisos.push("peça vazia (nenhum pixel acima do limiar)");
    if (m.bordaOpaca > .25) avisos.push(`borda do quadro ${Math.round(m.bordaOpaca * 100)}% opaca: o recorte vai aparecer como retângulo`);
    if (m.concentrica) avisos.push("peça concêntrica: afaste na vertical pela ordem de empilhamento");
    if (quadro && (quadro[0] !== img.w || quadro[1] !== img.h)) avisos.push(`tamanho ${img.w}×${img.h} diferente do primeiro (${quadro[0]}×${quadro[1]}): as peças precisam ser do MESMO quadro`);
    quadro ??= [img.w, img.h];
    saida.push({ arquivo: basename(arq), largura: img.w, altura: img.h, ...m, atributos: `data-cx="${m.cx}" data-cy="${m.cy}"`, avisos });
  } catch (e) { saida.push({ arquivo: basename(arq), erro: e.message }); }
}

if (comoJson) console.log(JSON.stringify(saida, null, 2));
else for (const s of saida) {
  if (s.erro) { console.log(`✗ ${s.arquivo}: ${s.erro}`); continue; }
  console.log(`${s.arquivo}  ${s.atributos}${s.concentrica ? "  (concêntrica)" : ""}`);
  s.avisos.forEach((a) => console.log(`   ! ${a}`));
}
