# LGPD nos formulários de site de negócio local

> Resumo orientativo da Lei 13.709/2018 (LGPD) aplicado a formulários simples. Não é parecer jurídico; confira as orientações vigentes da ANPD e, em caso de dados sensíveis (saúde, por exemplo), fale com um advogado.

## O mínimo em todo formulário

1. **Peça só o necessário** (minimização). Para retornar um contato: nome e um meio de contato. CPF, data de nascimento e endereço completo raramente são necessários no primeiro contato.
2. **Diga para que serve**, perto do botão, em uma ou duas linhas:
   > Usamos seu nome e telefone só para responder a este pedido. Veja a [Política de privacidade](#privacidade).
3. **Política de privacidade acessível** (link no formulário e no rodapé) dizendo: quem é o controlador (nome/razão social, CNPJ quando houver, contato), quais dados coleta, para quê, com quem compartilha (ex.: WhatsApp/Meta, provedor de e-mail, ferramenta de formulário), por quanto tempo guarda, e como a pessoa pede acesso, correção ou exclusão (contato do encarregado/canal de privacidade).
4. **Marketing é opcional e separado**: caixa de "quero receber novidades" **desmarcada** por padrão, separada do envio do pedido.
5. **Dado sensível** (saúde, religião, orientação sexual, biometria…): não peça em formulário de contato. Em clínica, não pergunte diagnóstico nem queixa detalhada no site; deixe para o atendimento.
6. **Segurança**: HTTPS; não grave dados pessoais em `localStorage` além do necessário (sacola e favoritos sem nome/telefone); não envie formulário para serviço desconhecido.
7. **Cookies e analytics**: se houver rastreamento (pixel, analytics com cookies), informe e, quando exigido, peça consentimento antes de carregar.

## Formulário que vira WhatsApp

Muitos sites montam a mensagem e abrem o WhatsApp. Avise que a conversa continua no WhatsApp (serviço de terceiro) e não inclua na mensagem dados que a pessoa não digitou.

## Trecho pronto (HTML)

```html
<form id="contato" action="..." method="post">
  <label for="f-nome">Nome</label>
  <input id="f-nome" name="nome" autocomplete="name" required>
  <label for="f-tel">WhatsApp</label>
  <input id="f-tel" name="telefone" type="tel" autocomplete="tel" inputmode="tel" required>
  <label class="opcional">
    <input type="checkbox" name="novidades"> Quero receber novidades (opcional)
  </label>
  <button type="submit">Enviar pedido</button>
  <p class="aviso-dados">
    Usamos seu nome e telefone só para responder a este pedido.
    <a href="#privacidade">Política de privacidade</a>.
  </p>
</form>
```

## Checagem

`scripts/checar_conformidade.py` aponta formulários sem menção a privacidade/dados, caixas de consentimento pré-marcadas e campos com cara de dado sensível ou desnecessário (CPF, RG, diagnóstico, religião…).
