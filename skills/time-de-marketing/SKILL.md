---
name: time-de-marketing
description: "Monta e roda um time de marketing de uma pessoa só com o Claude: 7 módulos (pesquisa e conteúdo, estúdio criativo, distribuição e comunidade, e-mail, leads e agenda, busca e site, ciclo de análise) que funcionam em ciclo semanal, com aprovação humana antes de qualquer post, e um relatório de uma página toda manhã. Use quando a pessoa pedir 'marketing no automático', 'time de marketing com IA', 'postar todo dia', 'relatório de marketing' ou /marketing-diario."
license: MIT
---
# Time de marketing de uma pessoa só

Ideia: a IA move a informação; a pessoa decide a marca e o orçamento. Funciona como **ciclo**, não funil: o que deu resultado nesta semana alimenta a pauta da próxima. **Nada vai ao ar sem aprovação.**

## Economia de crédito
Não carregue as 36 funções de uma vez. Rode um módulo por vez e carregue só a skill daquele passo (`carregar-skill`). Subagentes só quando dois módulos rodarem em paralelo (no máximo 3).

## Os 7 módulos e as 36 funções
Cada função usa uma skill da biblioteca (`python3 .claude/skills/carregar-skill/scripts/buscar.py "<função>"`). Tabela completa em `referencias/funcoes.md`.

1. **Pesquisa e conteúdo** (5): tendências, público, palavras-chave, posts, e-mails → `market-research`, `social-evidence-research`, `seo`, `content-strategy`, `copywriting`, `emails`.
2. **Estúdio criativo** (5): vídeo, arte, voz, edição, **aprovação** → `video-ia-higgsfield`, `image`, `elevenlabs`/`text-to-speech`, `fluxo-de-edicao`, e o portão de aprovação abaixo.
3. **Distribuição e comunidade** (5): agenda, vídeo curto, vídeo longo, comentários e DMs, escalar para humano → `social-publisher`, `crosspost`, `tiktok-total`, `instagram-reels-publicador`, `short-video-distribution`, `whatsapp-cloud-atendente`.
4. **E-mail e relacionamento** (5): newsletter, sequências, isca digital, segmentos, reconquista → `emails`, `lead-magnets`, `churn-prevention`.
5. **Leads e agenda** (5): captar, pontuar, marcar reunião, lembrete, link de pagamento → `prospector-de-clientes`, `clientes-no-google`, `cro`.
6. **Busca e site** (5): textos de SEO, posição no Google, atualizar páginas, reaproveitar conteúdo, formulários → `seo`, `programmatic-seo`, `content-engine`, `formulario-que-chega`.
7. **Ciclo de análise** (5): posts, ligações, receita, e-mails, alimentar a próxima semana → `analytics`, `conversion-tracking`, `kpi-dashboard-design`.

## Portão de aprovação (obrigatório)
1. Tudo que vai ao ar (post, resposta pública, e-mail em massa, anúncio) entra em `marketing/aprovar/AAAA-MM-DD.md` como rascunho, com canal, texto, mídia e horário.
2. A pessoa marca `[x] aprovado` ou escreve a correção. Só o que está aprovado é publicado, e cada correção vira regra em `marketing/voz-da-marca.md`.
3. Comentário com reclamação, pedido de reembolso, assunto jurídico ou de saúde: **escalar** para a pessoa, nunca responder sozinho.
4. Publicar exige conta conectada pela própria pessoa (conector, OAuth ou API oficial). Nunca pedir senha no chat.

## Ciclo semanal
- Segunda: módulo 7 lê a semana anterior → módulo 1 monta a pauta (o que trouxe ligação e venda ganha mais espaço).
- Terça: módulo 2 produz → portão de aprovação.
- Quarta a domingo: módulo 3 publica o aprovado e cuida dos comentários; módulos 4, 5 e 6 rodam no seu ritmo.

## Relatório da manhã (uma página)
Comando `/marketing-diario`. Formato em `referencias/relatorio-da-manha.md`: o que funcionou, o que foi marcado, o que espera aprovação e o próximo passo. Números só de fonte real (painel, planilha, CRM); sem dado, escrever "sem dado" em vez de estimar.

## Pastas
```
marketing/
  voz-da-marca.md     tom, palavras, o que nunca dizer (cresce a cada correção)
  pauta/AAAA-Sww.md   pauta da semana
  aprovar/            rascunhos esperando aprovação
  publicado/          o que foi ao ar, com link
  numeros/            exportações dos painéis (CSV)
  relatorios/         relatórios da manhã
```
