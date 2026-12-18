---
name: qa-site-artefato
description: Checklist e script de QA (Playwright + Chromium, Node) para site estático de negócio local antes de dizer "pronto" ou mostrar ao cliente - abre o site em 390x844 e 1440x900, tira prints, mede rolagem lateral, alvos de toque menores que 44px, imagens quebradas, erros de console, uso de 100dvh, botões flutuantes (WhatsApp, redes) cobrindo o conteúdo, foco escondido do leitor de tela, WhatsApp falso e animação que não para com movimento reduzido, e gera um relatório .md. Use sempre que a pessoa pedir para testar, revisar, conferir, validar ou "dar uma olhada" num site, landing page ou artefato HTML, ver como fica no celular, achar bugs visuais, ou antes de publicar e entregar, mesmo que não fale em QA ou Playwright.
license: MIT
---

# qa-site-artefato

Um site de alto nível perde a venda por defeitos pequenos que quem fez não vê no próprio monitor: o botão do WhatsApp em cima da legenda do hero no celular, uma faixa que faz a página rolar de lado, um chip de 32px que o dedo erra, a imagem que não carregou, o número 5500000000000 no botão principal. Esta skill junta a checklist do que costuma falhar nesses sites e um script que mede o que dá para medir, com prints para olhar o resto.

A regra é simples: **só diga que o site está pronto depois de rodar o script e ler os prints.**

## 1. Rodar o script

```bash
node scripts/qa_site.js caminho/index.html                 # arquivo local
node scripts/qa_site.js https://site.com.br --saida qa       # site publicado
node scripts/qa_site.js index.html --espera 3000 --max-telas 12
```

Opções: `--saida` (pasta, padrão `qa-saida`), `--espera` (ms depois de carregar, padrão 1500; aumente se a abertura demora), `--max-telas` (até onde checar flutuantes, padrão 8), `--sem-pular` (não tenta pular a abertura com Esc/"Pular"), `--sem-movimento` (pula a passada com movimento reduzido).

Requer Node e Playwright com Chromium (`npm i playwright && npx playwright install chromium`). Depois de instalado, roda offline; sites com Google Fonts precisam de rede para as fontes.

O que ele faz, nas duas telas (celular com toque e computador):

- **Prints**: ao carregar (abertura), no topo depois de pular a abertura, e a página inteira.
- **Rolagem lateral**: tenta rolar de lado e lista os elementos que passam da borda.
- **Alvos de toque < 44px** (link dentro de frase é exceção, como no WCAG). No celular conta como falha.
- **Imagens quebradas**, requisições que falharam, respostas 4xx/5xx e mídia acima de 400 KB.
- **Erros de console** e exceções de JS.
- **`100dvh`**: regras de altura de tela em `vh`/`svh` sem `dvh` (no celular, `100vh` fica atrás da barra do navegador).
- **Flutuantes**: todo `position: fixed` pequeno (WhatsApp, redes, balão, aba) é testado contra textos, títulos e botões em várias posições de rolagem; só conta quando o flutuante está de fato por cima (`elementFromPoint`).
- **Foco dentro de `aria-hidden="true"`** (ex.: botão "Pular" dentro da abertura escondida do leitor de tela).
- **WhatsApp e telefone falsos** (zeros, dígitos repetidos, sequência), links de WhatsApp sem número, emoji como ícone, `img` sem `alt`, fontes que falharam.
- **Movimento reduzido**: com `prefers-reduced-motion: reduce`, conta animações ainda rodando, mede o laço de `requestAnimationFrame` com a página parada e acusa camada fixa de tela cheia (abertura que não pulou). Correção: skill `movimento-reduzido-real`.

Sai com código 1 se houver falha grave, e grava `RELATORIO-QA.md` na pasta de saída com tudo e os caminhos dos prints.

## 2. Ler os prints (sempre)

Abra os PNGs (a ferramenta de leitura de imagem mostra). Procure: texto sobre foto sem contraste, título cortado, primeira tela vazia (letras gigantes da cor do fundo), recorte com borda retangular aparente, foto paisagem cortada no celular (deveria ter versão retrato), dois CTAs brigando, flutuante sobre a legenda.

## 3. Checklist manual (o script não vê)

Conteúdo e nicho
- Nenhuma palavra, id, imagem ou cor de outro nicho: `gerador-de-nicho/scripts/vazamento_de_modelo.py` e `tema-por-nicho/scripts/checar_tema.py --js`.
- Botão principal e seções escuras na cor do nicho (nada de dourado herdado).
- Dados de exemplo marcados como tal, nenhum registro profissional inventado (skill `dados-do-cliente`).
- Regras do conselho do nicho e aviso de LGPD nos formulários (skill `conformidade-por-nicho`).

Conversão
- Todo botão faz alguma coisa de verdade: newsletter que só grava no navegador, formulário sem destino e "comprar" sem caminho são botões falsos.
- O WhatsApp leva uma mensagem com o contexto (serviço, combo, imóvel), e o número é o do cliente.
- Preço/contato alcançável em poucas telas; abertura curta e pulável (skill `ritmo-da-pagina`).

Celular
- Flutuantes só aparecem depois do hero, ou ficam longe dos CTAs; nunca sobre a legenda.
- Recorte retrato no hero; nada de `backdrop-filter` em elemento fixo (repinta a cada rolagem e trava celular fraco).
- Canvas com `devicePixelRatio` limitado (≤ 2) e animações pausadas fora da tela.

Acessibilidade
- Teclado: Tab percorre tudo em ordem visível, foco visível, modal prende o foco e fecha com Esc, slider anda com as setas (skill `modal-e-slider-acessiveis`).
- Títulos quebrados em letras têm `aria-label` no pai e `aria-hidden` nas letras.
- Contraste AA (o `checar_tema.py` cobre os tokens; texto sobre foto, só no print).

Peso
- Imagens em WebP/AVIF, com `width`/`height` ou `aspect-ratio`; abaixo da dobra, `loading="lazy"`.
- Nada de seção escondida baixando imagens pesadas (ex.: seção sazonal fora de época), nem `preload` de imagem que o JS descarta.

## 4. Entregar o resultado

Diga em poucas linhas: aprovado ou reprovado, as falhas graves com o elemento e a correção sugerida, e onde estão os prints e o relatório. Depois de corrigir, rode de novo: a afirmação "está pronto" vale só com o relatório novo aprovado.
