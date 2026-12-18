# Calendário comercial e janelas sugeridas (Brasil)

| Campanha | Data | Como calcular | Janela sugerida (antes / depois) | Bom para |
|---|---|---|---|---|
| Volta às aulas | fim de jan. a fev. | intervalo fixo (ex.: 15/01 a 15/02) | — | papelaria, uniformes, ótica |
| Carnaval | terça = Páscoa − 47 dias | `somaDias(pascoa(a), -47)` | 14 / 1 | bares, fantasias, viagens |
| Dia do Consumidor | 15/03 | fixa | 7 / 0 | varejo em geral |
| Páscoa | domingo variável | Meeus (`pascoa(a)`) | 21 / 0 | chocolate, padaria, confeitaria |
| Dia das Mães | 2º domingo de maio | `nEsimoDiaSemana(a, 5, 0, 2)` | 18 / 0 | quase todos os varejos, salão, flores |
| Dia dos Namorados | 12/06 | fixa | 14 / 0 | restaurante, presentes, perfumaria |
| Festa junina | junho | intervalo fixo (01/06 a 30/06) | — | padaria, buffet |
| Dia dos Pais | 2º domingo de agosto | `nEsimoDiaSemana(a, 8, 0, 2)` | 18 / 0 | barbearia, presentes, churrasco |
| Dia das Crianças | 12/10 | fixa | 14 / 0 | brinquedos, roupas, pet |
| Black Friday | dia após a 4ª quinta de nov. | `somaDias(nEsimoDiaSemana(a, 11, 4, 4), 1)` | 7 / 3 (até a Cyber Monday) | e-commerce, varejo |
| Natal | 25/12 | fixa | 40 / 12 (15/11 a 06/01) | quase todos |
| Ano Novo | 31/12 | fixa | 10 / 1 | restaurantes, festas |

Datas regionais (aniversário da cidade, festas locais) entram como campanhas fixas do próprio cliente.

## Textos por tom

**Festivo (varejo, comida, beleza):**
- Natal: "Encomendas de Natal" · "Ceia, presentes e cestas com entrega até o dia 24." · CTA "Quero encomendar para o Natal".
- Dia das Mães: "Presente pronto para o Dia das Mães" · "Embalagem e cartão inclusos." · CTA "Quero um presente para o Dia das Mães".
- Black Friday: "Black Friday de verdade" · "Descontos sobre o preço praticado no mês anterior." · CTA "Quero ver as ofertas".

**Sóbrio (saúde, psicologia, advocacia, contabilidade):**
- Natal: "Atendimento de fim de ano" · "Confira os horários especiais e agende com antecedência." · CTA "Ver horários de fim de ano".
- Outras datas: geralmente não usar; se usar, só informação de agenda.
- Sem oferta, sem desconto, sem promessa, sem enfeite.

## Horários especiais

Um bloco pequeno dentro da seção resolve uma dúvida que gera muitas mensagens:

```js
horarios: [
  { data: [2026, 12, 24], texto: "24/12: aberto até 14h" },
  { data: [2026, 12, 25], texto: "25/12: fechado" },
  { data: [2026, 12, 31], texto: "31/12: aberto até 14h" },
  { data: [2027, 1, 1],   texto: "01/01: fechado" }
]
```

Mostre só os que ainda não passaram (`diasEntre(hoje, data) >= 0`).

## Armadilhas

- `new Date("2026-12-25")` é meia-noite UTC (21h do dia 24 em SP).
- `toLocaleDateString()` sem `timeZone` usa o fuso do aparelho.
- `Math.round` em diferença de milissegundos dá "0 dia" à tarde da véspera.
- Contagem que "pisca" a cada segundo distrai e incomoda leitor de tela; minuto basta.
- Seção escondida com `display:none` mas com `<img src>` baixa a imagem do mesmo jeito.
