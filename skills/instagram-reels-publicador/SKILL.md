---
name: instagram-reels-publicador
description: Publica Reels, foto e carrossel no Instagram pela Instagram Graph API oficial (content publishing — container, status, media_publish), confere legenda, hashtags e a cota de publicação (content_publishing_limit). Use sempre que o usuário quiser postar, subir ou agendar Reels, vídeo, foto ou carrossel no Instagram, automatizar posts de uma conta profissional/business/creator, ou ver se um post do Instagram foi publicado, mesmo que não fale em "API".
---

# instagram-reels-publicador

Publica no Instagram pelo caminho oficial da Meta, com prévia e confirmação antes de qualquer post.

## Regras

- **Confirme antes de publicar.** Mostre mídia, legenda, capa e se vai para o feed; publique só depois
  de um "sim" explícito. O script não publica sem `--confirmar`.
- **Token só em variável de ambiente** (`IG_ACCESS_TOKEN`, `IG_USER_ID`), configurada pelo usuário nas
  configurações do ambiente. Nunca peça para colar no chat; se colarem, recomende gerar outro.
- **Respeite a cota.** Rode `limite` antes de uma série de posts e não tente contornar bloqueios.

## Requisitos

- Conta do Instagram **profissional** (Empresa ou Criador de conteúdo).
- Um app na Meta for Developers com um destes caminhos:
  - **Instagram API com login do Facebook**: conta ligada a uma Página; permissões
    `instagram_basic`, `instagram_content_publish`, `pages_read_engagement`.
    Host `graph.facebook.com` (padrão).
  - **Instagram API com login do Instagram**: permissões `instagram_business_basic` e
    `instagram_business_content_publish`. Defina `IG_GRAPH_HOST=graph.instagram.com`.
  (Conferir na documentação os nomes atuais das permissões e se o app precisa de revisão da Meta.)
- A mídia precisa estar numa **URL pública https**: o servidor da Meta baixa o arquivo de lá. Se o
  usuário só tem o arquivo local, ele precisa hospedar antes (bucket, CDN, o próprio site).
- `IG_GRAPH_VERSION` com a versão atual da Graph API (o script usa `v23.0` como padrão; conferir).

## Fluxo

1. Conferir conta e cota:
   ```bash
   python3 scripts/instagram_api.py conta
   python3 scripts/instagram_api.py limite
   ```
2. Conferir a legenda (até 2.200 caracteres, 30 hashtags, 20 menções):
   ```bash
   python3 scripts/instagram_api.py legenda --texto "Antes e depois da reforma ✨ #reforma #cozinha"
   ```
3. Prévia (nada é enviado):
   ```bash
   python3 scripts/instagram_api.py reels --video-url https://cdn.exemplo.com/reels.mp4 \
     --legenda "Antes e depois da reforma ✨ #reforma #cozinha" --capa-ms 1500
   ```
4. Depois do "pode publicar", o mesmo comando com `--confirmar`. O script cria o container, consulta
   `status_code` até `FINISHED` (ou para em `ERROR`/`EXPIRED`) e chama `media_publish`.
5. Mostre o link: `python3 scripts/instagram_api.py midia --id <media_id>` (campo `permalink`).

Carrossel (2 a 10 itens, imagens e vídeos misturados):
```bash
python3 scripts/instagram_api.py carrossel --imagem https://cdn.exemplo.com/1.jpg \
  --imagem https://cdn.exemplo.com/2.jpg --video https://cdn.exemplo.com/3.mp4 --legenda "..." 
```
Cada item vira um container filho (`is_carousel_item=true`); depois o container `CAROUSEL` junta os
filhos e é publicado. Um carrossel conta como um post na cota.

Se o processamento demorar, o script para com uma mensagem; consulte depois com `status --id` e
publique com `publicar --creation-id <id> --confirmar`. Containers não publicados expiram (cerca de
24 h; conferir).

## Boas práticas de Reels

- Vídeo vertical 9:16, MP4 (H.264 + AAC), gancho nos primeiros 3 segundos, legenda com a ideia
  principal na primeira linha (é o que aparece antes do "mais").
- 3 a 8 hashtags relevantes funcionam melhor do que 30 genéricas.
- Música licenciada do próprio Instagram não é aplicada pela API: o áudio precisa vir no arquivo e o
  usuário precisa ter direito de uso dele.

## Erros comuns

- `Media download has failed` / `The media could not be fetched` → URL não pública, redireciona,
  ou formato não suportado.
- `Application request limit reached` / cota → pare; rode `limite` e espere.
- `(#10) ... permission` → falta permissão no token ou a conta não é profissional.
- Imagem rejeitada → a API aceita JPEG; converta PNG/WebP antes.

## Conferir na documentação

- Versão atual da Graph API e diferenças entre login do Facebook e login do Instagram.
- Cota de publicação por 24 h (hoje divulgada como 100 posts via API; conferir) e o número máximo
  de itens no carrossel pela API.
- Especificações de vídeo de Reels (duração, tamanho, proporção, bitrate) e de imagem.
- Upload retomável (resumable upload) para enviar arquivo local sem URL pública.
- Prazo de expiração de containers não publicados.

Exemplo de conversa em `exemplos/`.
