---
name: galeria-horizontal-presa
description: Seção presa (sticky) em que a rolagem vertical anda uma fileira de fotos para o lado - portfólio, obras, pratos, ambientes, depoimentos - com distância medida pelo scrollWidth (qualquer quantidade de itens), fotos levemente desalinhadas, barra de progresso, foco do teclado que traz o item para a tela e, no celular, com toque ou com movimento reduzido, troca para uma fileira nativa com scroll-snap e setas. Use sempre que pedirem "galeria horizontal", "scroll lateral", "carrossel que anda com o scroll", "portfólio deslizante" ou uma vitrine de projetos que precise impressionar sem travar o celular.
license: MIT
---

# galeria-horizontal-presa

No computador, a seção fica presa e cada pixel de rolagem vertical anda um pixel da fileira para o lado. No celular, rolagem sequestrada é ruim (o dedo quer arrastar para o lado, e a página parece travada), então a mesma marcação vira uma **fileira nativa** com `scroll-snap`. Um só HTML, dois modos.

Exemplo funcional: `exemplo/index.html`.

## Relação com outras skills

- **`motor-rolagem-vars`**: o motor genérico; aqui está a receita completa e acessível de uma cena específica.
- **`cena-presa-scroll`** e **`obra-no-scroll`**: outras cenas presas. Some todas: no máximo 2 cenas presas (≈ 6 telas de rolagem presa) antes do preço ou do contato.
- **`gsap-scrolltrigger`**: com GSAP, `pin: true` + `x: () => -(trilha.scrollWidth - innerWidth)` + `invalidateOnRefresh: true` fazem o modo preso; o modo nativo continua igual.

## 1. Marcação

```html
<section class="galeria" aria-labelledby="galTitulo">
  <div class="galeria__fixo">
    <h2 id="galTitulo">…</h2> <div class="setas">…</div>
    <div class="galeria__janela">
      <ul class="galeria__trilha"><li class="post"><a href="…">foto + título</a></li>…</ul>
    </div>
    <div class="galeria__barra" aria-hidden="true"></div>
  </div>
</section>
```

Lista (`ul/li`) com links reais: o leitor de tela anuncia "lista, 6 itens", e cada item leva a algum lugar.

## 2. Modo preso (computador)

```js
dist = Math.max(0, trilha.scrollWidth - innerWidth);              // medido, não chutado
gal.style.height = `${dist + innerHeight * 1.15}px`;              // 1 px vertical = 1 px horizontal
// no quadro:
const p = limitar((scrollY - topo) / (gal.offsetHeight - innerHeight));
gal.style.setProperty("--gx", `${-p * dist}px`);                  // .galeria__trilha { transform: translateX(var(--gx)) }
gal.style.setProperty("--gp", p);                                 // barra de progresso por scaleX
```

- Meça de novo no `resize`, quando as imagens carregam (`ResizeObserver` na trilha) e quando o modo muda.
- `.galeria__fixo { position: sticky; top: 0; height: 100dvh; overflow: clip; }` — **`clip`, não `hidden`**: com `hidden`, focar um link escondido faz o navegador rolar o palco por dentro e a fileira "pula".
- **Teclado:** no `focusin` de um item, calcule em que ponto da rolagem vertical ele fica centralizado e role a página até lá. Sem isso, Tab leva o foco para um item fora da tela.
- Fotos desalinhadas de propósito (`±1,2°`, `+40/-26 px` alternados): parece mesa de portfólio, não carrossel de loja. No hover/foco o item endireita.
- Largura do item: `min(400px, 70vw)`; espaço `clamp(18px, 3vw, 44px)`.

## 3. Modo nativo (celular, toque, movimento reduzido)

```css
.nativo .galeria__fixo   { position: relative; height: auto; overflow: visible; }
.nativo .galeria__janela { overflow-x: auto; scroll-snap-type: x mandatory; scroll-padding-inline: var(--lado);
                           overscroll-behavior-x: contain; scrollbar-width: none; }
.nativo .post            { scroll-snap-align: start; }
```

- Ative com `matchMedia("(max-width: 760px), (pointer: coarse), (prefers-reduced-motion: reduce)")` e ouça o `change`.
- A seção perde a altura extra: a página volta a ter o tamanho normal.
- **Setas visíveis** (48 px, `aria-label` "Projeto anterior/Próximo projeto"): quem não sabe que dá para arrastar, ou usa mouse num tablet, consegue andar. `scrollBy` com `behavior: "smooth"` (ou `auto` em movimento reduzido).
- A barra de progresso segue o `scrollLeft` da janela.
- A rolagem lateral fica **dentro** da janela: a página nunca ganha rolagem horizontal.

## 4. Movimento reduzido (`prefers-reduced-motion`)

- Sempre modo nativo: nada de rolagem presa.
- Sem transição de endireitar no hover; setas com rolagem instantânea.

## 5. Desempenho no celular

- O modo nativo usa a rolagem do próprio navegador (fluida, sem JS por quadro).
- Fotos com `loading="lazy"` a partir da 3ª, `width`/`height` declarados, 600–800 px de largura em WebP.
- No modo preso, `will-change: transform` só na trilha; sombras grandes só no hover (sombra em 10 cartões movendo custa).
- Não use `backdrop-filter` nos cartões.

## Erros comuns

- Altura fixa (420vh) que não corresponde ao comprimento real da trilha: a fileira acaba antes ou depois da seção.
- Rolagem presa no celular.
- Tab levando o foco para fora da tela (e, com `overflow: hidden`, embaralhando a fileira).
- Rolagem horizontal da página inteira por causa da trilha larga.
- Galeria presa + outra cena presa + conversa presa seguidas: o visitante desiste antes do contato.

## Arquivos

- `exemplo/index.html`: os dois modos, foco por teclado, setas, barra de progresso.
