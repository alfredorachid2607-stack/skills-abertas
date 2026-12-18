# Formato da mensagem de pedido

## Delivery / encomenda

```
Olá, {negócio}! Quero fazer um pedido:

2x Pão de fermentação natural — R$ 36,00
1x Bolo de cenoura — R$ 42,00

Subtotal: R$ 78,00
Entrega: R$ 6,00
*Total: R$ 84,00*

Entregar em: Rua Exemplo, 10, Bairro Exemplo
Pagamento: Dinheiro (troco para R$ 100)
Obs.: tocar o interfone 12
(pedido feito pelo site)
```

- Linha em branco separa itens, totais e logística: o atendente lê em 3 blocos.
- Retirada: troca "Entrega" e "Entregar em" por "Vou retirar na loja." (e, se houver, "Horário de retirada: {hora}").
- Sem endereço preenchido na mensagem (caso o site permita): "(vou mandar o endereço)", nunca linha vazia.
- Variações de item (tamanho, sabor, ponto): `1x Pizza grande (metade calabresa, metade marguerita) — R$ 62,00`.
- Vale-refeição/alimentação: só ofereça se o cliente aceitar; escreva a bandeira ("VR na entrega").

## Pacote de serviços

```
Olá, {negócio}! Montei este pacote:
• Troca de óleo
• Alinhamento e balanceamento
Total a partir de *R$ 380,00*. Pode confirmar o valor e um horário?
(vim pelo site)
```

## Lista de visitas (imóveis)

```
Olá, {imobiliária}! Separei estes imóveis:
• EX-102 · apartamento, 2 quartos, Bairro A, R$ 420.000
• EX-215 · casa, 3 quartos, Bairro B, R$ 610.000
Dá para visitar os dois no mesmo dia? Prefiro sábado de manhã.
(vim pelo site)
```

## Estrutura de dados sugerida

```js
const DADOS = {
  negocio: "Nome",
  whatsapp: "+55 (00) 00000-0000",            // exemplo fictício: trocar
  entrega: { taxaCentavos: 600, tempo: "30–45 min", minimoCentavos: 0 },
  chaveSacola: "sacola:nome:v1",
  validadeHoras: 24,
  produtos: [{ id: "p1", cat: "Pães", nome: "…", desc: "…", centavos: 1800 }],
  kit: { limite: 3, opcoes: [{ id: "k1", nome: "…", centavos: 3500 }] }
};
```

Pedido mínimo: se `minimoCentavos > 0`, mostre "Faltam R$ X para o pedido mínimo" no lugar do botão de enviar, em vez de bloquear sem explicar.

Taxa por bairro: troque `taxaCentavos` por uma lista `{bairro, centavos}` e um `<select>`; bairro fora da lista manda "Meu bairro é {x}: vocês entregam?" na mensagem, em vez de impedir o pedido.
