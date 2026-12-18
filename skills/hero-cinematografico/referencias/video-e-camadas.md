# Vídeo, camadas e fontes para o hero

## Vídeo no hero

```html
<video class="hero__video" muted playsinline loop preload="metadata" poster="hero-poster.webp" aria-hidden="true">
  <source src="hero.webm" type="video/webm">
  <source src="hero.mp4" type="video/mp4">
</video>
```

```js
const v = document.querySelector(".hero__video");
const calmo = matchMedia("(prefers-reduced-motion: reduce)").matches;
if (!calmo) new IntersectionObserver(([e]) => e.isIntersecting ? v.play().catch(() => {}) : v.pause(), { threshold: .25 }).observe(v);
```

Codificação (720p, ~2 MB para 8 s):

```bash
ffmpeg -i bruto.mov -t 8 -vf "scale=-2:720,fps=24" -an -c:v libx264 -crf 26 -preset slow -pix_fmt yuv420p -movflags +faststart hero.mp4
ffmpeg -i bruto.mov -t 8 -vf "scale=-2:720,fps=24" -an -c:v libvpx-vp9 -crf 36 -b:v 0 hero.webm
ffmpeg -i hero.mp4 -frames:v 1 -q:v 80 hero-poster.webp
```

- Laço sem corte: faça o fim cruzar com o começo (`xfade` de 0,5 s) ou escolha um trecho que volta ao mesmo quadro.
- No celular, considere só o pôster (`media="(max-width:700px)"` não vale para `<video>`; troque o `src` por JS se a tela for pequena e a conexão for `saveData`).
- Sem embed de plataforma de vídeo no hero (pesa, rastreia e mostra a interface do player).

## Recortar o primeiro plano

1. Abra a foto do hero no editor (GIMP, Krita, Photopea).
2. Selecione o objeto que deve ficar na frente da palavra (casa, pessoa, produto, vegetação próxima).
3. Copie para uma nova camada, apague o resto, exporte **no mesmo tamanho da foto** com fundo transparente (WebP com alfa).
4. Empilhe: foto → palavra → recorte. Se a borda do recorte aparecer, contraia a seleção 1 px e suavize 1 px.

Com mapa de profundidade (skill `camera-na-foto-webgl`), dá para gerar o recorte automaticamente: tudo que for mais claro que um limiar vira a frente.

## Reflexo da palavra na água

```css
.reflexo { position: absolute; inset: 0; z-index: 1; scale: 1 -1; opacity: .25; filter: blur(1px);
  mask-image: url(agua-mascara.svg); mask-size: cover; }   /* a máscara tem a forma da água */
```

## Pares de fontes por nicho (todas livres)

| Tom | Sans fina (H1) | Serifa (H2) | Cursiva (1 palavra) |
|---|---|---|---|
| Luxo, beleza, hotelaria | Jost 200 | Cormorant Garamond | Pinyon Script |
| Barbearia, bar | Jost 200 | Playfair Display | Yellowtail |
| Comida italiana, café | Jost 200 | DM Serif Display | Satisfy |
| Hamburgueria, chapa | Outfit 300 | Fraunces 600 | Caveat Brush |
| Saúde, fisioterapia | Jost 200 | Newsreader | Caveat |
| Advocacia, contabilidade | Jost 200 | Libre Caslon Text | (sem cursiva: itálico da serifa) |
| Academia | Jost 200 | Oswald 500 | Permanent Marker |
| Pet shop, infantil | Fredoka 300 | Fredoka 600 | Gochi Hand |
| Imóveis | Jost 200 | Cormorant Garamond | (itálico da serifa, na cor do metal) |

Em nichos sóbrios, troque a cursiva pelo itálico da serifa: o sotaque continua, sem informalidade.
