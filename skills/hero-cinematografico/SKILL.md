---
name: hero-cinematografico
description: Receita de hero de alto nível para site de negócio local - foto ou vídeo de luz única em tela cheia (100dvh), camadas com profundidade (foto, palavra gigante "dentro" da foto, primeiro plano recortado por cima), véu de 90° para leitura, título em três vozes (sans ultrafina gigante, serifa e uma só palavra cursiva), entrada letra a letra com desfoque e linhas mascaradas, dois CTAs (metal e vidro) e versão parada completa. Use sempre que for criar ou refazer a primeira dobra de um site, landing page ou página de produto que precisa parecer cara e cinematográfica, mesmo que o pedido diga só "deixa o topo mais bonito" ou "faz um banner".
license: MIT
---

# hero-cinematografico

O hero é a tese do site: em 2 segundos o visitante precisa sentir o lugar, entender o que é e saber o que fazer. A receita abaixo vem de sites de negócio local que funcionam bem; troque o assunto, mantenha a estrutura.

Exemplo funcional: `exemplo/index.html` (pousada fictícia; a "foto" é um SVG feito em código).

## Relação com outras skills

- **`entradas-no-scroll`**: as entradas das seções seguintes (mesma linguagem de letra com desfoque).
- **`abertura-voo`** e **`objeto-que-se-monta`**: aberturas que acontecem **antes** do hero. Não empilhe abertura longa + hero com entrada longa: some menos de 4 s no total.
- **`camera-na-foto-webgl`**: se a foto do hero precisar "respirar" em 3D (paralaxe por mapa de profundidade).
- **`motor-rolagem-vars`**: se o hero tiver efeitos de rolagem além da paralaxe simples.

## 1. A imagem

- **Uma luz só** (fim de tarde, janela, abajur). Luz única dá drama e deixa espaço escuro para o texto.
- O assunto fica do lado oposto ao texto (texto à esquerda → assunto à direita do centro).
- `<picture>` com versão **retrato** para o celular (720×1024) e paisagem para o computador; `fetchpriority="high"` só na imagem do hero; `width`/`height` declarados (sem salto de layout).

```html
<picture>
  <source media="(max-width: 700px)" srcset="hero-m.webp" width="720" height="1024">
  <img src="hero.webp" width="1920" height="1080" alt="Chalé de madeira à beira do lago ao entardecer, com as janelas acesas" fetchpriority="high" decoding="async">
</picture>
```

- **Vídeo** em vez de foto: 6–10 s em laço, mudo, `playsinline`, pôster local, 720p com ~2 MB (H.264 `crf 26` + WebM), sem embed de plataforma. Detalhes em `referencias/video-e-camadas.md`.
- Marque "Imagem ilustrativa" quando a foto não for do lugar real.

## 2. Camadas (profundidade)

```
z0  foto (fundo)               --f: 6   (paralaxe do mouse, px)
z1  palavra gigante             --f: 12
z2  frente recortada da foto    --f: 22  (o objeto fica NA FRENTE da palavra)
z3  véu de leitura (90° + base)
z4  texto, CTAs, legenda
```

- A palavra gigante (nome do lugar ou do produto) fica **entre** a foto e o primeiro plano recortado: o texto "mora dentro" da foto. Tom sobre tom (cor clara a ~80% de opacidade), serifa, `clamp(80px, 15vw, 280px)`.
- O primeiro plano é um PNG/WebP com alfa recortado **da mesma foto** (mesmo quadro). Com IA de imagem, peça a foto e depois recorte o primeiro plano num editor.
- Variante de água: a mesma palavra em `scale: 1 -1`, recortada pela forma da água e com `opacity .25` vira reflexo.
- Paralaxe: o mouse move cada camada por `--f` px (só em `(hover: hover) and (pointer: fine)`), com perseguição suave (`pos += (alvo - pos) * .08`); a rolagem move cada camada a uma velocidade (`--v`). Um único `requestAnimationFrame`, parado quando o hero sai da tela.

## 3. Véu de leitura

```css
.veu { background:
  linear-gradient(90deg, rgba(10,16,22,.92) 0%, rgba(10,16,22,.55) 38%, rgba(10,16,22,0) 62%),
  linear-gradient(0deg, rgba(10,16,22,.7), rgba(10,16,22,0) 30%); }
@media (max-width: 760px) { .veu { background: linear-gradient(0deg, rgba(10,16,22,.95), rgba(10,16,22,.75) 45%, rgba(10,16,22,.1) 75%); } }
```

Nunca preto puro: use o escuro da paleta, tingido. Confira contraste do texto ≥ 4,5:1 sobre a parte mais clara que ficar atrás dele.

## 4. Três vozes tipográficas

| Papel | Exemplo | Tamanho |
|---|---|---|
| Título (H1) | sans ultrafina (Jost 200, Outfit 200, Inter Tight 200) | `clamp(46px, 7vw, 104px)`, `line-height .98`, `letter-spacing -.03em` |
| Seções (H2), lead | serifa (Cormorant, Fraunces, Newsreader, DM Serif) | H2 `clamp(38px, 5vw, 66px)`, `text-wrap: balance` |
| Sotaque | **uma** palavra cursiva por título (Pinyon, Caveat, Yellowtail, Satisfy…) | `1.1em`, cor do metal |
| Sobretítulo | sans 12px, caixa alta, `.28em`, com fio de 40px antes | — |

A cursiva dá o sotaque do negócio (luxo: Pinyon; chapa e comida de rua: Caveat Brush; quadro-negro: Kalam; afeto: Gochi Hand). Nunca em parágrafo, nunca duas por título. Carregue as fontes com `font-display: swap` e pilhas de reserva que segurem a largura (o exemplo funciona sem rede).

## 5. Entrada

- **Linhas mascaradas**: cada linha do H1 é `overflow: hidden` e o conteúdo sobe de `translate: 0 110%` com `cubic-bezier(.77,0,.18,1)` em 1,2 s, escalonado 0,15 s.
- **Palavra gigante letra a letra com desfoque**: `opacity 0`, `translate .35em`, `filter: blur(10px)`; atraso `--d = .15s + i × 70ms + aleatório(80ms)` (o aleatório tira a cara de máquina de escrever).
- Sobretítulo, lead, CTAs e legenda sobem 24 px e aparecem em sequência.
- A foto assenta: `scale 1.08 → 1` em 2,6 s.
- As classes de entrada (`.anima`) só entram via JS: sem JS, tudo já está no lugar. Espere as fontes por no máximo 700 ms antes de disparar (senão a linha muda de largura no meio).
- Total: tudo legível em até 1,5 s.

## 6. CTAs e acabamento

- Dois botões, no máximo: um principal com gradiente de metal (`135deg`, três tons) e um de vidro (borda clara de 35%). Pílula, 48 px de altura, caixa alta com `.15em`.
- Hover: sobe 2 px, sombra colorida `0 16px 30px -12px rgba(metal,.7)`, seta anda 5 px.
- Seta de rolar (link de 44 px) e legenda "Imagem ilustrativa".
- Botões flutuantes (WhatsApp, redes) **escondidos até o fim do hero** no celular: eles cobrem os CTAs.

## 7. Versão parada (`prefers-reduced-motion`)

- Sem `.anima`: título, palavra e botões já aparecem no lugar.
- Sem paralaxe de mouse e de rolagem.
- Movimento ambiente (brilho, vídeo, seta pulsando) parado, com **botão visível "Pausar movimento"** (`aria-pressed`): qualquer movimento automático de mais de 5 s precisa poder ser pausado. Vídeo: mostre o pôster e só toque se a pessoa pedir.
- O exemplo aceita também `?parado` na URL, para revisar a versão parada sem mudar o sistema.

## 8. Desempenho no celular

- `height: 100vh; height: 100dvh;` (a barra do navegador não corta o hero) e `min-height: 560px` para telas baixas.
- Imagem retrato de ~100 KB no celular; frente recortada de 30–60 KB.
- Paralaxe de mouse desligada no toque; a de rolagem para quando o hero sai da tela (`IntersectionObserver`).
- `filter: blur()` só durante a entrada (no fim, `filter: none`).
- Sem `backdrop-filter` em elementos fixos sobre o hero (repinta a cada rolagem).
- Só a imagem do hero com `fetchpriority="high"`; nada de pré-carregar imagens que a página não usa.

## Erros comuns

- Texto sobre a parte clara da foto sem véu.
- Duas palavras cursivas, ou cursiva em frase inteira.
- Hero de `100vh` no celular com a barra do navegador cobrindo os botões.
- Entrada que esconde o texto por mais de 1,5 s.
- Vídeo de 10 MB tocando no celular em 4G.

## Arquivos

- `exemplo/index.html`: hero completo com camadas, entrada, paralaxe, botão de pausa e versão parada.
- `referencias/video-e-camadas.md`: vídeo no hero (ffmpeg), recorte do primeiro plano, reflexo na água e pares de fontes por nicho.
