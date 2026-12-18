# Receitas extras para o motor de rolagem

## Cor da seção que muda conforme o item no meio da tela

O item que cruza o meio da tela grava `data-tom` na seção; o CSS troca `--bg` e `--ink` com transição. Não é amarrado a `p` (troca de cor contínua fica suja); é um gatilho.

```js
motor.cena(secao, () => {
  const meio = innerHeight / 2;
  const atual = itens.find((el) => { const r = el.getBoundingClientRect(); return r.top < meio && r.bottom > meio; });
  if (atual && secao.dataset.tom !== atual.dataset.tom) secao.dataset.tom = atual.dataset.tom;
}, { tipo: "atravessa" });
```

```css
.secao { background: var(--bg); color: var(--ink); transition: background-color .7s, color .7s; }
.secao[data-tom="mar"]   { --bg: #0F3B4A; --ink: #E9F2F2; }
.secao[data-tom="areia"] { --bg: #EADFC8; --ink: #2B2418; }
```

Para a cor interpolar suave dentro de gradientes, registre a variável: `@property --bg { syntax: "<color>"; inherits: true; initial-value: #fff; }`.

## Paralaxe por velocidade (profundidade de verdade)

Cada elemento declara a sua velocidade em `--v`. Pequenos e desfocados andam devagar (estão longe); grandes e nítidos andam rápido (estão perto).

```css
.flutua { translate: 0 calc((var(--p) - .5) * var(--v) * -1px); }
```
```html
<img class="flutua" style="--v:120" …>   <!-- perto -->
<img class="flutua" style="--v:30; filter: blur(2px)" …>   <!-- longe -->
```

Não use paralaxe em texto de leitura e desligue no modo calmo.

## Contador amarrado à rolagem

```js
motor.cena(bloco, (p) => { num.textContent = Math.round(motor.suave(motor.fase(p, .2, .6)) * 1200).toLocaleString("pt-BR"); }, { tipo: "atravessa" });
```

Use `font-variant-numeric: tabular-nums` para o número não "tremer" de largura. Mostre o valor final no HTML (leitores de tela e modo calmo leem certo) e só reescreva quando o motor estiver ligado. Use apenas números reais ou marcados como exemplo.

## Galeria horizontal presa

Veja a skill `galeria-horizontal-presa` (versão acessível no celular, com `scroll-snap`).

## Se o projeto já usa GSAP

O desenho é o mesmo; só troca quem calcula `p`:

```js
ScrollTrigger.create({ trigger: cena, start: "top top", end: "bottom bottom", scrub: true,
  onUpdate: (st) => { const p = st.progress; cena.style.setProperty("--a", suave(fase(p, .02, .18)).toFixed(4)); } });
```

Mantenha o CSS por variáveis: ele continua funcionando sem GSAP (estado final) e no modo calmo.

## Checklist rápido

- [ ] Um único `requestAnimationFrame` agendado por evento de rolagem.
- [ ] Medidas guardadas; nada de `getBoundingClientRect` por seção a cada quadro (exceto a cena visível que precisa).
- [ ] Estado final declarado no CSS.
- [ ] Modo calmo: motor desligado, seções sem altura extra, palco sem `sticky`.
- [ ] Celular: 300vh no máximo por cena, `100dvh`, sem `backdrop-filter` fixo.
