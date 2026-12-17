# Fontes públicas e qualificação

Como achar e conferir cada prospect sem login, sem raspagem e sem inventar nada. Cada dado vai para o
`prospects.json` com a data em que foi visto; o que não deu para conferir fica `null` e entra em
`nao_verificado`.

## De onde vêm os prospects

| Fonte | Como usar | O que NÃO fazer |
|---|---|---|
| Google Maps / Perfil da Empresa | Skill `clientes-no-google` (Places API oficial). Depois `prospector.py importar --csv clientes.csv`. Sem chave: pesquisa manual no Maps e cola o link do perfil em `fonte`. | Raspar o Maps com robô ou extensão. |
| Site da própria empresa | `WebFetch` na página inicial, na busca de imóveis e numa ficha de imóvel. Lê e-mail comercial, WhatsApp de atendimento, CRECI jurídico no rodapé. | Entrar em área restrita, formulário de login ou "área do corretor". |
| Instagram (perfil comercial) | Abrir o perfil público sem login. Se a página pedir login, peça ao dono para olhar no celular dele e colar o que viu (data do último post, link da bio). Com conta profissional própria e token, a Business Discovery da Graph API lê perfis comerciais públicos (conferir na documentação; a skill `instagram-reels-publicador` já usa a Graph API). | Logar com conta, usar robô de seguidores, raspar seguidores ou comentários. |
| CRECI (consulta pública) | Só quando a oferta é para imobiliária: confirmar que a empresa tem inscrição de pessoa jurídica ativa na consulta pública do CRECI do estado (o endereço muda por região). Serve para tirar da lista quem não é imobiliária de verdade. | Copiar nomes, telefones ou e-mails de corretores pessoa física da consulta. |
| Portais (ZAP, VivaReal, OLX, Imovelweb) | Ver se a imobiliária anuncia e quantos imóveis tem, para dimensionar. | Coletar contato de anunciante pessoa física. |

Não compre lista, não use base vazada, não cruze com CPF, nome de sócio ou telefone pessoal.

## Os sinais (campos de `sinais`)

| Campo | Valores | Como conferir |
|---|---|---|
| `site` | `nenhum`, `so_rede_social`, `desatualizado`, `ok`, `bom` | `nenhum`: não há site no perfil nem na busca "nome + cidade". `so_rede_social`: o "site" é Instagram, Linktree ou wa.me. `desatualizado`: ano antigo no rodapé, imóveis vendidos ainda no ar, layout de computador no celular, sem HTTPS. `ok`: funciona, mas é genérico (site padrão do sistema imobiliário). `bom`: rápido, bonito, busca boa no celular. |
| `celular` | `ruim`, `ok`, `bom` | Abrir no celular ou emular (Playwright `devices['iPhone 13']`, ou o modo celular do navegador). `ruim`: rolagem lateral, texto minúsculo, filtro cortado, botão de WhatsApp some na ficha. Guarde o print: ele é a evidência do gancho. |
| `velocidade_mobile` | nota 0-100 | PageSpeed Insights (pagespeed.web.dev) com estratégia celular. A API v5 (`https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=<site>&strategy=mobile`) responde sem chave em volume baixo; conferir a cota atual. A nota varia entre medições: escreva a data. |
| `ultimo_post_dias` | número de dias | Data do post mais recente do perfil comercial. Fixados no topo enganam: olhe o primeiro não fixado. |
| `nota`, `avaliacoes` | número | Perfil da Empresa no Google (ou o CSV do `clientes-no-google`). |

Campo `perfil_ok`: `false` quando a empresa não bate com o cliente ideal (tamanho, tipo, região).
Ela sai da faixa A/B mesmo com pontuação alta.

## Pontuação (`prospector.py pontuar`)

Mais pontos = mais precisa do que você vende. Máximo 80 pontos, convertidos para 0-100.

| Sinal | Pontos |
|---|---|
| site `nenhum` / `so_rede_social` / `desatualizado` / `ok` | 25 / 20 / 15 / 5 |
| celular `ruim` / `ok` | 20 / 8 |
| PageSpeed celular abaixo de 50 / de 50 a 89 | 15 / 7 |
| posta nos últimos 30 dias e não tem site bom | 10 (investe em divulgação e o site não acompanha: o melhor gancho) |
| sem post há mais de 90 dias | 5 |
| nota abaixo de 4,0 | 5 |
| menos de 20 avaliações | 5 |

Faixa A: 55 ou mais. B: 30 a 54. C: abaixo de 30 (não priorizar). Pontuação é para ordenar a fila,
não para pôr na mensagem.

## O gancho

O gancho é um fato que a pessoa pode conferir em 10 segundos, visto por você, com data:

- Bom: "No celular, o filtro de bairro fica cortado e a ficha do imóvel não mostra o WhatsApp."
- Bom: "O link da bio leva só a uma lista de contatos; o apartamento do Cambuí não aparece no Google."
- Ruim: "Seu site pode estar perdendo clientes." (genérico, serve para qualquer um)
- Proibido: "Vocês perdem 70% dos leads." (número inventado)

Se não achou nenhum fato específico, o prospect fica sem mensagem e vai para o fim da fila.
