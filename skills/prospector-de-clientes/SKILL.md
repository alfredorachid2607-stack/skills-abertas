---
name: prospector-de-clientes
description: Prospecção B2B um a um que só rascunha — acha empresas em fontes públicas (Google Maps/Perfil da Empresa, site próprio, Instagram comercial, consulta pública do CRECI), qualifica cada uma com fatos conferidos, escreve primeira mensagem (WhatsApp, e-mail, DM) e follow-up, propõe horário de reunião com rascunho .ics e entrega um pipeline em CSV/Markdown; quem envia é sempre a pessoa. Use quando o usuário quiser conseguir clientes, prospectar, montar lista de leads, "agente prospector", SDR, outbound, "escrever mensagem para imobiliárias/clínicas/lojas", follow-up de vendas, marcar reunião com potencial cliente ou vender site/serviço para empresas locais, mesmo que não fale em prospecção.
---

# prospector-de-clientes

Transforma "quero vender sites para imobiliárias em Campinas" numa fila curta de empresas que
realmente precisam, cada uma com um fato observado, mensagens prontas para copiar e um caminho até
uma conversa de 15 minutos. O Claude pesquisa, pontua e escreve. A pessoa revisa e envia.

## Regras que não mudam

1. **Só rascunha.** Nunca envie mensagem, e-mail, DM, convite ou formulário. Nunca clique em
   "Enviar" num navegador, nunca use API de envio, nunca agende sozinho. Se pedirem "manda você",
   explique que esta skill só rascunha e entregue o texto pronto para copiar.
2. **Nada inventado.** Todo gancho é um fato que você viu, com fonte e data. O que não conferiu fica
   `null` e entra em `nao_verificado`. Sem números sem fonte, sem depoimento, sem "atendemos dezenas
   de imobiliárias", sem urgência falsa ("só hoje", "últimas vagas"), sem promessa de 1º lugar no
   Google. Faltou prova real do dono: escreva `[NEED: ...]`.
3. **LGPD.** Só dados públicos que a empresa publicou para contato comercial, usados para um contato
   comercial pertinente (legítimo interesse). Mínimo necessário. Linha de saída fácil em TODA
   mensagem. Quem pedir para sair: apague e não escreva de novo. Não compre lista, não use base
   vazada, não colete CPF, nome de sócio, e-mail ou celular pessoal (inclusive de corretor autônomo
   na consulta do CRECI). Prospect que não virou conversa é apagado no prazo (`apagar_ate`, 90 dias).
4. **Termos das plataformas.** Sem raspagem com login, sem robô de Instagram, sem disparo em massa,
   sem bot ou API não oficial em WhatsApp pessoal, sem lista de transmissão para quem não pediu.
   WhatsApp automatizado só pela API oficial, com opt-in, se o dono configurar: aí use a skill
   `whatsapp-cloud-atendente`.

| Se você pensar... | A realidade |
|---|---|
| "O usuário mandou enviar, então posso" | A skill só rascunha. Entregue pronto para copiar. |
| "O número está público, então posso mandar WhatsApp frio em lote" | Público não é opt-in. Um por vez, à mão, e só onde a empresa divulga o WhatsApp como atendimento. |
| "Um número deixa a mensagem mais forte" | Número sem fonte é invenção. Use o fato que você viu. |
| "Não deu para abrir o Instagram, mas deve estar parado" | Deixe `null` e marque não verificado. |
| "É só um follow-up, não precisa da linha de saída" | Toda mensagem tem saída. |

## Fluxo

1. **Oferta e alvo.** Leia o que já houver no projeto (proposta, portfólio, CLAUDE.md) e pergunte só
   o que faltar: o que vende, cidade/região, cliente ideal (tipo, porte, sinais), prova real (links
   de trabalhos de verdade), link de agenda ou 2 horários, assinatura. Gere o arquivo:
   `python3 scripts/prospector.py modelo --saida prospects.json`.
2. **Achar.** Fontes e limites em [referencias/qualificacao.md](referencias/qualificacao.md). Para
   Google Maps, use a skill `clientes-no-google` e importe:
   `python3 scripts/prospector.py importar --csv clientes.csv --cidade "Campinas, SP"`.
   Comece com 10 a 20 empresas, não com 200.
3. **Qualificar.** Para cada uma: site, celular (print), PageSpeed celular, último post, nota e
   avaliações, CRECI jurídico quando for imobiliária. Preencha `sinais`, `gancho` e `evidencia`.
   Ranking: `python3 scripts/prospector.py pontuar --entrada prospects.json`. Escreva mensagens só
   para a faixa A e B.
4. **Escrever.** Anatomia, tamanhos e canais em [referencias/mensagens.md](referencias/mensagens.md):
   variante de e-mail, DM e WhatsApp, mais 3 follow-ups. Escolha o `canal` pelo que a empresa
   divulga. Escreva cada mensagem a partir do gancho daquela empresa; se trocar o nome e servir para
   outra, reescreva.
5. **Conferir.** `python3 scripts/prospector.py conferir --entrada prospects.json` acusa falta de
   linha de saída, urgência falsa, promessa, prova sem fonte, CPF, e-mail pessoal e WhatsApp sem
   canal publicado. Corrija até dar 0 erros e leia os avisos.
6. **Pipeline.** `python3 scripts/prospector.py pipeline --entrada prospects.json` gera
   `pipeline.csv` (abre no Excel/Planilhas, cola em CRM) e `pipeline.md` (leitura rápida, mensagens
   completas). Colunas: prospect, fonte, pontuação, faixa, gancho, evidência, não verificado, canal,
   mensagens, follow-ups, status, próxima ação, data de coleta, apagar até.
7. **Respostas e reunião.** O dono cola cada resposta; classifique e rascunhe a próxima mensagem
   (tabela em `referencias/mensagens.md`). Horário aceito: `python3 scripts/prospector.py ics --com
   "Empresa" --inicio 2026-12-22T10:00 --link <link>` gera um rascunho de 15 min, sem convidados,
   para o dono importar na agenda dele.

Status: `novo` → `rascunho` → `enviado_pelo_dono` → `respondeu` → `reuniao_marcada`, ou
`sem_interesse` / `descadastrado`. Só o dono muda para `enviado_pelo_dono`.

## Erros comuns

- Lista grande e mensagem genérica. Melhor 15 empresas com fato real do que 300 com "vi seu site".
- Gancho que humilha ("seu site é horrível"). Descreva o que acontece, não julgue.
- Oferecer o que o dono não entrega ("diagnóstico completo grátis"). A oferta pequena tem que existir.
- Copiar telefone do CSV do Google para mandar WhatsApp. Use o canal que a empresa divulga.
- Esquecer de apagar. O CSV é lista de trabalho, não banco de dados para guardar ou revender.

## Conferir na documentação

- Política de Mensagens do WhatsApp Business (opt-in e contato iniciado por empresa).
- Guia da ANPD sobre legítimo interesse e os direitos do titular (art. 18 da LGPD).
- Cota da PageSpeed Insights API sem chave e regras de uso da Instagram Graph API (Business Discovery).
- Endereço da consulta pública de inscritos do CRECI do estado.

Exemplo offline em `exemplos/` (dados fictícios): `prospects_exemplo.json`, o `pipeline_exemplo.csv`
e o `pipeline_exemplo.md` gerados por `pipeline`, e `reuniao_exemplo.ics` gerado por `ics`.
