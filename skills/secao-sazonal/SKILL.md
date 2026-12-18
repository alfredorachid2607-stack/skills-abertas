---
name: secao-sazonal
description: 'Cria uma seção de data comemorativa (Natal, Black Friday, Dia das Mães, dos Pais, dos Namorados, das Crianças, Páscoa) que liga e desliga sozinha pela data no fuso America/Sao_Paulo, com contagem regressiva correta ("Faltam 7 dias", "Falta 1 dia: é amanhã!", "É hoje!", nunca "falta 0 dia"), singular e plural certos, datas móveis calculadas, imagens que só baixam quando a seção liga, tom sóbrio para saúde/advocacia e CTA de WhatsApp da campanha. Use sempre que um site de negócio local tiver ou precisar de seção de Natal, campanha de data, contagem regressiva, banner sazonal ou "promoção de fim de ano", ou quando uma seção sazonal estiver aparecendo fora de época ou com contagem errada.'
license: MIT
---

# Seção sazonal automática

O site é entregue uma vez e fica no ar o ano inteiro; ninguém vai lembrar de ligar o Natal em novembro nem de tirar em janeiro. A seção sazonal se resolve sozinha pelo calendário: aparece na janela certa, conta os dias até a data, muda o texto depois dela e some.

Exemplo funcionando: `exemplo/index.html` (teste com `?data=2026-12-24`, `?data=2026-11-27`, `?data=2026-07-10`, `?sazonal=natal`, `&tom=sobrio`).

## Regras, e por quê

1. **"Hoje" é o dia em São Paulo, não no aparelho.** Quem abre o site às 23h30 do dia 24 em outro fuso (ou com o relógio do celular em UTC) não pode ver "É hoje". Use `Intl.DateTimeFormat("en-CA", {timeZone:"America/Sao_Paulo", year, month, day}).formatToParts()` para obter ano, mês e dia de SP.
2. **Dias são de calendário, não de milissegundos.** `Math.ceil((alvo - agora) / 864e5)` dá "1 dia" às 23h59 e "0 dia" ao meio-dia da véspera. Converta as duas datas para número de dia (`Date.UTC(a, m-1, d) / 864e5`) e subtraia: o resultado é sempre inteiro.
3. **Frase por caso, nunca "0 dia":**
   - `dias > 1` → "Faltam N dias para o Natal" (artigo por campanha: "para a Páscoa", "para a Black Friday").
   - `dias === 1` → "Falta 1 dia: é amanhã!"
   - `dias === 0` → "É hoje!"
   - `dias < 0` (janela depois da data) → **sem contagem**; texto de "depois" (ex.: "Obrigado por este Natal").
4. **Relógio fino opcional** (dias, horas e minutos até a meia-noite de Brasília) com plural por unidade, unidades zeradas omitidas e "e" antes da última ("1 dia, 3 horas e 5 minutos"). `role="timer"` com `aria-live="off"` (não anuncia a cada minuto); atualiza a cada 30 s, não a cada segundo.
5. **Meia-noite em SP como instante:** descubra o deslocamento pelo `timeZoneName:"longOffset"` ("GMT-03:00") e corrija uma vez (se o Brasil voltar a ter horário de verão, o código continua certo).
6. **Datas móveis calculadas, não digitadas:** Dia das Mães = 2º domingo de maio; Dia dos Pais = 2º domingo de agosto; Black Friday = dia seguinte à 4ª quinta de novembro; Páscoa pelo algoritmo de Meeus. Funções no exemplo (`nEsimoDiaSemana`, `pascoa`, `somaDias`).
7. **Janela por campanha** (`antes` e `depois` em dias): Natal 40/12 (15/11 a 06/01), Black Friday 7/3. Procure o alvo no ano anterior, atual e seguinte para janelas que cruzam a virada do ano. Duas campanhas ativas ao mesmo tempo: vence a `prioridade` (Black Friday dentro do Natal), depois a mais próxima.
8. **Fora de época não pesa nada.** A seção nasce `hidden` e as imagens sem `src` (só recebem quando a campanha liga, com `loading="lazy"`). Uma árvore de 300 KB baixada em julho para ficar escondida é o defeito clássico.
9. **Desligável por cliente** (`DADOS.sazonal.ligado=false` ou a lista `campanhas`) e **tom por nicho**: `tom:"sobrio"` tira neve e enfeite e troca o texto por informação útil (horários de fim de ano, "agende com antecedência"). Saúde, psicologia e advocacia sem oferta, sem promessa e sem árvore.
10. **Prévia e teste por URL**: `?sazonal=natal` força a próxima ocorrência (para mostrar ao cliente em julho) e `?data=AAAA-MM-DD` simula o dia. Não afetam quem entra pelo endereço normal.
11. **CTA da campanha com data** no WhatsApp: "Quero encomendar para o Natal (25/12). Quais as opções e o prazo?"; depois da data, mensagem neutra.
12. **Black Friday honesta**: desconto sobre o preço praticado antes (o Código de Defesa do Consumidor pune a "metade do dobro"). Sem contagem regressiva falsa que recomeça.

Calendário de datas, janelas sugeridas e textos por nicho em `referencias/calendario.md`.

## Como aplicar

1. Copie do exemplo: `hojeSP`, `diaN`, `diasEntre`, `offsetMin`, `meiaNoiteSP`, `nEsimoDiaSemana`, `pascoa`, `somaDias`, `campanhaAtiva`, `frase`, `relogio`.
2. Defina as campanhas do cliente (só as que fazem sentido para o negócio) com textos, cores (3 tokens: `--saz-fundo`, `--saz-texto`, `--saz-acento`) e imagem.
3. A seção no HTML começa `hidden`, com a imagem sem `src`.
4. Respeite `prefers-reduced-motion` na neve ou em qualquer enfeite animado.

## Checagem antes de entregar

- Rode as datas: véspera ("Falta 1 dia"), dia ("É hoje!"), dia depois (sem contagem), primeiro e último dia da janela, um dia fora (seção escondida e nenhuma imagem baixada).
- Varra 400 dias seguidos e confirme que nenhuma frase tem "0 dia", número negativo ou "1 dias".
- Teste com o fuso do navegador diferente (`timezoneId: "Asia/Tokyo"` e `"America/Los_Angeles"` no Playwright, com relógio fixo perto da meia-noite de SP).
- 390px sem rolagem lateral; link do WhatsApp com a mensagem da campanha.
