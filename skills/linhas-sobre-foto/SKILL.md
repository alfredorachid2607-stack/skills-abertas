---
name: linhas-sobre-foto
description: Conteúdo que ensina em cima da foto - linhas SVG finas que se desenham sobre a imagem etapa por etapa (método, avaliação, medidas, como funciona) numa seção presa, e um mapa de pontos clicáveis de 44 px que explicam cada parte, com lista de botões alternativa e painel aria-live. Use em sites de serviço técnico ou de saúde, imóveis (fachada, planta, bairro), oficina, energia solar, gastronomia (ingredientes do prato) e qualquer página que precise mostrar "como fazemos" ou "o que tem aqui", mesmo que o pedido diga só "explicar o processo", "infográfico" ou "pontos interativos na imagem".
license: MIT
---

# linhas-sobre-foto

Uma foto comum vira **avaliação técnica** quando ganha traços finos por cima: o visitante entende o serviço e confia mais. Duas peças que andam juntas:

1. **Método**: seção presa; a rolagem passa por etapas, e cada etapa desenha suas linhas sobre a foto e destaca seu texto.
2. **Mapa de pontos**: pontos tocáveis sobre a foto; cada um abre uma explicação curta e, se fizer sentido, um botão de contato com contexto.

Exemplo funcional: `exemplo/index.html` (ajuste de bicicleta: 4 medidas e 5 peças).

## Relação com outras skills

- **`motor-rolagem-vars`**: progresso `p` da cena presa (aqui ele vira `data-p`, a etapa).
- **`regua-antes-depois`**: compara a mesma foto com e sem as linhas (régua educativa). Use as mesmas camadas SVG.
- **`entradas-no-scroll`**: entrada do restante da página.

## 1. Foto e camada de linhas no mesmo sistema de coordenadas

- O SVG das linhas usa **o mesmo `viewBox` da foto** (ex.: `0 0 900 600` para uma foto 900×600) e o mesmo enquadramento: foto com `object-fit: cover`, SVG com `preserveAspectRatio="xMidYMid slice"`. Assim as linhas acompanham a foto em qualquer tamanho de tela.
- Marque as coordenadas abrindo a foto num editor (GIMP, Figma, Photopea) e anotando x/y em pixels; ou abra a página, clique sobre a foto com um `console.log` temporário que converte o clique para coordenadas do `viewBox`.
- Traço fino (1,4–1,6 px) com `vector-effect: non-scaling-stroke`: continua fino em qualquer tela.
- Uma cor de sinal só (laranja, vermelho, verde-limão…) que contraste com a foto. Rótulos curtos em minúsculas.

## 2. Linhas que se desenham

```html
<g class="m1"><path class="ln" pathLength="1" d="M489 492 L398 200"/><circle class="pt" cx="489" cy="492" r="6"/><text …>altura do selim</text></g>
```

```css
.ln { fill: none; stroke: var(--sinal); stroke-width: 1.6; vector-effect: non-scaling-stroke; stroke-dasharray: 1; stroke-dashoffset: 1; }
.vivo .ln { transition: stroke-dashoffset 1.2s cubic-bezier(.77,0,.18,1); }
.metodo[data-p="2"] :is(.m1,.m2) .ln { stroke-dashoffset: 0; }      /* etapa N desenha 1..N */
.pt { transform-box: fill-box; transform-origin: center; transform: scale(0); }   /* pontos entram com mola depois da linha */
```

- `pathLength="1"` + `stroke-dasharray: 1` deixa qualquer traço (reta, curva, círculo) com "comprimento 1": a mesma regra serve para todos.
- A etapa é discreta (`data-p` 0–4) e as linhas **desenham com tempo próprio** (1,2 s). Amarrar o `dashoffset` direto à rolagem fica serrilhado com a roda do mouse.
- Só ative as transições depois do primeiro quadro (classe `.vivo`), senão a página abre "desenhando ao contrário".
- A foto "assenta" junto: `scale(1.06 → 1)` com `--p`.

## 3. Método: etapas pela rolagem

```js
const p = limitar((scrollY - topo) / (altura - innerHeight));
const passo = chegou ? Math.min(N, 1 + Math.floor(p * (N + .2))) : 0;
if (met.dataset.p !== String(passo)) { met.dataset.p = passo; /* liga .on e .atual nos <li> */ }
```

- 300–360vh para 4 etapas. Uma etapa por vez: a atual com borda colorida e 100% de opacidade; as outras a ~38%.
- `aria-current` na etapa atual; o texto de todas as etapas está no HTML (o leitor de tela lê a lista inteira).
- **Celular**: foto em cima, só o texto da etapa atual embaixo (os outros `<li>` ficam escondidos), 300vh.

## 4. Mapa de pontos

```js
const PONTOS = [{ id: "selim", nome: "Selim", x: 44.2, y: 33.3, texto: "…" }, …];   // x/y em % da foto
```

```css
.ponto { position: absolute; left: calc(var(--x) * 1%); top: calc(var(--y) * 1%);
         width: 44px; height: 44px; margin: -22px 0 0 -22px; }       /* alvo de 44 px, núcleo de 13 px */
.ponto::after { animation: onda 2.6s ease-out infinite; animation-delay: calc(var(--i) * .22s); }   /* onda em escada */
```

- O contêiner da foto tem **a mesma proporção da foto** (`aspect-ratio: 3 / 2`); senão os % não casam.
- Cada ponto é um `<button>` com nome (`aria-label`) e `aria-pressed`; rótulo aparece no hover, no foco e quando selecionado.
- **Sempre dois caminhos**: os pontos na foto e uma lista de botões (chips) com os mesmos nomes. Quem não acha o ponto, ou usa leitor de tela, escolhe pela lista.
- Painel com `aria-live="polite"`: o conteúdo novo é anunciado. Reinicie a animação de troca (`remove` + `void el.offsetWidth` + `add`).
- Ao escolher, escureça levemente a foto (`brightness(.8)`) para o ponto ativo saltar.
- No celular, tocar no ponto rola até o painel (`scrollIntoView({ block: "nearest" })`).
- Textos e coordenadas ficam nos **dados** (um arquivo `dados.js` num site real), nunca espalhados no código: trocar de negócio é trocar os dados.

## 5. Conteúdo que ensina (o que escrever)

- Cada etapa responde a uma dúvida real do cliente ("vai doer?", "quanto tempo?", "o que vocês medem?").
- Frases curtas e concretas, com o número quando houver ("joelho sobre o eixo do pedal", "faixa escrita na lateral do pneu").
- Em nichos regulados (saúde, advocacia, finanças), linhas sobre foto ilustrativa substituem o "antes e depois" de pessoas: ensinam sem prometer resultado. Marque "Imagem ilustrativa".
- Imóveis: fachada (materiais, orientação solar), planta (ambientes, medidas), mapa do bairro (escola, mercado, parque com minutos a pé).

## 6. Movimento reduzido (`prefers-reduced-motion`)

- Sem cena presa: todas as linhas já desenhadas (`data-p="4"`), todas as etapas visíveis como lista comum.
- Pontos sem onda pulsante; painel sem animação de troca; rolagem até o painel instantânea.

## 7. Desempenho no celular

- SVG leve (dezenas de traços, não milhares); nada de `filter` no SVG.
- O cálculo da etapa só escreve no DOM quando a etapa muda.
- A onda dos pontos é CSS (`transform`/`opacity`); pause fora da tela se houver muitos pontos (`animation-play-state` com `IntersectionObserver`).
- Foto em WebP com `width`/`height`; versão retrato para o celular só se as coordenadas forem refeitas para ela (ou mantenha a mesma proporção).

## Erros comuns

- Linhas desalinhadas no celular porque a foto usa `cover` e o SVG usa `meet` (ou proporções diferentes).
- Pontos de 24–36 px (difíceis de tocar).
- Só os pontos, sem lista alternativa.
- Texto do painel montado no código em vez dos dados.

## Arquivos

- `exemplo/index.html`: método com 4 etapas, linhas que se desenham, mapa de 5 pontos com chips e painel vivo, versão parada.
