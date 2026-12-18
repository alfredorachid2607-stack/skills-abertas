# Padrões: modal, slider e passos de quiz

Exemplo funcionando de 1 e 3 (modal nativo e régua): `assets/exemplo.html`.

## Índice
1. Modal com `<dialog>` nativo (recomendado)
2. Modal sem `<dialog>` (quando não der para usar)
3. Slider / régua arrastável
4. Alternativa simples: `input type="range"` por cima
5. Quiz e passos: para onde vai o foco
6. Checklist rápida

## 1. Modal com `<dialog>` nativo (recomendado)

`showModal()` já entrega: camada de cima (sem briga de z-index), resto da página inerte (teclado e leitor de tela não saem), Esc fecha (evento `cancel`), `::backdrop` para o véu. O que ainda é com você: foco inicial, devolver o foco sem pular a página, clique no fundo, travar a rolagem e o visual de folha no celular.

```html
<button type="button" data-abre="m-servico" aria-haspopup="dialog">Ver detalhes</button>

<dialog class="modal" id="m-servico" aria-labelledby="m-servico-titulo">
  <div class="modal__corpo">
    <button class="modal__fechar" type="button" data-fecha aria-label="Fechar">✕</button>
    <h2 id="m-servico-titulo">Título do serviço</h2>
    …
  </div>
</dialog>
```

```js
let quemAbriu = null;
document.querySelectorAll('[data-abre]').forEach((b) => b.addEventListener('click', () => {
  const d = document.getElementById(b.dataset.abre);
  quemAbriu = b;
  d.showModal();
  d.querySelector('[data-fecha]')?.focus();          // foco previsível: o fechar
}));
document.querySelectorAll('dialog.modal').forEach((d) => {
  d.addEventListener('click', (e) => { if (e.target === d) d.close(); });   // clique no véu
  d.querySelectorAll('[data-fecha]').forEach((x) => x.addEventListener('click', () => d.close()));
  d.addEventListener('close', () => { quemAbriu?.focus({ preventScroll: true }); quemAbriu = null; });
});
```

```css
dialog.modal{ border:0; padding:0; border-radius:var(--raio); width:min(560px, calc(100% - 32px)); max-height:min(86dvh,720px) }
dialog.modal::backdrop{ background: color-mix(in srgb, var(--escuro) 55%, transparent) }
.modal__corpo{ overflow:auto; max-height:inherit }        /* rola dentro, não a página */
html:has(dialog[open]){ overflow:hidden }                 /* trava a página por trás */
@media (max-width:640px){                                 /* folha inferior no celular */
  dialog.modal{ margin:auto 0 0; width:100%; max-width:100%; border-radius:24px 24px 0 0; max-height:88dvh }
}
```

Por que `preventScroll: true`: sem ele, devolver o foco a um botão fora da tela faz a página saltar, e a pessoa perde o lugar onde estava.

Para clicar no véu e fechar, alguns navegadores já aceitam `<dialog closedby="any">`; mantenha o código acima até o suporte ficar amplo.

## 2. Modal sem `<dialog>`

Use só se o molde não permitir `<dialog>`. Precisa de tudo o que o nativo dava de graça:

```html
<div class="modal" id="m" role="dialog" aria-modal="true" aria-labelledby="m-titulo" hidden>…</div>
```

```js
const FOCAVEIS = 'a[href], area[href], button:not([disabled]), input:not([disabled]):not([type=hidden]), select:not([disabled]), textarea:not([disabled]), summary, iframe, [contenteditable], [tabindex]:not([tabindex="-1"])';
let voltar = null;

function abrir(modal) {
  voltar = document.activeElement;
  modal.hidden = false;
  // o resto da página vira inerte (teclado e leitor de tela)
  [...document.body.children].forEach((el) => { if (el !== modal && !el.contains(modal)) el.inert = true; });
  document.documentElement.style.overflow = 'hidden';
  (modal.querySelector('[data-fecha]') || modal.querySelector(FOCAVEIS))?.focus();
  modal.addEventListener('keydown', teclas);
}
function fechar(modal) {
  modal.hidden = true;
  [...document.body.children].forEach((el) => { el.inert = false; });
  document.documentElement.style.overflow = '';
  modal.removeEventListener('keydown', teclas);
  voltar?.focus({ preventScroll: true });
}
function teclas(e) {
  const modal = e.currentTarget;
  if (e.key === 'Escape') { e.preventDefault(); fechar(modal); return; }
  if (e.key !== 'Tab') return;
  const itens = [...modal.querySelectorAll(FOCAVEIS)].filter((el) => el.offsetParent !== null || el === document.activeElement);
  if (!itens.length) return;
  const primeiro = itens[0], ultimo = itens[itens.length - 1];
  if (e.shiftKey && document.activeElement === primeiro) { e.preventDefault(); ultimo.focus(); }
  else if (!e.shiftKey && document.activeElement === ultimo) { e.preventDefault(); primeiro.focus(); }
}
```

Erros comuns que esse código evita: lista de focáveis só com `a, button` (pula `input` e `[tabindex]`); sem `inert` no resto (o leitor de tela sai do modal no modo de navegação); foco devolvido sem `preventScroll`; modal com `aria-hidden` no próprio diálogo.

## 3. Slider / régua arrastável

Serve para antes e depois, foto × planta, foto × medidas, régua de valor.

```html
<div class="regua" id="regua">                <!-- touch-action: pan-y -->
  <div class="regua__img regua__img--a" aria-hidden="true">…</div>
  <div class="regua__img regua__img--b" aria-hidden="true">…</div>   <!-- clip-path: inset(0 0 0 var(--x)) -->
  <div class="regua__puxador" role="slider" tabindex="0"
       aria-label="Comparar planta e medidas" aria-describedby="regua-dica"
       aria-valuemin="2" aria-valuemax="98" aria-valuenow="50"
       aria-valuetext="50% planta, 50% medidas"><span></span></div>
</div>
<p id="regua-dica">Arraste o puxador ou use as setas do teclado.</p>
```

Regras:
- **Teclado**: ←/↓ e →/↑ (±5), PageUp/PageDown (±10), Home/End (limites). `preventDefault()` só nessas teclas.
- **Ponteiro**: `pointerdown` na área inteira (não só no puxador), `setPointerCapture` para o arrasto não se perder fora da imagem, `pointermove`/`pointerup`/`pointercancel`.
- **Toque**: `touch-action: pan-y` na área: o dedo na horizontal arrasta, na vertical rola a página.
- **Limites 2–98%**: o puxador nunca some na borda.
- **Alvo**: puxador com pelo menos 44×44px (o círculo visível pode ser menor que a área de toque).
- **`aria-valuetext`** diz o que o número significa ("70% antes, 30% depois").
- **Aceno** (um balanço amortecido de ~1,8 s quando entra na tela) ensina o gesto sem texto; para ao primeiro toque ou tecla e não acontece com `prefers-reduced-motion`.
- Imagens comparadas no mesmo enquadramento e tamanho; as duas `aria-hidden`, e o significado vai no rótulo e na legenda.

O código completo está em `assets/exemplo.html`.

## 4. Alternativa simples: `input type="range"` por cima

Quando não precisar de puxador customizado, um `range` transparente sobre a imagem já é acessível por teclado, toque e leitor de tela:

```html
<label class="sr-only" for="comp">Comparar antes e depois</label>
<input id="comp" type="range" min="2" max="98" value="50" class="regua__range"
       oninput="this.parentElement.style.setProperty('--x', this.value + '%')">
```
```css
.regua__range{ position:absolute; inset:0; width:100%; height:100%; opacity:0; cursor:ew-resize; margin:0 }
.regua__range:focus-visible + .regua__puxador span{ outline:3px solid var(--foco) }
```

## 5. Quiz e passos: para onde vai o foco

Trocar o `innerHTML` do passo joga o foco no `<body>`: quem usa teclado volta ao topo, e o leitor de tela fica mudo.

```html
<div id="quiz" aria-live="polite">
  <h3 id="quiz-titulo" tabindex="-1">Pergunta 2 de 4</h3>
  …
</div>
```
```js
function mostrarPasso(n) {
  renderizar(n);                                         // troca as opções
  document.getElementById('quiz-titulo').focus({ preventScroll: true });
}
```

Opções como `<button>` (ou rádios com `<fieldset><legend>`), nunca `div` clicável. Inclua "Prefiro não dizer" quando a pergunta for pessoal.

## 6. Checklist rápida

- Modal: abre pelo teclado; foco entra (no fechar); Tab e Shift+Tab ficam dentro; Esc fecha; foco volta ao botão sem pular a página; fundo inerte; nome acessível (`aria-labelledby`); rola por dentro; folha inferior no celular.
- Slider: focável; nome e `aria-valuetext`; setas, PageUp/PageDown, Home/End; arrasto com captura; `touch-action: pan-y`; 44px; aceno respeita movimento reduzido.
- Quiz: foco no título do novo passo; `aria-live="polite"`; opções são botões.
- Rode `node scripts/testar_componentes.js index.html`.
