# LGPD em formulário de contato e newsletter (resumo prático, não é parecer jurídico)

## Contato e orçamento

- **Base legal:** procedimentos preliminares a pedido do titular (a pessoa pediu para ser respondida). Não precisa de caixa de consentimento.
- **Mostrar:** para que os dados serão usados ("só para responder a este contato") e link para a política de privacidade do cliente.
- **Pedir só o necessário:** nome, um meio de contato e a mensagem. CPF, data de nascimento e endereço completo só se forem indispensáveis.
- **Campo de saúde, processo ou dado sensível:** evite no formulário aberto; prefira "conte em linhas gerais" e o detalhe na conversa.

## Newsletter e marketing

- **Base legal:** consentimento livre, informado e inequívoco.
- **Caixa desmarcada por padrão** e separada de qualquer outra aceitação (não junte com "li a política" nem com o envio do contato).
- **Texto do consentimento** diz o que vai chegar e como cancelar: "Aceito receber e-mails com novidades e ofertas. Posso cancelar a qualquer momento pelo link no fim de cada e-mail."
- **Registro do consentimento** (prova): o texto exato aceito, a data e hora (ISO), a página de origem. O exemplo envia `consentimento`, `consentimento_texto`, `consentimento_em` e `origem` junto com o e-mail.
- **Confirmação dupla (double opt-in):** o serviço de e-mail manda um link de confirmação; só quem confirma entra na lista. Evita cadastros de terceiros e melhora a entrega.
- **Descadastro** em um clique em todo e-mail.

## Para onde a inscrição vai

| Situação | Caminho honesto |
|---|---|
| Cliente ainda não tem ferramenta de e-mail | A inscrição chega no e-mail dele pelo mesmo serviço do formulário (com o registro do consentimento); ele importa para uma ferramenta de envio depois. |
| Cliente usa uma ferramenta de e-mail marketing | Use o formulário de inscrição da própria ferramenta (ou a API dela pelo servidor/função), com confirmação dupla ligada. |
| Nada configurado | Newsletter desligada com aviso. Nunca um campo que "inscreve" sem mandar a ninguém. |

## Política de privacidade (o mínimo que o cliente precisa publicar)

- Quem é o controlador (nome do negócio, CNPJ/CPF, contato).
- Quais dados o site coleta (formulário, newsletter, cookies e medição).
- Para que usa e por quanto tempo guarda.
- Com quem compartilha (o serviço de formulário, a ferramenta de e-mail, a hospedagem).
- Como a pessoa pede acesso, correção ou exclusão.

## Cookies e medição

Se o site usar medição com cookies, carregue-a só depois do aceite e ofereça recusar com o mesmo destaque de aceitar. Sem medição, não exiba banner de cookies só "por garantia".
