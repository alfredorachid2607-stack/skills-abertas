---
name: whatsapp-contextual
description: Faz cada botão de WhatsApp de um site montar uma mensagem diferente a partir do que a pessoa escolheu (serviço, data, período, itens, imóvel, plano, resposta de quiz), com wa.me + encodeURIComponent, número vindo dos dados do cliente e um botão flutuante que não cobre conteúdo no celular. Use sempre que um site de negócio local tiver "Fale no WhatsApp", "Agendar pelo WhatsApp", "Pedir orçamento", botão flutuante verde, link wa.me ou api.whatsapp.com, ou quando a conversão do site terminar numa conversa, mesmo que o pedido não diga "mensagem contextual".
license: MIT
---

# WhatsApp contextual

Num site de negócio local, quase toda conversão termina no WhatsApp. A diferença entre um site que vende e um que só "tem botão" é a primeira mensagem: quando ela já diz **o que a pessoa quer** ("Quero agendar Manutenção para sábado, 19/12, à tarde"), o atendente responde com horário e preço em vez de "Oi, em que posso ajudar?". Menos uma troca de mensagens = menos gente que desiste.

Exemplo funcionando: `exemplo/index.html` (abra direto no navegador, sem servidor).

## As regras, e por quê

1. **Um ponto de contato, uma mensagem.** Cada botão monta o texto a partir do estado da tela: o cartão sabe o serviço, o formulário sabe a data, a lista sabe os itens. Nunca use um "Olá!" genérico em mais de um lugar. Modelos prontos por tipo de ponto e por nicho em `referencias/modelos-de-mensagem.md`.
2. **O número vem dos dados do cliente**, num único lugar (`DADOS.whatsapp`), aceitando qualquer formato digitado (`(11) 9…`, `+55 11 …`). A função `numeroWa()` tira tudo que não é dígito, põe o `55` se faltar e valida (`55` + DDD + 8 ou 9 dígitos).
3. **Sem número válido, nada de número inventado.** O link cai em `https://api.whatsapp.com/send?text=…`, que abre o WhatsApp pedindo o contato. Número de exemplo só com **DDD 00** (`+55 (00) 00000-0000`, que não existe) e com uma faixa visível "número de exemplo" enquanto não for trocado. Números como `5511999999999` podem ser de alguém de verdade.
4. **`encodeURIComponent` no texto inteiro, sempre.** Quebra de linha vira `%0A`, `&` e `#` não quebram o link, acentos chegam certos. Não monte a query na mão nem use `encodeURI`.
5. **Prefira `<a href>` a `window.open`.** O `href` já fica pronto (atualizado a cada `input`), então funciona com toque longo, "abrir em nova aba", leitor de tela e bloqueador de pop-up do iOS. Use `target="_blank" rel="noopener"`.
6. **A mensagem é sempre válida, mesmo com escolha incompleta.** Sem data? "…de manhã, no próximo dia livre". Sem itens? "Pode me mandar a lista de itens disponíveis?". Não bloqueie o botão esperando o formulário perfeito.
7. **Datas sem erro de fuso.** `new Date("2026-12-19")` é meia-noite UTC e no Brasil vira dia 18. Separe ano, mês e dia e crie `new Date(a, m-1, d, 12)`. Formate com `toLocaleDateString("pt-BR", {weekday:"long", day:"2-digit", month:"2-digit"})`.
8. **Dinheiro em BRL legível.** `toLocaleString("pt-BR",{style:"currency",currency:"BRL"})` devolve `R$\u00a0480`; troque o U+00A0 por espaço comum na mensagem.
9. **Texto curto e em primeira pessoa**, como a pessoa escreveria: saudação, o pedido com os dados em `*negrito*` (formatação do WhatsApp), uma pergunta fácil de responder e uma assinatura de origem ("(vim pelo site)") que ajuda o dono a medir. Sem emoji obrigatório: alguns aparelhos antigos mostram quadradinhos.
10. **Nichos regulados mandam mensagem sem valor nem promessa** (saúde, advocacia, psicologia): "Gostaria de agendar uma avaliação" em vez de preço. Veja a seção no arquivo de modelos.

## Botão flutuante que não cobre conteúdo

O defeito mais comum em sites de negócio local: no celular, o botão verde (às vezes junto com redes sociais e um balão) fica em cima do CTA do hero, da legenda e dos campos de formulário. Regras do exemplo:

- **Um único flutuante.** Redes sociais vão para o rodapé ou para o menu, não empilhadas na borda.
- **Escondido enquanto o hero está na tela** (o hero já tem o CTA principal) e em qualquer seção marcada com `data-sem-flutuante`.
- **Escondido quando algo clicável passaria por baixo dele.** A cada rolagem (um `requestAnimationFrame` por vez) o script compara a caixa do botão, com 10px de folga, com a de `a, button, input, select, textarea, label, summary, [data-nao-cobrir]`. Marque legendas e avisos importantes com `data-nao-cobrir`.
- **Escondido com o teclado virtual aberto** (campo em foco num aparelho de toque) e com `dialog[open]`.
- **Posição com área segura:** `bottom: calc(16px + env(safe-area-inset-bottom))`, 56×56px, e o fim da página com `padding-bottom` suficiente para o último conteúdo subir acima dele.
- **O `<a>` não leva `transform`**; a animação fica num `<span class="bolha">` interno, para a posição medida não mudar com a animação.
- **Escondido de verdade:** `visibility:hidden` + `pointer-events:none`, não só `opacity:0`, para não receber toque invisível nem foco.
- Sem `backdrop-filter` em elemento fixo (repinta a cada rolagem e trava celular fraco).

Detalhes, variações (barra inferior, balão atrasado) e o teste de colisão em `referencias/botao-flutuante.md`.

## Como aplicar num site

1. Crie (ou ache) o bloco `DADOS` com `negocio`, `whatsapp`, `saudacao` e `assinatura`. Tudo que muda de cliente para cliente fica ali.
2. Copie o núcleo do exemplo: `numeroWa`, `linkWa`, `mensagem`, `brl`, `dataLonga` e `marcar`. São ~30 linhas sem dependência.
3. Links estáticos: `<a data-wa="Quero um orçamento." data-wa-ponto="hero">`. O script troca o `href` na carga.
4. Pontos dinâmicos (formulário, sacola, quiz, simulador): escute `input` no formulário e chame `marcar(botao, texto)` a cada mudança. Mostre a prévia da mensagem perto do botão (`aria-live="polite"`); a pessoa confia mais quando vê o que vai mandar.
5. Ponha o flutuante e marque com `data-sem-flutuante` o hero e as seções que já têm CTA de WhatsApp.
6. Meça: o exemplo empurra `{event:"whatsapp_clique", ponto}` para `dataLayer` quando ele existe. O `data-wa-ponto` diz qual porta converteu.

## Checagem antes de entregar

- Todo `href` de WhatsApp abre com texto e o texto diz o que foi escolhido (teste cada ponto, não só o hero).
- Nenhum número de exemplo publicado sem a faixa de aviso; nenhum `5500000000000` "escondido" em site final.
- Em 390px, rolando a página inteira, o flutuante nunca fica sobre link, botão ou campo, e a página não tem rolagem lateral.
- Datas escolhidas no `input[type=date]` chegam com o dia certo.

Para mensagens longas (sacola, pedido completo), veja a skill `pedido-com-sacola`. Para enviar mensagens pelo servidor (API oficial), isto não serve: é outro assunto.
