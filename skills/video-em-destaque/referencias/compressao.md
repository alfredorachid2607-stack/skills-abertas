# Compressão do vídeo com ffmpeg

Metas para um vídeo de destaque de site de negócio local:

| Item | Meta |
|---|---|
| Duração | 6 a 20 s, em laço |
| Resolução | 720p (1280×720) no computador; 720×900 (4/5) se o vídeo for vertical para o celular |
| Peso total | até 2–3 MB somando WebM e MP4 (o navegador baixa só um) |
| Pôster | JPG/WebP do primeiro quadro, até ~60 KB |

## Comandos

```bash
# 1) Corta, reduz e tira o áudio (se não for usar som)
ffmpeg -i original.mov -ss 0 -t 12 -vf "scale=-2:720,fps=24" -an tmp.mp4

# 2) WebM (VP9). -crf maior = menor e pior; 34–40 costuma bastar para fundo
ffmpeg -i tmp.mp4 -c:v libvpx-vp9 -crf 36 -b:v 0 -row-mt 1 -deadline good -cpu-used 2 -an video.webm

# 3) MP4 (H.264) para Safari antigo; +faststart deixa começar a tocar antes de baixar tudo
ffmpeg -i tmp.mp4 -c:v libx264 -profile:v main -pix_fmt yuv420p -crf 26 -preset slow -movflags +faststart -an video.mp4

# 4) Pôster do primeiro quadro
ffmpeg -i video.webm -frames:v 1 -q:v 4 poster.jpg

# Com som: troque -an por áudio leve
#   WebM: -c:a libopus -b:a 48k      MP4: -c:a aac -b:a 64k

# Vertical para celular (4/5), recortando o centro
ffmpeg -i tmp.mp4 -vf "crop=ih*4/5:ih,scale=720:-2" -an tmp-vertical.mp4
```

Para servir versões diferentes por tela, use `media` nas fontes **e** escolha no JS (o atributo `media` em `<source>` de vídeo só voltou recentemente aos navegadores):

```js
const celular = matchMedia("(max-width: 640px)").matches;
fonte.dataset.src = celular ? "midia/video-4x5.webm" : "midia/video-16x9.webm";
```

## Legenda (.vtt)

```
WEBVTT

00:00:00.000 --> 00:00:03.000
[som ambiente] Primeira frase.

00:00:03.000 --> 00:00:06.000
Segunda frase.
```

- No máximo 2 linhas por trecho, ~40 caracteres por linha.
- Sons relevantes entre colchetes: `[música]`, `[barulho da máquina]`.
- Mesmo sem falas, descreva o que importa ou deixe a descrição no `<details>`.

## Hospedagem

- Sirva do mesmo domínio do site (ou de uma CDN do próprio cliente), com cache longo.
- Não use o link "direto" de vídeo de rede social: ele expira e pode violar os termos da plataforma.
- `Content-Type` certo (`video/webm`, `video/mp4`, `text/vtt`).
