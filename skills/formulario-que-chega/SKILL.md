---
name: formulario-que-chega
description: Faz o formulário de contato de um site estático chegar de verdade no e-mail do cliente sem servidor próprio (Web3Forms ou Formspree, com a chave fora do repositório e injetada no deploy) e uma newsletter que realmente envia a inscrição, com consentimento LGPD registrado (texto, data, origem), validação acessível, antirrobô, estados de enviando/erro/sucesso honestos e queda para o WhatsApp com o texto digitado quando não houver configuração; nunca grava no aparelho fingindo que enviou. Use sempre que um site tiver formulário de contato, orçamento, "trabalhe conosco", newsletter, "receba novidades", campo de e-mail no rodapé, ou quando um formulário existente só mostrar "obrigado" sem mandar nada a ninguém.
license: MIT
---

# Formulário que chega

O defeito mais caro de site de negócio local é o formulário que diz "Obrigado! Entraremos em contato" e não manda nada a ninguém (grava no `localStorage` ou só faz `alert`). O visitante acha que foi atendido, o dono nunca fica sabendo, e a venda some em silêncio. Esta skill garante o contrário: **"enviado" aparece só quando o serviço de e-mail confirma**, e sem configuração o formulário diz isso e oferece o WhatsApp com o texto já escrito.

Exemplo funcionando: `exemplo/index.html` (sem configuração cai no WhatsApp; com `window.FORM_CONFIG` envia).

## Regras, e por quê

1. **Sucesso só com confirmação do serviço.** `fetch` com `Accept: application/json`; Web3Forms só conta se `success === true`, Formspree se `r.ok` e sem `errors`. Um 200 com `success:false` (chave errada) é erro.
2. **Sem configuração, sem fingimento.** Aviso visível, botão vira "Enviar pelo WhatsApp" e abre a conversa com nome, mensagem e telefone digitados; o texto de retorno diz que a mensagem só chega quando a pessoa tocar em enviar lá. A newsletter fica **desligada** com aviso (não há alternativa honesta para inscrição).
3. **Nada de `localStorage` no lugar do envio.** Salvar rascunho é aceitável; salvar "inscritos" no aparelho do visitante não é envio.
4. **Chave fora do repositório.** A página tem só um marcador (`/*__FORM_CONFIG__*/`) e `window.FORM_CONFIG = window.FORM_CONFIG || null`. O deploy troca o marcador pela configuração vinda de uma variável de ambiente ou segredo da hospedagem (ou de um `config.local.js` no `.gitignore`). Passo a passo em `referencias/configuracao-e-deploy.md`.
   - Seja honesto com o cliente: a chave de acesso do Web3Forms (ou o id do Formspree) **fica visível no HTML publicado**, porque o navegador precisa dela. Ela só permite mandar e-mail para a caixa do próprio cliente; mantê-la fora do repositório evita que robôs a colham em repositórios públicos e permite trocar sem mexer no código. Proteja com restrição de domínio (quando o plano permitir), pote de mel e, se precisar, captcha do próprio serviço.
5. **Adaptadores por serviço** (`PROVEDORES.web3forms`, `PROVEDORES.formspree`): cada um diz a URL, o corpo e o que é sucesso. Trocar de serviço não mexe no resto.
6. **Estados claros:** botão desabilitado com "Enviando…" e `aria-busy`; tempo limite de 15 s (`AbortController`); sem internet (`navigator.onLine`) avisa antes de tentar; erro com o motivo, "Tentar de novo", WhatsApp com o texto, e **os campos continuam preenchidos**; sucesso limpa o formulário e diz o que acontece agora ("responde em até 1 dia útil").
7. **Validação acessível:** rótulo visível em todo campo, erro embaixo do campo dizendo como corrigir, validação no `blur` (não a cada tecla), foco no primeiro campo com erro, `aria-invalid`, `aria-describedby`, `role="status"`/`role="alert"` na área de estado, `type`/`inputmode`/`autocomplete` certos, alvos de 48px.
8. **Antirrobô sem atrapalhar gente:** campo pote de mel fora da tela (`tabindex="-1"`, `aria-hidden`) e tempo mínimo de ~2,5 s entre abrir a página e enviar. Robô detectado recebe "Não foi possível enviar", não um "enviado" falso.
9. **LGPD:**
   - Contato: a base é o próprio pedido da pessoa; basta o aviso "Usamos seus dados só para responder" com link para a política de privacidade do cliente.
   - Marketing (newsletter ou "quero novidades"): **caixa de consentimento desmarcada por padrão**, separada do contato, com texto que diz o que será enviado e como cancelar. Envie junto o registro: `consentimento: "sim"`, o texto exato aceito, a data em ISO e a página de origem.
   - Prefira um serviço de e-mail com confirmação dupla (double opt-in) para a lista. Detalhes em `referencias/lgpd.md`.

## Como aplicar

1. Crie a conta do serviço no e-mail **do cliente** (Web3Forms gera a chave por e-mail; Formspree gera o id do formulário).
2. Copie o HTML dos formulários, o CSS de estados e o script do exemplo.
3. Ponha o marcador `/*__FORM_CONFIG__*/` no `<head>` e configure a troca no deploy.
4. Ajuste `DADOS` (nome, WhatsApp, link da política de privacidade).
5. Teste os três cenários abaixo antes de dizer que está pronto.

## Checagem antes de entregar

- Sem configuração: aviso visível, WhatsApp abre com o texto digitado, nenhuma chamada a serviço de e-mail, nenhuma frase "enviada".
- Com configuração (interceptando a requisição no Playwright): o corpo tem chave, campos e assunto; `success:false` e status 500 mostram erro, mantêm o texto e oferecem tentar de novo e WhatsApp; só `success:true` mostra "Mensagem enviada".
- Newsletter sem marcar o consentimento não envia; marcada, envia com texto e data do consentimento.
- Um envio de verdade feito pelo cliente chegou na caixa de entrada (e não no spam) antes de publicar.
- Nenhuma chave real no repositório (`git grep -n "access_key\|formspree.io/f/"` só acha o código, não valores).
