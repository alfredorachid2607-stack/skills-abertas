---
name: modal-e-slider-acessiveis
description: Padrões prontos e testados de modal (diálogo) acessível - dialog nativo com showModal, foco que entra e fica preso, Esc, fundo inerte, foco devolvido sem pular a página, folha inferior no celular - e de slider/régua arrastável (antes e depois, foto x planta) operável por teclado, mouse e toque com role="slider" e aria corretos, mais o foco certo ao trocar passos de quiz. Inclui um script Playwright que testa modais e sliders da página pelo teclado. Use sempre que for criar ou revisar um modal, popup, janela de detalhes, lightbox, folha inferior, comparador antes/depois, régua, slider, carrossel com arrasto ou quiz em passos, ou quando a pessoa falar em acessibilidade, teclado, leitor de tela, "o modal não fecha com Esc", "o foco se perde", mesmo que não diga "ARIA".
license: MIT
---

# modal-e-slider-acessiveis

Modal e slider são os dois componentes que mais aparecem em site de negócio local (detalhes do serviço, galeria, antes e depois, planta × medidas) e os que mais quebram para quem usa teclado ou leitor de tela: o foco fica atrás do modal, o Esc não fecha, a página salta ao fechar, o slider só funciona com o dedo. Esta skill traz as versões certas, prontas para copiar, e um teste automático.

## Modal: use o `<dialog>` nativo

`dialog.showModal()` dá de graça o que mais dava trabalho: camada de cima, resto da página inerte (teclado e leitor de tela não escapam), Esc, véu (`::backdrop`). Complete com:

1. `aria-labelledby` apontando para o título.
2. Foco inicial no botão de fechar (previsível) ou no primeiro campo.
3. Ao fechar, devolver o foco a quem abriu com `focus({ preventScroll: true })`, para a página não pular.
4. Clique no véu fecha; `html:has(dialog[open]) { overflow: hidden }` trava a rolagem por trás; o conteúdo rola por dentro.
5. No celular, folha inferior (`margin: auto 0 0`, cantos de cima arredondados, `max-height: 88dvh`).
6. Botão que abre: `<button type="button" aria-haspopup="dialog">`.

Se o `<dialog>` não for possível, a versão com `role="dialog" aria-modal="true"`, `inert` no resto da página e Tab circular com **todos** os focáveis está em `referencias/padroes.md` (seção 2).

## Slider / régua

1. `role="slider"`, `tabindex="0"`, `aria-label`, `aria-valuemin/max/now` e `aria-valuetext` com o significado ("70% antes, 30% depois").
2. Teclado: setas (±5), PageUp/PageDown (±10), Home/End.
3. Ponteiro na área inteira com `setPointerCapture`; `touch-action: pan-y` para o dedo na vertical continuar rolando a página.
4. Limites de 2 a 98%, puxador com área de 44px ou mais.
5. Aceno de ~1,8 s ao aparecer para ensinar o gesto, que para no primeiro toque e não acontece com movimento reduzido.

Alternativa mais simples e igualmente acessível: `input type="range"` transparente por cima da imagem (seção 4 das referências).

## Quiz e passos

Ao trocar o passo, mande o foco para o título do novo passo (`tabindex="-1"`, `focus({ preventScroll: true })`) dentro de uma região `aria-live="polite"`. Opções são `<button>` ou rádios com `<fieldset>`, nunca `div` clicável.

## Arquivos

- `assets/exemplo.html`: modal nativo + régua funcionando juntos (passa no teste).
- `referencias/padroes.md`: código comentado dos três componentes, a versão sem `<dialog>`, a alternativa com `range` e a checklist.
- `scripts/testar_componentes.js`: o teste.

## Testar

```bash
node scripts/testar_componentes.js caminho/index.html
node scripts/testar_componentes.js index.html --abrir "#ver-servico,.card__mais" --saida comp
```

O script acha os botões que abrem diálogos (`aria-haspopup="dialog"`, `aria-controls`, `data-abre`, `data-modal` ou `--abrir`), ativa cada um **pelo Enter** e confere: abriu `<dialog>` modal ou `aria-modal="true"`, tem nome acessível, o foco entrou, 25 Tabs e 5 Shift+Tabs não saem, Esc fecha, o foco volta ao botão e a página não pulou. Para cada `[role=slider]` e `input[type=range]`: nome, focável, aria-value*, setas, Home/End, alvo de 44px, arrasto com o mouse e `touch-action`. Sai com código 1 se algo falhar e grava `RELATORIO-COMPONENTES.md`. Requer Node + Playwright com Chromium.

Faça também um teste à mão com leitor de tela (NVDA no Windows, VoiceOver no Mac/iPhone, TalkBack no Android): abra o modal, ouça o título, feche com Esc; mova a régua com as setas e ouça o `aria-valuetext`.
