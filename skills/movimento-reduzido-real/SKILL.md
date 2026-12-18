---
name: movimento-reduzido-real
description: Faz a versão parada COMPLETA de um site com muita animação, ligada sozinha pelo prefers-reduced-motion do sistema (sem depender de ?calmo na URL) - sem abertura, entradas já visíveis, cenas presas viram lista, canvas/partículas/WebGL param, vídeo sem autoplay, rolagem suave desligada - mais um botão visível "Reduzir movimento". Traz padrões CSS/JS e um script Playwright que compara a página com e sem movimento reduzido. Use sempre que a pessoa falar em reduced motion, acessibilidade de animação, "o site dá enjoo/tontura", epilepsia, vestibular, "deixar parar as animações", modo calmo, WCAG de movimento, ou quando um site tiver scroll animado, intro, partículas ou cenas presas, mesmo que ninguém tenha pedido.
license: MIT
---

# movimento-reduzido-real

Sites imersivos (abertura cinematográfica, cenas presas de rolagem, partículas, objetos que se montam) são justamente os que mais incomodam quem tem sensibilidade vestibular, enxaqueca ou TDAH, e essas pessoas avisaram o sistema: ligaram "reduzir movimento" no celular ou no Windows. O erro comum é respeitar isso pela metade: tirar a paralaxe e algumas partículas, mas manter a abertura de 11 segundos e 14 telas de rolagem presa. Ou o contrário: construir uma versão parada ótima e deixá-la escondida atrás de `?calmo` na URL, que ninguém digita.

O objetivo aqui é uma **segunda versão do site, completa e parada**, que liga sozinha quando o sistema pede e também por um botão visível. Ela não é "o site quebrado sem animação": é o mesmo conteúdo, legível, em ordem, mais curto.

## Princípios

1. **Uma decisão, num lugar.** Um script no `<head>` põe `html.calmo` antes da primeira pintura, a partir de: URL (`?calmo`, `?movimento`, só para teste/demonstração) > escolha salva da pessoa > `prefers-reduced-motion`. Todo o CSS e o JS olham só para essa classe.
2. **O sistema liga sozinho.** Nunca condicione a versão parada a `?calmo`. Se o dono do site desligou animações no próprio computador e quer ver o movimento, ele usa o botão ou `?movimento`.
3. **Parar de verdade, não "mais devagar".** CSS (`animation`/`transition` a `.01ms`) resolve só metade. O JS também tem que parar: laço de rolagem, `requestAnimationFrame` de canvas, WebGL, WAAPI, vídeo, rolagem suave.
4. **O conteúdo continua inteiro.** Cena presa vira lista ou coluna; objeto aparece montado; conversa aparece completa; contador mostra o número final. Nada fica preso em `opacity:0` esperando uma entrada que nunca vem.
5. **Botão visível "Reduzir movimento"** no rodapé e no menu, com `aria-pressed`, salvo no `localStorage`. Ele também atende a regra de poder pausar o que se move sozinho por mais de 5 s.

## Como aplicar

1. Leia `referencias/padroes.md` (snippet do `<head>`, interruptor global de CSS, API `calmo()` + evento `movimento`, tabela componente por componente, botão) e veja `assets/exemplo-calmo.html`, que junta tudo e passa na checagem.
2. Faça o inventário do site: liste tudo que se move (abertura, entradas, títulos letra a letra, cenas presas, galeria horizontal, conversa, contadores, partículas, WebGL, vídeo, faixa, carrossel, cursor, paralaxe, aceno de slider, rolagem suave).
3. Para cada item, implemente o estado do modo calmo segundo a tabela de `referencias/padroes.md`. No JS, todo efeito pergunta `calmo()` antes de começar e escuta o evento `movimento` para ligar/desligar ao vivo.
4. Rode a checagem:
   ```bash
   node scripts/checar_movimento.js caminho/index.html
   node scripts/checar_movimento.js https://site.com.br --espera 3000 --saida mov
   ```
   Ele abre o site no celular duas vezes (normal e `prefers-reduced-motion: reduce`, **sem** `?calmo`) e reprova se, no modo reduzido, houver animação rodando, laço de `requestAnimationFrame` ativo com a página parada, camada de tela cheia (abertura) visível, cena presa (`sticky` em bloco de mais de 1,5 tela), vídeo tocando, `scroll-behavior: smooth`, ou texto que nunca aparece depois de rolar até o fim. Mostra lado a lado o número de telas da página (a versão calma costuma ficar bem mais curta) e avisa se falta o botão. Gera prints e `RELATORIO-MOVIMENTO.md`. Requer Node + Playwright com Chromium.
5. Olhe os prints do modo reduzido: a página tem que fazer sentido sozinha, sem buracos onde ficavam as cenas.

## Armadilhas

- `animation: none` global deixa invisíveis os elementos cuja animação de entrada começava em `opacity:0`. Use a duração mínima (`.01ms`) no global e `none` só nas infinitas que andam.
- `matchMedia` lido só uma vez: escute `change` para quem liga a opção com o site aberto (mas não passe por cima da escolha salva da pessoa).
- Biblioteca de rolagem suave (Lenis e parecidas) ou GSAP ScrollTrigger com `pin`: desligue/não crie em modo calmo (`ScrollTrigger.matchMedia` / `gsap.matchMedia()` ajudam).
- Abertura: além de não mostrar, chame a função que libera a página (muitos moldes travam o `overflow` do `body` até a abertura acabar).
- Leitor de tela: a lista que substitui a cena presa é ótima também para ele; o palco animado pode ficar `aria-hidden`.

Depois, rode também a skill `qa-site-artefato`, que repete essa checagem como parte do QA geral.
