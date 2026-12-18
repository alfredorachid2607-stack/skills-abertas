---
name: regua-antes-depois
description: Régua arrastável que compara duas imagens do mesmo enquadramento - antes × depois (reforma, limpeza, restauração, paisagismo) ou foto × camadas (a mesma foto com e sem medidas, anotações, planta, leitura técnica, a "régua educativa") - acessível de verdade - role="slider" com setas, Home/End e Page Up/Down, arrasto por mouse e dedo com captura de ponteiro sem travar a rolagem vertical, limite de 2 a 98% e um "aceno" que mostra que dá para arrastar. Use sempre que pedirem comparador, before/after, slider de imagem, "mostrar a diferença" ou quando um nicho regulado não pode mostrar antes e depois de pessoas e precisa ensinar com a mesma foto anotada.
license: MIT
---

# regua-antes-depois

Duas imagens empilhadas, a de cima recortada por `clip-path` na posição da régua. Simples de fazer e fácil de errar na acessibilidade e no toque; esta skill resolve as duas coisas.

Exemplo funcional: `exemplo/index.html` (sala antes × depois, e planta × medidas).

## Relação com outras skills

- **`linhas-sobre-foto`**: as camadas SVG de anotações (linhas, medidas, rótulos) servem de lado "com leitura" da régua educativa.
- **`objeto-que-se-monta`**: os mesmos recortes do objeto podem formar o lado "camadas" (foto × peças desenhadas).
- **`maquete-para-foto`**: transição maquete → foto amarrada à rolagem; a régua é a versão que o visitante controla.

## 1. Duas variantes

- **Antes × depois**: reforma, limpeza de estofado, pintura, jardim, restauração de móvel, polimento de carro. As duas fotos precisam do **mesmo enquadramento e da mesma luz** (tripé, mesma hora, mesma lente). Se não houver fotos reais, não invente: use ilustração e marque "Imagem ilustrativa".
- **Foto × camadas (régua educativa)**: a **mesma** imagem com e sem a leitura técnica — planta × medidas, fachada × materiais, conta de luz × campos explicados, contrato × cláusulas de atenção, postura × linhas de avaliação. É a forma ética de "antes e depois" em saúde e outros nichos regulados, que não podem mostrar resultado de pessoas.

## 2. Marcação

```html
<div class="regua" data-regua>
  <img class="regua__img regua__img--b" src="depois.webp" alt="Depois: …">   <!-- base, inteira -->
  <img class="regua__img regua__img--a" src="antes.webp"  alt="Antes: …">    <!-- por cima, recortada -->
  <span class="regua__rot regua__rot--a" aria-hidden="true">Antes</span>
  <span class="regua__rot regua__rot--b" aria-hidden="true">Depois</span>
  <div class="regua__linha" aria-hidden="true"></div>
  <div class="regua__puxador" tabindex="0" role="slider" aria-valuemin="0" aria-valuemax="100" aria-valuenow="50"
       aria-label="Comparar antes e depois"></div>
</div>
```

```css
.regua { --c: 50%; position: relative; aspect-ratio: 8 / 5; overflow: hidden; touch-action: pan-y; user-select: none; }
.regua__img--a { clip-path: inset(0 calc(100% - var(--c)) 0 0); }
.regua__linha, .regua__puxador { left: var(--c); }
.regua__rot--a { opacity: clamp(0, calc((var(--cn) - 12) / 10), 1); }   /* rótulo some quando o lado fica estreito */
```

- As duas imagens com `alt` próprio: o leitor de tela descreve as duas.
- Puxador de 48–52 px, branco com sombra, ícone de setas; linha de 2 px.
- Proporção fixa (`aspect-ratio`) e `width`/`height` nas imagens: sem salto de layout.

## 3. Interação

```js
function por(v) {
  v = Math.min(98, Math.max(2, v));                         // nunca some na borda
  c.style.setProperty("--c", v + "%"); c.style.setProperty("--cn", v);
  pux.setAttribute("aria-valuenow", Math.round(v));
  pux.setAttribute("aria-valuetext", `${Math.round(v)}% antes, ${100 - Math.round(v)}% depois`);
}
c.addEventListener("pointerdown", (e) => { c.setPointerCapture(e.pointerId); … });   // arrasto não se perde fora da imagem
```

- **Ponteiro na régua inteira**, não só no puxador: clicar em qualquer ponto leva a régua até lá.
- `setPointerCapture`: o arrasto continua mesmo se o dedo ou o mouse sair da imagem.
- **Toque sem travar a página**: `touch-action: pan-y` deixa o navegador rolar na vertical; no JS, espere 6 px de movimento e só arraste se o gesto for mais horizontal que vertical.
- **Teclado** no puxador: ← → (±5), ↑ ↓ (±5), Shift (×2), Page Up/Down (±20), Home (2%), End (98%). `preventDefault` só nessas teclas.
- `aria-valuetext` diz o que a pessoa está vendo, não só o número.

## 4. O "aceno"

Na primeira vez que a régua aparece (50% visível), ela balança sozinha: senoide amortecida de 1,8 s em volta do meio (`50 + sin(k·2π) × -20 × (1 - k)`), começando 350 ms depois. Para na hora se a pessoa tocar. Mostra que dá para arrastar sem precisar de texto "arraste".

## 5. Movimento reduzido (`prefers-reduced-motion`)

- Sem aceno: a régua começa parada no meio.
- Rótulos sem transição.
- Arrasto e teclado continuam (são ações da pessoa, não animação).

## 6. Desempenho no celular

- `clip-path: inset()` é barato; não anime `width` da imagem de cima (refaz layout).
- Imagens em WebP no tamanho exibido (×1,5); a de baixo pode ter `loading="lazy"` se estiver longe do topo — as duas devem chegar juntas (`decoding="async"`), senão aparece meia régua vazia.
- Nada de laço contínuo: só o aceno usa `requestAnimationFrame`, uma vez.
- Rótulos e puxador longe das bordas laterais (gestos de voltar do sistema no celular).

## Erros comuns

- Fotos com enquadramentos diferentes (a régua "corta" objetos que mudam de lugar).
- Antes × depois de pessoas em nicho que proíbe (saúde, estética regulada): use a régua educativa.
- `touch-action: none` na régua: a página não rola quando o dedo começa em cima dela.
- Slider sem nome, sem `aria-valuetext` ou sem teclado.
- Limite 0–100%: o puxador some na borda e a pessoa não acha mais.

## Arquivos

- `exemplo/index.html`: duas réguas (antes × depois e planta × medidas) com o mesmo código, aceno, teclado e toque.
