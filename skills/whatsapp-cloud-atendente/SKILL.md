---
name: whatsapp-cloud-atendente
description: Atende clientes pelo WhatsApp com a WhatsApp Cloud API oficial da Meta — envia mensagens de modelo (template) só para quem deu opt-in, responde dentro da janela de 24 horas, recebe mensagens por webhook com assinatura validada, registra opt-out ("PARAR", "SAIR") e mostra a caixa de entrada. Use sempre que o usuário quiser mandar mensagem no WhatsApp por código, automatizar atendimento, lembrete, confirmação de agendamento, chatbot de WhatsApp, WhatsApp Business API, ou responder clientes no WhatsApp, mesmo que ele não diga "Cloud API".
---

# whatsapp-cloud-atendente

Faz o Claude atender pelo WhatsApp como um bom atendente humano: responde rápido quem escreveu,
só puxa conversa com quem autorizou, e nunca manda nada sem o "pode enviar" do usuário.

## As três regras (e por quê)

1. **Opt-in obrigatório para mensagens iniciadas pela empresa.** A política do WhatsApp Business
   exige consentimento; sem ele, o número é denunciado, a qualidade cai e a conta é bloqueada. Por
   isso o script só envia modelo para números registrados com `optin-adicionar`, com a **origem** do
   consentimento (onde e como a pessoa aceitou). Não existe flag para pular isso, e não crie uma.
2. **Janela de 24 h.** Texto livre só pode ser enviado até 24 h depois da última mensagem do cliente.
   Fora disso, só modelo aprovado (e só com opt-in). O script confere pelo log do webhook.
3. **Confirmar antes de enviar.** Sem `--confirmar`, todo envio vira prévia. Mostre a prévia, espere
   o "sim" e só então envie. Para lote de lembretes, mostre a lista e o texto e peça um "sim" para o
   lote, enviando com intervalo (não em rajada).

Quem mandar "PARAR", "SAIR", "STOP", "CANCELAR" ou "DESCADASTRAR" vira opt-out automaticamente.
Respeite também pedidos em outras palavras ("não quero mais receber"): rode `optout`.

## Configuração (o usuário faz, uma vez)

Na Meta for Developers: app do tipo Business com o produto WhatsApp, número de telefone registrado,
usuário do sistema com token permanente. Variáveis de ambiente, nas configurações do ambiente:
`WHATSAPP_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_WABA_ID`, `WHATSAPP_APP_SECRET`,
`WHATSAPP_VERIFY_TOKEN` (um texto qualquer combinado com o painel do webhook) e, opcionalmente,
`WHATSAPP_GRAPH_VERSION`. Nada disso vai no chat.

Modelos (templates) são criados e aprovados no WhatsApp Manager. Categoria importa: **utilidade**
(confirmação, lembrete, status de pedido) e **marketing** (ofertas) têm preços e regras diferentes;
não disfarce marketing de utilidade.

## Fluxo de atendimento

1. **Receber.** O webhook precisa de uma URL pública HTTPS apontando para o servidor local:
   ```bash
   python3 scripts/whatsapp_api.py webhook --porta 8080
   ```
   (Em produção, rode atrás de um proxy HTTPS ou num servidor; o script valida `X-Hub-Signature-256`
   com `WHATSAPP_APP_SECRET` e recusa o que não for da Meta.) As mensagens vão para `mensagens.jsonl`.
2. **Ver a caixa:** `python3 scripts/whatsapp_api.py caixa` mostra cada conversa, as últimas mensagens
   e quanto tempo resta na janela de 24 h.
3. **Responder** (prévia → "sim" → `--confirmar`):
   ```bash
   python3 scripts/whatsapp_api.py responder --para 5511900000001 \
     --texto "Fazemos sim! Sábado das 9h às 13h. Quer que eu reserve um horário?" --responder-a wamid.XXX
   ```
   Marque como lida com `marcar-lida --mensagem-id wamid.XXX`.
4. **Iniciar conversa** (lembrete, confirmação) só com opt-in e modelo aprovado:
   ```bash
   python3 scripts/whatsapp_api.py modelos
   python3 scripts/whatsapp_api.py enviar-modelo --para 5511900000001 --modelo lembrete_consulta \
     --idioma pt_BR --variavel "Ana" --variavel "18/12 às 14h"
   ```

## Como escrever as respostas

- Curtas, uma ideia por mensagem, no tom do negócio. Termine com uma pergunta ou próximo passo claro.
- Não invente preço, prazo, estoque ou política: se não souber, diga que vai confirmar e pergunte ao
  usuário.
- Assunto sensível (saúde, dinheiro, reclamação séria, pedido de humano) → passe para uma pessoa.
- Nunca peça senha, código de verificação ou dados de cartão pelo WhatsApp.

## Registrar opt-in

```bash
python3 scripts/whatsapp_api.py optin-adicionar --telefone "(11) 90000-0001" \
  --origem "formulário do site em 17/12, caixa 'aceito receber pelo WhatsApp' marcada"
```
Uma pessoa que escreveu primeiro está na janela de 24 h, mas isso **não** é opt-in para marketing
depois. Se ela pedir para receber novidades, registre com a origem ("pediu na conversa de 17/12").

## Números do Brasil

O script normaliza para `55` + DDD + número. O `wa_id` que chega no webhook às vezes vem sem o 9
do celular; o script trata as duas formas como o mesmo contato no opt-in e na janela.

## Conferir na documentação

- Versão atual da Graph API e limites de envio por número (tiers de mensagens por 24 h).
- Preços por categoria de modelo e regras atuais de cobrança (por mensagem ou por conversa).
- Formato exato de componentes de modelo com cabeçalho, botões e mídia (o script cobre variáveis do
  corpo; para o resto, monte o JSON conforme a documentação).
- Política de opt-in e de qualidade do WhatsApp Business (texto mais recente).

Exemplo de payload de webhook (dados fictícios) em `exemplos/webhook_exemplo.json`, testável offline:
`python3 scripts/whatsapp_api.py processar-arquivo --arquivo exemplos/webhook_exemplo.json`.
