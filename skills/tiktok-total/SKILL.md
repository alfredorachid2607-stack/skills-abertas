---
name: tiktok-total
description: Opera uma conta do TikTok "como uma pessoa" pelas APIs oficiais do TikTok for Developers — publicar vídeo e carrossel de fotos com legenda e hashtags (Content Posting API, direct post ou rascunho/inbox), ver perfil e métricas dos vídeos (Display API), login OAuth 2.0 (Login Kit) — e, como alternativa, um modo navegador com Playwright no computador do usuário. Use sempre que o pedido envolver TikTok, postar/agendar vídeo curto, legenda com hashtags para TikTok, "ver como estão meus vídeos", seguidores, tendências ou hashtags do TikTok, rascunho no TikTok, ou automação de conta do TikTok, mesmo que o usuário não diga "API".
---

# tiktok-total

Faz o Claude cuidar de uma conta do TikTok como um assistente humano cuidaria: prepara o post,
mostra a prévia, espera o "pode publicar", publica pelo caminho oficial e acompanha os números.

## Antes de tudo: as regras da casa

Estas regras existem para proteger a conta e a pessoa. Explique-as ao usuário se ele pedir para pular.

1. **Confirme antes de publicar ou comentar.** Publicar é público e difícil de desfazer. Sempre mostre
   a prévia (arquivo, legenda, hashtags, privacidade) e só envie depois de um "sim" explícito do
   usuário nesta conversa. O script já ajuda: sem `--confirmar` ele só imprime a prévia.
2. **Segredos só em variáveis de ambiente.** `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET` e
   `TIKTOK_ACCESS_TOKEN` ficam nas configurações do ambiente (ou no terminal do usuário). Nunca peça
   para colar token, senha ou código no chat; se alguém colar, avise e recomende revogar/gerar outro.
3. **A skill nunca pede nem guarda senha.** No OAuth o usuário faz login no próprio site do TikTok; no
   modo navegador ele digita a senha com as próprias mãos.
4. **Ritmo humano.** Nada de rajadas: o script recusa publicar de novo antes de `--intervalo-min`
   (padrão 10 min). Não publique dezenas de vídeos por dia, não siga/curta/comente em massa.
5. **Caminho oficial primeiro.** Automação fora da API oficial (modo navegador) pode violar os Termos
   de Serviço do TikTok e levar a bloqueio. Avise isso sempre que for usar o modo navegador.

## Qual caminho usar

| Tarefa | Caminho |
|---|---|
| Publicar vídeo (direto ou rascunho) | API: `publicar-video` |
| Publicar carrossel de fotos | API: `publicar-foto` (imagens em URL de domínio verificado) |
| Ver perfil, seguidores, curtidas | API: `perfil` |
| Listar vídeos e métricas (views, curtidas, comentários) | API: `videos` |
| Acompanhar uma publicação | API: `status` |
| Montar legenda e conferir tamanho | offline: `legenda` |
| Tendências e hashtags em alta | Navegador: `tendencias` (Creative Center) ou pesquisa manual |
| Comentar, responder comentários | Não há endpoint público para isso na Display/Content Posting API: só modo navegador, com confirmação de cada comentário |
| Perfil público de outra conta | Navegador: `perfil --usuario` |

Pesquisa de vídeos por palavra-chave existe na **Research API**, que é restrita a pesquisadores
aprovados (conferir na documentação se o seu caso se qualifica). Não finja ter acesso a ela.

## Configuração (uma vez)

1. Em developers.tiktok.com, o usuário cria um app, adiciona **Login Kit** e **Content Posting API**,
   cadastra a URI de retorno (redirect URI) e pede os escopos: `user.info.basic`, `user.info.profile`,
   `user.info.stats`, `video.list`, `video.upload` (rascunho) e `video.publish` (direct post).
2. Ele guarda Client Key e Client Secret como variáveis de ambiente (`TIKTOK_CLIENT_KEY`,
   `TIKTOK_CLIENT_SECRET`) nas configurações do ambiente — não no chat.
3. Gere o link de autorização:
   ```bash
   python3 scripts/tiktok_api.py auth-url --redirect-uri https://exemplo.com/callback
   ```
   Para app desktop/mobile, use `--pkce` (conferir na documentação se o seu tipo de app exige
   `--pkce-formato hex`).
4. O usuário abre o link, autoriza, e **no terminal dele** roda:
   ```bash
   python3 scripts/tiktok_api.py trocar-codigo
   ```
   O comando pede a URL de retorno com entrada oculta, confere o `state` (proteção contra CSRF) e
   salva os tokens em `~/.config/tiktok-total/token.json` com permissão 600. Ele só imprime o token
   mascarado. O access token dura pouco (cerca de 24 h) e o refresh token bem mais — use
   `renovar` quando expirar (conferir os prazos atuais na documentação).

**App não auditado:** até o TikTok aprovar a auditoria do app, posts por direct post ficam restritos
a visibilidade privada (`SELF_ONLY`) e a poucas contas. Avise o usuário antes de ele estranhar que
"o vídeo não apareceu".

## Publicar um vídeo — passo a passo

1. Consulte o criador (obrigatório antes de direct post; mostra as opções de privacidade permitidas,
   duração máxima e se comentários/dueto/stitch estão liberados):
   ```bash
   python3 scripts/tiktok_api.py criador
   ```
2. Monte a legenda e confira o tamanho:
   ```bash
   python3 scripts/tiktok_api.py legenda --texto "3 erros ao temperar frango" --hashtags receita cozinha dicas
   ```
3. Gere a prévia (nada é enviado):
   ```bash
   python3 scripts/tiktok_api.py publicar-video --modo direto --arquivo video.mp4 \
     --legenda "3 erros ao temperar frango" --hashtags receita cozinha --privacidade PUBLIC_TO_EVERYONE
   ```
   Pergunte a privacidade ao usuário (não escolha por ele) e use só valores que `criador` listou.
4. Mostre a prévia. Depois do "pode publicar", rode o mesmo comando com `--confirmar`.
5. Acompanhe: `python3 scripts/tiktok_api.py status --publish-id <id>` até `PUBLISH_COMPLETE`
   (ou `FAILED`, com o motivo em `fail_reason`).

**Rascunho (`--modo rascunho`, padrão):** usa o endpoint de inbox (`video.upload`). O vídeo cai nas
notificações do app do TikTok e o usuário finaliza legenda e publicação no celular. É o modo mais
seguro e o melhor para começar.

**Envio do arquivo:** até 64 MB vai numa parte só; acima disso o script divide em partes (5–64 MB cada,
a última absorve o resto) e envia com `Content-Range`. Com `--url`, o TikTok baixa o vídeo, mas o
domínio precisa estar verificado no app.

**Conteúdo comercial:** se o vídeo for publicidade paga de terceiros, use `--conteudo-marca`; se
promove o próprio negócio, `--marca-propria`. Pergunte quando não estiver claro.

## Publicar fotos (carrossel)

```bash
python3 scripts/tiktok_api.py publicar-foto --modo direto --privacidade SELF_ONLY \
  --url https://midia.seudominio.com/1.jpg --url https://midia.seudominio.com/2.jpg \
  --titulo "Antes e depois" --descricao "Reforma da cozinha em 5 dias" --hashtags reforma
```
Fotos só por URL (`PULL_FROM_URL`) em domínio verificado. Mesmo fluxo: prévia → "sim" → `--confirmar`.

## Ver dados

```bash
python3 scripts/tiktok_api.py perfil
python3 scripts/tiktok_api.py videos --quantidade 20
```
Para paginar, passe `--cursor` com o valor devolvido. Ao relatar, faça contas úteis: média de views
dos últimos N vídeos, taxa de engajamento ((curtidas+comentários+compartilhamentos)/views), melhor
horário pelos `create_time`. Diga de onde veio cada número.

## Tendências e hashtags

Não há endpoint oficial de "tendências" na Display API nem na Content Posting API. Opções honestas:
- O usuário abre o **TikTok Creative Center** (página de hashtags em alta) e cola o que viu; ou
- modo navegador: `python3 scripts/navegador_tiktok.py tendencias` salva o texto visível da página
  para você resumir.
Ao sugerir hashtags, misture 1–2 amplas, 2–3 do nicho e 1 de marca; não encha a legenda.

## Modo navegador (alternativo)

Use só quando a API não cobre a tarefa (comentar, ler perfil de terceiros, tendências) ou o app ainda
não foi aprovado. Ele roda **no computador do usuário**, não no servidor:

```bash
pip install playwright && python -m playwright install chromium   # o usuário instala
python3 scripts/navegador_tiktok.py entrar          # login manual, uma vez; perfil persistente
python3 scripts/navegador_tiktok.py preparar-post --arquivo video.mp4 --legenda "..."
```
`preparar-post` anexa o vídeo, preenche a legenda e **para**: quem clica em Publicar é a pessoa.
Comentários pelo navegador: escreva o texto, mostre ao usuário, e só depois de aprovado cada um.
Seletores do site mudam sem aviso; se falhar, diga o que não achou em vez de improvisar cliques.
Sempre avise: automação fora da API oficial pode violar os Termos do TikTok.

## Erros comuns

- `access_token_invalid` → token expirou: `renovar`.
- `scope_not_authorized` → falta escopo no app ou o usuário não autorizou; gere novo `auth-url`.
- `spam_risk_too_many_posts` / `rate_limit_exceeded` / HTTP 429 → pare e espere; não tente em laço.
- `unaudited_client_can_only_post_to_private_accounts` → app não auditado; use `SELF_ONLY` ou rascunho.
- `url_ownership_unverified` → domínio da `--url` não verificado no app.

## Conferir na documentação

Itens que mudam com frequência ou que não dá para afirmar sem a documentação atual
(developers.tiktok.com/doc):
- Limites de ritmo exatos por endpoint (creator_info, init, status) e o teto diário de posts por criador.
- Codificação do `code_challenge` do PKCE para apps desktop (hex ou base64url).
- Limites atuais de partes (tamanho mínimo/máximo, número de partes) e tamanho/duração máxima de vídeo.
- Limite de caracteres da legenda de vídeo (o script usa 2200) e de título/descrição de foto.
- Nomes exatos dos campos `brand_content_toggle`/`brand_organic_toggle` e das opções de privacidade.
- Prazo de validade de access/refresh token.
- Se existe hoje algum endpoint oficial de comentários ou de tendências para o seu tipo de app.

Exemplos completos em `exemplos/`.
