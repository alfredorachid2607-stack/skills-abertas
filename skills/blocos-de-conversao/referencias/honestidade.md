# Honestidade nos blocos de prova

## Regra do exemplo

| Situação | O que fazer |
|---|---|
| Cliente ainda não mandou avaliações | Mostrar avaliações com `exemplo: true` (etiqueta visível) só na versão de apresentação; ao publicar, o bloco some. |
| Cliente mandou prints de avaliações | Pedir autorização dos autores ou usar só trechos do perfil público dele no Google, com link. |
| Número sem fonte ("+1.000 clientes") | Marcar como exemplo até o cliente confirmar de onde vem. |
| Selo "Mais pedido" | Só com confirmação (`destaqueReal: true`). |
| Foto de pessoa em depoimento | Só com autorização de uso de imagem; nunca foto de banco de imagens como se fosse cliente. |
| Vídeo de depoimento | Só do próprio cliente; nunca link para perfil ou vídeo de outro negócio. |

## Base legal e de mercado (resumo, não é parecer jurídico)

- **Código de Defesa do Consumidor, art. 37**: proíbe publicidade enganosa, inclusive por omissão. Depoimento ou número inventado entra aqui.
- **Código do CONAR**: testemunhos devem ser reais e verificáveis.
- **LGPD**: nome e foto de cliente são dados pessoais; publicar exige base legal (na prática, autorização).
- **Google**: avaliações que o negócio publica sobre si mesmo no próprio site não geram estrelas na busca; não marque `AggregateRating` com dados de exemplo.

## Nichos regulados

Confirme sempre a resolução vigente do conselho do cliente; o resumo abaixo é ponto de partida.

| Nicho | Cuidados comuns nos blocos |
|---|---|
| Medicina, odontologia | Sem antes/depois de paciente identificável, sem promessa de resultado, registro (CRM/CRO) e responsável técnico visíveis; preço com cautela conforme o conselho. |
| Psicologia | Sem depoimento de paciente, sem promessa de resultado, sem preço como chamariz; CRP visível. |
| Fisioterapia, nutrição | Sem antes/depois e sem garantia de resultado; registro visível. |
| Advocacia | Sem preço, sem depoimento de cliente, sem captação ("ganhe sua causa"); conteúdo informativo; OAB visível. |
| Imobiliária, corretor | CRECI visível; preço do imóvel pode aparecer; "imagem ilustrativa" em renders. |

Nesses nichos, troque o bloco de avaliações por "Como funciona o primeiro atendimento" e a garantia por "O que esperar".

## Checagem rápida antes de publicar

- [ ] `DADOS.publicado = true`.
- [ ] Nenhuma etiqueta "Exemplo" visível na página.
- [ ] Cada número tem fonte conhecida pelo cliente.
- [ ] Cada avaliação tem autorização ou link para o perfil público do próprio cliente.
- [ ] Nenhum registro profissional de exemplo (`00000`) visível.
- [ ] Nenhum link, vídeo ou imagem de outro negócio.
