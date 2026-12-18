---
name: objeto-que-se-monta
description: Faz o objeto-símbolo do negócio (casa, prato, roda, frasco, luminária, painel solar…) se montar na tela a partir de recortes de UMA imagem, todos no mesmo quadro. Junta a montagem por dados (cada peça declara de onde vem em data-*, uma única regra CSS move todas) e a abertura montável (o visitante monta rolando, com o dedo ou o teclado, e o objeto se monta sozinho se ele parar). Traz script Node/Python que mede o centroide de cada recorte PNG/WebP numa miniatura de 48 px. Use sempre que um site de negócio local precisar de uma abertura marcante, de uma cena presa com o produto se montando, de "a casa se constrói" ou "o prato se monta", mesmo que o pedido diga só "abertura animada" ou "hero com o produto".
license: MIT
---

# objeto-que-se-monta

Uma foto vira três cenas: a abertura (montada com o gesto), a cena presa da página (montada com a rolagem) e, se quiser, a régua foto × camadas (skill `regua-antes-depois`). O segredo é que **todas as peças são recortes do mesmo quadro**: PNG/WebP transparentes do mesmo tamanho que, empilhados no mesmo lugar, formam o objeto inteiro. Não há posição para calcular: no fim, todas estão em `translate: 0`.

Exemplo funcional: `exemplo/index.html` (casa genérica em 5 peças SVG geradas por código). Scripts: `scripts/centroide.mjs` (Node, sem dependências) e `scripts/centroide.py` (Pillow, lê WebP).

## Relação com outras skills

- **`motor-rolagem-vars`**: o laço que calcula `p` e grava `--l0…--l4`. Aqui só está a parte específica da montagem.
- **`cena-presa-scroll`**: cena com objeto girando e capítulos. Use aquela para um objeto inteiro que gira; esta para um objeto que **chega em partes**.
- **`obra-no-scroll`**: imóvel que se constrói por etapas com crossfade de fotos inteiras. Esta skill é a alternativa com peças recortadas que voam até o lugar (combina bem: terreno → estrutura → telhado → janelas).
- **`abertura-voo`**: abertura com vídeo ou 3D. Esta é a abertura para quando não há vídeo nem modelo 3D.

## 1. Fazer as peças

1. Gere ou fotografe **uma** imagem do objeto, de frente, fundo liso, luz única.
2. Recorte cada parte numa camada separada, **sem mudar o tamanho do quadro** (exporte todas com a mesma largura e altura, fundo transparente). Ferramentas livres: GIMP, Krita ou Photopea (camada → exportar), ou `rembg` para tirar o fundo antes.
3. 4 a 6 peças. Mais que isso vira confusão; menos não parece montagem.
4. A ordem de empilhamento é a ordem de chegada (base primeiro). Peças que ficam atrás de outras vêm antes no HTML.
5. Exporte WebP com alfa (qualidade 80–85) no tamanho em que vai aparecer (×1,5 no máximo). Peças de 20–40 KB.
6. Rode o script e cole os atributos:

```bash
node scripts/centroide.mjs pecas/*.png          # ou: python3 scripts/centroide.py pecas/*.webp
# telhado.png  data-cx="-0.009" data-cy="-0.099"
# arvore.png   data-cx="0.334" data-cy="0.089"
#    ! peça concêntrica: afaste na vertical pela ordem de empilhamento
```

O script também avisa: recorte **sem alfa** ou com a **borda do quadro opaca** (vai aparecer como retângulo na tela), peça vazia e peça com **tamanho diferente** das outras.

## 2. Montagem por dados (cena presa)

Cada peça diz de onde vem; o CSS tem **uma regra só**:

```html
<img class="mb" src="pecas/terreno.webp" alt="" data-dx="0px"   data-dy="60vh"  data-r="0deg">
<img class="mb" src="pecas/paredes.webp" alt="" data-dx="-70vw" data-dy="0vh"   data-r="-24deg">
<img class="mb" src="pecas/telhado.webp" alt="" data-dx="0vw"   data-dy="-80vh" data-r="18deg">
```

```css
.mb { --k: 1; position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain;
  translate: calc((1 - var(--k)) * var(--dx)) calc((1 - var(--k)) * var(--dy));
  rotate: calc((1 - var(--k)) * var(--r));
  opacity: min(1, calc(var(--k) * 5)); }
```

```js
// uma vez: data-* → variáveis (CSS ainda não lê attr() tipado em todos os navegadores)
pecas.forEach((im, i) => { const d = im.dataset;
  im.style.setProperty("--k", `var(--l${i})`);
  im.style.setProperty("--dx", d.dx || "0px"); im.style.setProperty("--dy", d.dy || "0px"); im.style.setProperty("--r", d.r || "0deg"); });
// no quadro: janelas sobrepostas (início a cada 8,5%, duração 14%)
for (let k = 0; k < n; k++) s.setProperty("--l" + k, suave(fase(p, .02 + k * .085, .16 + k * .085)).toFixed(4));
```

Se preferir não ter JS para isso, escreva as variáveis direto no `style` da peça (`style="--k:var(--l1);--dx:-70vw;…"`): é o mesmo desenho.

**Física que convence** (o movimento segue o mundo real):

- peça pesada (base, chão, corpo) cai ou sobe **reta**, sem girar;
- peça leve (folha, tampa, enfeite) gira bastante (40–360°);
- peças que se encaixam vêm de **lados opostos**, girando em sentidos contrários;
- peça com eixo (lâmina, ponteiro, porta) gira em volta do pino: meça o pino na foto e use `transform-origin` em % do quadro;
- peça concêntrica (centro no meio do objeto) se afasta na **vertical**, alternando para cima e para baixo pela ordem.

**Composição da cena** (330vh no computador, 300vh no celular):

- palavra gigante de fundo, tom sobre tom, já visível no primeiro quadro (cena presa nunca começa vazia);
- 2 notas laterais que entram no meio (`--n0`) e **saem quando o texto entra** (`* (1 - var(--t))`): a tela nunca fica cheia;
- no fim, o objeto desliza para o lado (`translate: calc(var(--t) * -18vw)`) e abre espaço para título, texto e um botão.

## 3. Abertura montável

As peças começam espalhadas em volta do centro, cada uma na direção do seu próprio centroide, flutuando de leve. O visitante as junta.

- **Entradas**: roda (`deltaY` limitado a ±120, dividido por 900), dedo (`touchmove`, com `touch-action: none` só na abertura) e teclado (↓, Espaço, Page Down, Enter; ↑ desfaz).
- **Amortecimento**: o alvo muda aos saltos, `p` persegue: `p += (alvo - p) * min(1, dt / 140)`.
- **Cada peça chega numa hora**: `ini = i / (n - 1) * .35`, depois ease-out cúbico.
- **Monta sozinha** se a pessoa ficar parada (700–900 ms). Quem não sabe rolar não fica preso.
- **No encaixe**: halo que cresce, frase letra a letra com desfoque, e a cortina sobe (`clip-path: inset(0 0 100% 0)`).
- **Saídas sempre abertas**: botão "Pular abertura" (fora do `aria-hidden`, alvo de 44 px), Esc, `#âncora` na URL, tempo máximo (7 s) e **só na primeira visita da sessão** (`sessionStorage`).
- **Sem interação, a abertura dura menos de 5 s.** Não espere mais de 2,5 s pelas imagens (`Promise.race`).
- Reaproveite as imagens da cena presa (`#montagem .mb`): nenhum download a mais.
- Ao sair pelo botão, devolva o foco ao título da página (`tabindex="-1"`, `focus({ preventScroll: true })`).

O centroide pode vir do script (`data-cx`/`data-cy`, mais rápido e sem ler pixels) ou ser medido no navegador numa miniatura de 48 px (função `centroide()` do exemplo). A medida no navegador só funciona com imagens da mesma origem ou servidas com CORS; se falhar, a peça cai na regra das concêntricas.

## 4. Movimento reduzido (`prefers-reduced-motion`)

- **Não mostre a abertura.** Remova o elemento antes de pintar.
- A cena presa vira uma seção comum (`height: auto`, palco sem `sticky`) com o objeto **montado** e o texto embaixo; notas laterais somem (o conteúdo delas deve estar no texto).
- O estado final é o padrão do CSS (`--l0: 1 … --t: 1` na seção), então sem JS a página também mostra o objeto inteiro.

## 5. Desempenho no celular

- 5 peças de 400–800 px em WebP. Peças enormes fazem a GPU sofrer ao girar.
- `drop-shadow` só na peça de base, ou sombra já pintada na imagem. Sombra em todas as peças em movimento é cara.
- Na abertura, use `transform` (não as propriedades individuais) e `will-change: transform` só ali; remova a abertura do DOM ao terminar.
- Pare o laço da abertura quando ela sair; a cena presa só calcula quando está visível.
- Cena presa no celular: 300vh, objeto um pouco menor e texto embaixo, não ao lado.
- `100dvh` no palco (com `100vh` antes como reserva) e o botão "Pular" acima da área segura (`env(safe-area-inset-bottom)`).

## Erros comuns

- Peças com quadros de tamanhos diferentes (o objeto não fecha no fim).
- Recorte com borda clara ou fundo branco: aparece um retângulo girando.
- Abertura sem botão de pular, com o botão dentro de `aria-hidden`, ou repetida a cada página.
- Imagem pré-carregada com `fetchpriority="high"` que a abertura nem usa.
- Primeiro quadro vazio na cena presa.

## Arquivos

- `exemplo/index.html`: abertura montável + cena presa por dados + modo calmo.
- `scripts/centroide.mjs` e `scripts/centroide.py`: centroide do alfa, avisos de recorte e atributos prontos.
- `referencias/pecas-e-roteiro.md`: roteiro de peças por tipo de negócio, pedido para IA de imagem e checklist.
