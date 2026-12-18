---
name: particulas-de-foto
description: Transforma uma foto ou ilustração em milhares de pontos coloridos que se espalham como areia e voltam a formar a imagem (com a rolagem, um clique ou o mouse), em canvas 2D com buffer de pixels ou em WebGL para dezenas de milhares de pontos. Inclui também o truque de transformar foto comum de fumaça, vapor ou névoa em partícula transparente (brilho vira alfa) e de recolorir pela paleta. Use sempre que um site pedir "efeito de partículas", "foto que se desintegra", "imagem que vira pó", "logo feito de pontos", névoa, vapor ou poeira de luz, mesmo sem citar canvas ou WebGL.
license: MIT
---

# particulas-de-foto

A imagem é amostrada em uma grade: cada pixel opaco a cada N px vira um ponto com **cor** e **lugar de origem**. Cada ponto ganha também um **lugar espalhado** e um **atraso**. Um único número `m` (0 = imagem inteira, 1 = pontos espalhados) leva tudo de um estado ao outro. Ir e voltar nunca quebra, porque a posição é sempre derivada de `m`.

Exemplo funcional: `exemplo/index.html` (canvas 2D, ~6–15 mil pontos, vaso desenhado por código).

## Relação com outras skills

- **`motor-rolagem-vars`**: de onde vem o progresso da cena presa (aqui ele vira `m`).
- **`hero-cinematografico`**: poeira de luz leve sobre o hero (versão com poucos pontos, sem imagem de origem).
- **`threejs-*`**: se o site já tem Three.js, use `THREE.Points` com os mesmos atributos (veja `referencias/variantes.md`).

## 1. Amostrar a imagem

```js
const dados = g.getImageData(0, 0, w, h).data;
for (let y = 0; y < h; y += passo) for (let x = 0; x < w; x += passo) {
  const i = (y * w + x) * 4; if (dados[i + 3] < 128) continue;   // só o que é opaco
  pontos.push({ hx: ox + x, hy: oy + y, cor: [dados[i], dados[i + 1], dados[i + 2]] });
}
```

- `passo` 4 px no computador e 6 px no celular (multiplicado pelo DPR). Isso dá 5–20 mil pontos, o limite confortável do canvas 2D.
- A imagem precisa ser **da mesma origem** (ou servida com CORS e `crossOrigin = "anonymous"`): senão `getImageData` falha.
- Imagem com fundo: recorte antes (PNG/WebP com alfa) ou descarte pixels perto da cor do fundo.
- Guarde tudo em `Float32Array`/`Uint32Array` (posições e cores), não em objetos: menos memória e laço mais rápido.

## 2. Espalhar e voltar

```js
const k = suave(limitar((m - atraso[i]) / .45));        // cada ponto sai na sua hora
const tx = hx + (sx - hx) * k + Math.sin(t + i) * 6 * k; // deriva leve quando solto
px += (tx - px) * .18;                                   // perseguição: movimento orgânico
```

- **Atraso por posição** (`x / largura * .45 + aleatório .1`): a imagem se desfaz da esquerda para a direita, como areia ao vento. Outras ideias: pela distância do centro (explode), pelo brilho (as luzes saem primeiro).
- **Destino espalhado**: anel em volta do centro (`ângulo + ruído`, `raio 35–100%`), ou o formato de outra imagem (uma foto vira outra: amostre as duas e ligue ponto a ponto).
- **Com `m ≈ 0` desenhe a própria imagem** (`drawImage`): fica nítida e o laço para.
- Rolagem: na cena presa (300vh), `m` sobe de 8% a 45% e desce de 55% a 92%. Clique/toque: alterna o alvo de `m` entre 0 e 1.
- Mouse (só ponteiro fino): pontos a menos de 90 px fogem do cursor (`força = (1 - d/raio) × 40`).

## 3. Desenhar rápido

No canvas 2D, `fillRect` com troca de `fillStyle` para cada ponto é lento. Escreva direto num buffer de pixels:

```js
const img = ctx.createImageData(cw, ch), buf = new Uint32Array(img.data.buffer);
buf.fill(FUNDO);                                     // cor de fundo em ABGR
buf[y * cw + x] = cor[i];                            // cada ponto, 1–3 px de lado
ctx.putImageData(img, 0, 0);
```

Cores em `Uint32` no formato **ABGR** (os navegadores são little-endian): `(255 << 24) | (b << 16) | (g << 8) | r`.

Mais de ~25 mil pontos, pontos redondos com brilho ou mistura aditiva: use WebGL (`gl.POINTS`), com a posição calculada no vertex shader a partir de `m` (`referencias/variantes.md`).

## 4. Névoa, vapor e fumaça a partir de foto comum

Uma foto de fumaça em fundo escuro vira partícula transparente: o **brilho vira alfa**, a borda ganha suavização e a cor vem da paleta.

```js
const a = Math.max(px[i], px[i + 1], px[i + 2]);                       // brilho
let b = Math.min(1, Math.min(y, h - 1 - y) / (h * .18), Math.min(x, w - 1 - x) / (w * .18));
b = b * b * (3 - 2 * b);                                                // borda suave (smoothstep)
px[i] = 248; px[i + 1] = 222; px[i + 2] = 184; px[i + 3] = a * b;       // tinge na cor do tema
```

Desenhe 20–60 sprites dessa textura com `globalCompositeOperation = "lighter"`, escala e rotação lentas. Para mudar a cor por nicho sem refazer a textura, aplique `filter: hue-rotate(…)` no canvas. Linha do tempo num objeto só (`const T = { jato: 560, some: 4900, fim: 6900 }`): fácil de ajustar.

## 5. Movimento reduzido (`prefers-reduced-motion`)

- Mostre a imagem **inteira e parada** (um `drawImage`, ou simplesmente um `<img>`), sem cena presa e sem reação ao mouse.
- Névoa decorativa: não desenhe.
- O canvas tem `role="img"` e `aria-label` descrevendo a imagem; o texto da seção não depende do efeito.

## 6. Desempenho no celular

- DPR limitado a 2 (1,75 se houver mais de um canvas); `passo` maior no celular.
- O laço só roda enquanto algo muda (rolagem, ponteiro, pontos ainda chegando, deriva com `m > .05`) e **para fora da tela** (`IntersectionObserver`).
- Recalcule a amostragem no `resize` com espera (150 ms), não a cada evento.
- Uma única `ImageData` reaproveitada; nada de criar arrays dentro do laço.
- Se o celular for fraco (`navigator.hardwareConcurrency <= 4` ou `deviceMemory <= 4`), divida o número de pontos por 2.

## Erros comuns

- Imagem de outro domínio sem CORS (`getImageData` dá erro de segurança).
- Pontos pequenos demais em tela de DPR 3 (somem): o tamanho do ponto também multiplica pelo DPR.
- Laço contínuo com a imagem já montada e parada.
- Efeito em cima de texto que precisa ser lido.

## Arquivos

- `exemplo/index.html`: canvas 2D com buffer de pixels, rolagem e mouse, versão parada.
- `referencias/variantes.md`: versão WebGL com `gl.POINTS`, foto que vira outra foto, névoa por sprites e recoloração.
