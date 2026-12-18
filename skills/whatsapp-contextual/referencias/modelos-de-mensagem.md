# Modelos de mensagem por ponto de contato

Todos seguem a mesma forma, montada por `mensagem(corpo)`:

```
{saudação}                 ← "Olá, {negócio}!"
{pedido com os dados}      ← o que a pessoa escolheu, dados em *negrito*
{pergunta fácil}           ← termina em "?", responde-se com uma linha
{assinatura de origem}     ← "(vim pelo site)" ou "(vim pelo site · {ponto})"
```

Regras de texto: primeira pessoa, verbo no começo ("Quero", "Tenho interesse", "Gostaria"), uma pergunta só, nada de "Olá, tudo bem? Gostaria de mais informações" sem dizer sobre o quê.

## Por tipo de ponto

| Ponto | Corpo da mensagem |
|---|---|
| Hero / CTA geral | `Quero um orçamento. Pode me ajudar?` |
| Cartão de serviço | `Tenho interesse em *{serviço}* (a partir de {preço}). Como funciona e qual o próximo horário livre?` |
| Modal de serviço | `Vi *{serviço}* no site ({duração}, {preço}). Tem horário {período} esta semana?` |
| Agenda (com data) | `Quero agendar *{serviço}* para {dia da semana, dd/mm}, {período}. Tem horário?` |
| Agenda (sem data) | `Quero agendar *{serviço}* {período}, no próximo dia livre. Tem horário?` |
| Lista de itens | `Quero fazer este pedido:\n• {q} {un} {item}\n…\nConsegue confirmar disponibilidade e valor?` |
| Pacote / combo | `Montei este pacote:\n• {serviço 1}\n• {serviço 2}\nTotal a partir de *{total}*. Pode confirmar o valor e um horário?` |
| Plano | `Quero o plano *{plano}* ({preço}/mês). Como faço para começar?` |
| Quiz | `Fiz o teste do site: {resposta 1}; {resposta 2}. A sugestão foi *{resultado}*. Faz sentido para mim?` |
| Imóvel | `Quero visitar o imóvel *{código}* ({tipo}, {quartos} quartos, {bairro}, {preço}). Quais dias têm visita?` |
| Favoritos (vários imóveis) | `Separei estes imóveis:\n• {código} ({bairro}, {preço})\n…\nDá para visitar todos no mesmo dia?` |
| Simulador | `Simulei {valor} com entrada de {entrada} em {n} meses (parcela de {parcela}). Pode simular nos bancos para mim?` |
| Anunciar / avaliar imóvel | `Quero anunciar meu imóvel: {tipo} em {bairro}, {m²} m². Podem avaliar?` |
| Mapa de pontos / área | `Toquei em *{ponto}* no site. Qual serviço resolve isso?` |
| Galeria / portfólio | `Gostei do trabalho *{título}*. Fazem algo parecido para {meu caso}?` |
| Flutuante | `Vim pelo site e queria tirar uma dúvida.` (é o único genérico: a pessoa não escolheu nada) |
| Rodapé / endereço | `Quero confirmar o endereço e o horário de funcionamento de hoje.` |

## Nichos regulados

Conselhos profissionais limitam publicidade (preço, promessa de resultado, depoimento, antes/depois). A mensagem deve seguir o mesmo tom: pedir **avaliação** ou **consulta**, sem valor nem resultado prometido.

| Nicho | Corpo |
|---|---|
| Saúde (médico, dentista, fisio, nutri) | `Gostaria de agendar uma avaliação sobre *{área}*. Quais horários vocês têm?` |
| Psicologia | `Gostaria de saber como funciona o primeiro atendimento ({online/presencial}). Há horários disponíveis?` |
| Advocacia | `Preciso de orientação sobre *{área do direito}*. Como faço para agendar uma conversa?` |
| Imobiliária | Pode ter preço do imóvel; o número de registro (CRECI) aparece no site, não na mensagem. |

Confirme as regras do conselho do cliente antes de publicar: elas mudam e variam por estado.

## Assinatura de origem

`(vim pelo site)` é a forma mais simples de o dono saber de onde veio a conversa sem ferramenta nenhuma. Variações:

- `(vim pelo site · agenda)` quando o dono quer saber qual ponto converte.
- Campanha: leia `?utm_campaign=` da URL e acrescente `(vim pelo site · {campanha})`.

## Limites técnicos

- O texto vai na URL. Até ~1.500 caracteres funciona em todos os aplicativos; mensagens maiores (pedido com muitos itens) podem ser cortadas em alguns navegadores. Resuma (`+ 3 itens`) se passar disso.
- `*negrito*`, `_itálico_` e `~riscado~` funcionam no WhatsApp; `•` (U+2022) funciona como marcador.
- Quebra de linha: `\n` no JS, que `encodeURIComponent` transforma em `%0A`.
- `wa.me/{número}?text=` precisa do número só com dígitos, com DDI (55) e DDD, sem `+`, sem zero na frente.
