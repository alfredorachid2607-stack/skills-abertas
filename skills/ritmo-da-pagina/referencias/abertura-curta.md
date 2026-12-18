# Abertura curta e pulável (código)

Regras: no máximo ~3 s sem interação; só na 1ª visita da sessão; pulada em movimento reduzido; botão "Pular" visível, com 44px, **fora** de qualquer `aria-hidden`; Esc, clique, roda e toque também pulam; nada de `preload` de imagem que só a abertura antiga usava; a página por baixo não fica travada.

## HTML

```html
<!-- no <head>, antes do CSS pintar: decide se a abertura nem aparece -->
<script>
try {
  if (sessionStorage.getItem('abertura-vista') ||
      matchMedia('(prefers-reduced-motion: reduce)').matches ||
      location.hash) document.documentElement.classList.add('sem-abertura');
} catch (e) {}
</script>

<!-- a camada decorativa pode ser aria-hidden; o botão fica FORA dela -->
<div class="abertura" id="abertura">
  <div class="abertura__arte" aria-hidden="true">…marca, objeto, partículas…</div>
</div>
<button class="pular" id="pular" type="button">Pular abertura</button>
```

Quem chega com `#contato` no link (anúncio, QR code, botão do Instagram) quer o contato, não o filme: por isso o `location.hash` também pula.

## CSS

```css
.sem-abertura .abertura, .sem-abertura .pular{ display:none }
.abertura{ position:fixed; inset:0; z-index:50; background:var(--escuro); transition:opacity .5s var(--ease), visibility .5s }
.abertura.fora{ opacity:0; visibility:hidden }
.pular{ position:fixed; z-index:51; top:max(16px, env(safe-area-inset-top)); right:16px; min-height:44px; padding:0 18px }
.pular[hidden]{ display:none }
```

## JS

```js
const DURACAO = 2600;                      // ms: a abertura inteira, não só o começo
const abertura = document.getElementById('abertura');
const pular = document.getElementById('pular');
let acabou = false;

function fimDaAbertura() {
  if (acabou) return;
  acabou = true;
  abertura.classList.add('fora');
  pular.hidden = true;
  document.body.style.overflow = '';        // se o molde travava a rolagem
  try { sessionStorage.setItem('abertura-vista', '1'); } catch (e) {}
  setTimeout(() => abertura.remove(), 600); // sai do DOM: não pesa mais nada
}

if (document.documentElement.classList.contains('sem-abertura')) fimDaAbertura();
else {
  setTimeout(fimDaAbertura, DURACAO);
  pular.addEventListener('click', fimDaAbertura);
  addEventListener('keydown', (e) => { if (e.key === 'Escape') fimDaAbertura(); });   // Tab segue livre até o botão
  addEventListener('wheel', fimDaAbertura, { once: true, passive: true });
  addEventListener('touchmove', fimDaAbertura, { once: true, passive: true });
}
```

Se a abertura espera imagens carregarem, ponha um teto (ex.: `Promise.race([carregou, espera(1500)])`): rede lenta não pode virar abertura de 10 s.

## Abertura "montável" (o visitante monta o objeto rolando)

Mesmo assim: monta sozinha depois de ~1,5 s parado, termina em ≤ 3 s, e Esc/botão pulam a qualquer momento.
