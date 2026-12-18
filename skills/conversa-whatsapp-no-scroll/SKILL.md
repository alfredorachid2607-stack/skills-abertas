---
name: conversa-whatsapp-no-scroll
description: Cria uma seção com um celular realista em que uma conversa de WhatsApp se escreve conforme a rolagem (mensagens, "digitando…", tiques azuis, foto, cartão de agenda), para mostrar o primeiro contato e reduzir o medo de chamar, com versão parada para movimento reduzido e um botão "ver a conversa inteira". Use quando um site de negócio local precisar de prova social, explicação de "como funciona", agendamento ou orçamento contado em forma de conversa, ou quando pedirem "mockup de WhatsApp", "conversa animada", "chat que aparece no scroll", mesmo sem dizer "scroll".
license: MIT
---

# Conversa de WhatsApp que se escreve com a rolagem

Em serviços de ticket médio ou alto (reforma, energia solar, clínica, imóveis), o que trava o contato é não saber **qual é o primeiro passo** nem como vai ser a conversa. Mostrar a conversa acontecendo responde isso sem texto de venda: "você manda a foto → recebe uma ideia de valor → marca a visita". A seção funciona como explicação do processo e como prova de que o atendimento é rápido e humano.

Exemplo funcionando: `exemplo/index.html`.

## Como funciona

- **A conversa mora no HTML** (`<ol class="msgs">` com `<li class="msg" data-de="eu|ele" data-h="09:12">`). Sem JS, ela aparece inteira; com leitor de tela, é lida inteira, com "Cliente, 09:12:" ou o nome do negócio antes de cada fala. Atributos opcionais: `data-foto="descrição"` (bolha com foto) e `data-evento="Título|Quando"` (cartão "Adicionar à agenda").
- **Tudo é derivado do progresso** `p` (0 a 1) da seção: quantas mensagens aparecem, se há "digitando…", quais tiques ficam azuis, qual passo do texto lateral está ativo e o status do topo ("online"/"digitando…"). Não há estado acumulado, então rolar para trás e para frente nunca quebra.
  - `pos = 1 + p/0.92 · (n − 1)`: a primeira mensagem já está lá quando a seção chega e a última chega com 8% de folga antes do fim.
  - "digitando…" aparece quando a próxima mensagem é da empresa e a fração passou de 0,35.
  - Tique azul ("lida") numa mensagem do cliente quando há resposta da empresa depois dela (ou ela está digitando).
- **Um `requestAnimationFrame` por rolagem**, só enquanto a seção está perto da tela (`IntersectionObserver` com `rootMargin`).
- **Mensagem escondida continua acessível**: some com `opacity:0` e `position:absolute`, não com `display:none` nem `visibility:hidden`.
- A lista usa `justify-content:flex-end` com `overflow:hidden`: as novas entram embaixo e as antigas saem por cima, como no aplicativo, sem rolagem interna.

## Versão parada (obrigatória)

- Liga sozinha com `prefers-reduced-motion: reduce`: a seção perde a altura extra e o `sticky`, todas as mensagens aparecem, sem "digitando…".
- **Também há um botão visível** "Ver a conversa inteira" (`aria-pressed`), e a escolha fica salva no aparelho (`localStorage` com `try/catch`). Muita gente não sabe onde fica a opção do sistema, e há quem a deixe desligada e mesmo assim prefira ler parado; o botão resolve as duas coisas sem depender de `?calmo` na URL.
- Animações infinitas ("digitando…") param com movimento reduzido.

## Ritmo e tamanho

- Altura da seção: `100dvh + n × 42dvh` (6 mensagens ≈ 350dvh). Mais que isso cansa; se a página já tem outras cenas presas, corte mensagens, não encurte o tempo de leitura de cada uma.
- No celular: o celular tem `--h: min(600px, 100dvh − 300px)` e largura `h × 0,5`, e o texto lateral vira um passo por vez embaixo dele. Confira que o mockup **e** o CTA cabem em 390×844.
- Use `100dvh` com `100vh` antes como reserva.

## Conteúdo da conversa

- **Rotule "Conversa ilustrativa"** perto do celular. É encenação; não pode parecer print de cliente real.
- 5 a 7 mensagens, frases curtas, horários plausíveis (1–3 min entre respostas). O cliente fala primeiro e termina com algo marcado (visita, pedido, horário), de preferência com o cartão de agenda.
- Valores na conversa: "a partir de" ou "valor de exemplo" até o cliente confirmar. Em nichos regulados, sem preço e sem promessa de resultado.
- Sem emoji como ícone de interface (tiques, câmera, agenda são SVG). Emoji dentro do texto da mensagem é opcional e com moderação.
- Feche a seção com um CTA de WhatsApp que repete o primeiro passo da conversa ("Mandar minha foto"), com mensagem contextual (veja a skill `whatsapp-contextual`).

Roteiros prontos por nicho em `referencias/roteiros.md`.

## Realismo da interface

Topo verde-petróleo com avatar de iniciais, nome e status; fundo bege com textura de pontos em CSS; chip "Hoje"; aviso de criptografia; bolhas com canto "cortado" do lado de quem fala (`border-top-right-radius:2px` no cliente); hora e tiques duplos em SVG dentro da bolha; barra de digitação decorativa (`aria-hidden`). Moldura do celular em CSS (sem imagem), com sombra longa e fraca.

## Checagem antes de entregar

- Em 390 e 1440px: sem rolagem lateral, mensagens aumentam de forma monotônica com a rolagem, "digitando…" aparece, no fim todas aparecem com tique azul, voltar a rolagem restaura o estado.
- O celular inteiro e o CTA cabem na tela do celular.
- `prefers-reduced-motion: reduce` e o botão ligam a versão parada; sem erro de console.
- O link do CTA abre o WhatsApp com a mensagem certa.
