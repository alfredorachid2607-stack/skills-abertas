---
name: entradas-no-scroll
description: Entradas de elementos ao rolar a página com IntersectionObserver - catálogo declarativo [seletor, tipo, escada, atraso], títulos que entram letra a letra ou palavra a palavra com desfoque e leve rotação (sem prejudicar o leitor de tela), painéis que se abrem por clip-path, títulos gigantes que deslizam e cursor "Ver" sobre fotos. Use sempre que uma página precisar "ganhar vida" ao rolar, com revelações elegantes e leves, sem biblioteca, mesmo que o pedido diga só "anima ao aparecer", "fade in no scroll" ou "efeito de revelação".
license: MIT
---

# entradas-no-scroll

Entradas bonitas têm três ingredientes: **deslocar** (56 px ou meia linha), **desfocar** (6–10 px) e **defasar** (cada letra, palavra ou irmão um pouco depois do anterior). Elas ficam declaradas numa lista, não espalhadas pelo código, e somem quando a pessoa pede menos movimento.

Exemplo funcional: `exemplo/index.html`.

## Relação com outras skills

- **`motor-rolagem-vars`**: efeitos **contínuos** amarrados à rolagem (painel que abre junto com o scroll, título em parábola, cenas presas). Aqui ficam as entradas **disparadas uma vez**. O exemplo tem um mini motor só para o título gigante; num site com várias cenas, use o motor.
- **`hero-cinematografico`**: a entrada do topo da página (linhas mascaradas e palavra gigante), que acontece no carregamento, não na rolagem.
- **`gsap-scrolltrigger`**: se o projeto já usa GSAP, `ScrollTrigger.batch()` faz o mesmo papel do catálogo.

## 1. Catálogo declarativo

```js
// [seletor, tipo, escada em ms entre irmãos, atraso em ms]
const ENTRADAS = [
  [".cartao", "sobe", 110], [".foto", "zoom", 110, 120],
  [".lista li", "esq", 90], ["#lead", "sobe", 0, 500],
];
ENTRADAS.forEach(([sel, tipo, escada = 0, atraso = 0]) => $$(sel).forEach((el, i) => {
  el.dataset.rv = tipo;
  const d = atraso + i * escada; if (d) el.style.setProperty("--rd", `${d}ms`);
  io.observe(el);
}));
```

```css
[data-rv] { transition: opacity 1s var(--ease), transform 1.2s var(--ease), clip-path 1.3s var(--ease), filter 1s var(--ease);
            transition-delay: var(--rd, 0s); }
[data-rv="sobe"]:not(.visivel) { opacity: 0; transform: translateY(56px); }
[data-rv="esq"]:not(.visivel)  { opacity: 0; transform: translateX(-64px); }
[data-rv="zoom"]:not(.visivel) { opacity: 0; transform: scale(.86); filter: blur(10px); }
[data-rv="cortina"]:not(.visivel) { clip-path: inset(0 0 100% 0); }
```

- O observador: `threshold: .12`, `rootMargin: "0px 0px -8% 0px"` (entra um pouco depois de aparecer, não colado na borda), `unobserve` depois de entrar.
- **Remova `data-rv` ~2,4 s depois da entrada.** Senão o hover do cartão herda a transição lenta de 1,2 s.
- O `data-rv` é colocado **pelo JS**: sem JS, nada fica invisível.
- Escada de 80–120 ms entre irmãos; mais que isso parece lento.
- Curva única para tudo: `--ease: cubic-bezier(.2,.7,.2,1)` (sai rápido, assenta devagar).

## 2. Letras e palavras com desfoque, acessíveis

```js
function quebrar(el, porLetra) {
  const texto = el.textContent.trim().replace(/\s+/g, " ");
  el.setAttribute("aria-label", texto);                 // o leitor de tela lê a frase uma vez
  let n = 0;
  el.innerHTML = texto.split(" ").map((pal) => porLetra
    ? `<span class="rv-pal" aria-hidden="true">${[...pal].map((c) => `<span class="rv-l" style="--d:${n++ * 38}ms">${c}</span>`).join("")}</span>`
    : `<span class="rv-pal" aria-hidden="true"><span class="rv-l" style="--d:${n++ * 80}ms">${pal}</span></span>`).join(" ");
}
```

```css
.rv-pal { display: inline-block; white-space: nowrap; }      /* a palavra nunca quebra no meio */
.rv-l { display: inline-block; opacity: 0; transform: translateY(.5em) rotate(5deg); filter: blur(6px);
        transition: opacity .8s var(--ease), transform 1.05s var(--ease), filter .9s var(--ease); transition-delay: var(--d); }
.rv-texto.visivel .rv-l { opacity: 1; transform: none; filter: none; }
```

- Letra a letra (38 ms) só em títulos curtos (até ~30 caracteres). Títulos longos: palavra a palavra (80 ms).
- A rotação de 5° com desfoque dá a sensação de "tinta assentando"; só subir parece genérico.
- Variante de abertura: `--d = n × 24 ms + aleatório(110 ms)`, para não parecer máquina de escrever.
- Não quebre texto que contenha links ou ênfase (o `innerHTML` perde a marcação); quebre só títulos de texto puro.
- `aria-label` em `h1`/`h2` é lido pelos leitores de tela; confira no teste que o rótulo tem a frase inteira.

## 3. Painel que se abre (`clip-path`)

Uma seção escura "nasce" como cartão de cantos arredondados e cresce até a largura toda; o conteúdo sobe junto.

```css
.monta { clip-path: inset(0 0 0 0 round 0); transition: clip-path 1.3s var(--ease); }
.monta:not(.visivel) { clip-path: inset(8% 5% 0 5% round 64px 64px 0 0); }
.monta:not(.visivel) > * { translate: 0 80px; }
```

Versão amarrada à rolagem (abre conforme o scroll, com `--q`): skill `motor-rolagem-vars`. Nos dois casos, tire o `clip-path` quando terminar (`clip-path: none`) para não pagar pintura.

## 4. Título gigante que desliza

`clamp(84px, 19vw, 280px)`, peso fino, uma linha (`white-space: nowrap`), `aria-hidden` se for decorativo (repete algo que já está escrito). Desloca em parábola com a rolagem: `--tx = -(p - .45)² × 80vw`. Entra pela esquerda, alinha perto do meio da tela e volta a sair.

## 5. Cursor "Ver"

- Só com `(hover: hover) and (pointer: fine)`: no toque não existe cursor.
- Círculo de 96 px, segue o mouse com perseguição (`pos += (alvo - pos) * .2`) em `translate3d`; aparece sobre fotos (`.foto`) e some ao rolar.
- O laço de `requestAnimationFrame` **para sozinho** quando o cursor alcança o alvo.
- `pointer-events: none` e `aria-hidden`: é enfeite, a foto continua clicável e com nome acessível.

## 6. Movimento reduzido (`prefers-reduced-motion`)

- O JS não marca `data-rv` nem observa nada: tudo já aparece no lugar.
- As letras quebradas ficam visíveis (classe `visivel` aplicada direto) e o `aria-label` continua.
- Título gigante parado, cursor desligado, painel sem recorte.
- No CSS, uma rede de segurança: `@media (prefers-reduced-motion: reduce) { [data-rv], .rv-l { transition: none; opacity: 1; transform: none; filter: none; } }`.

## 7. Desempenho no celular

- `filter: blur()` animado é caro: no máximo ~10 elementos desfocando ao mesmo tempo na tela. Em listas longas, use só `sobe`.
- Anime só `opacity`, `transform`, `filter` e `clip-path`.
- **Entrada lateral não pode criar rolagem lateral**: um `translateX(64px)` perto da borda aumenta a largura da página. `overflow-x: clip` no `body` **não resolve** (ele é transferido para a janela). Coloque `overflow-x: clip` nas seções (`header, section { overflow-x: clip; }`); `clip` não cria contêiner de rolagem, então `position: sticky` continua funcionando.
- Um único `IntersectionObserver` para tudo, com `unobserve` após a entrada.
- Nada de entrada em conteúdo acima da dobra que demore mais de 1 s: o visitante acha que a página travou.

## Erros comuns

- Elementos invisíveis quando o JS falha (classe de "escondido" no HTML).
- Letras soltas lidas uma a uma pelo leitor de tela (faltou `aria-label` e `aria-hidden`).
- Tudo entrando do mesmo jeito: alterne `sobe`, `esq`/`dir` e `zoom` por tipo de bloco, não por capricho.
- Escada que faz o último cartão de uma grade de 12 entrar 1,5 s depois.

## Arquivos

- `exemplo/index.html`: catálogo, letras e palavras acessíveis, painel `.monta`, título gigante, cursor "Ver" e modo reduzido.
