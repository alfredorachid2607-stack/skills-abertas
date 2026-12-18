---
name: camera-na-foto-webgl
description: Faz a câmera "andar" dentro de uma foto comum usando um mapa de profundidade (claro = perto) e um shader WebGL de paralaxe - o que está perto cresce e se desloca mais que o fundo, como um passeio filmado. Inclui reserva em canvas 2D, versão parada para prefers-reduced-motion, cena presa com rolagem e como gerar o mapa de profundidade de graça (Depth Anything V2 Small rodando localmente, MiDaS ou pintado à mão). Use sempre que quiser dar profundidade 3D a fotos de imóvel, ambiente, paisagem, restaurante ou produto sem modelar em 3D, ou quando pedirem "efeito 3D na foto", "parallax de foto", "passeio pelos cômodos" ou "foto que se mexe".
license: MIT
---

# camera-na-foto-webgl

Uma foto + um mapa de profundidade do mesmo tamanho = uma cena que a câmera atravessa. Não há modelo 3D: o shader, para cada pixel da tela, procura qual ponto da foto cairia ali se a câmera tivesse avançado. É leve (2 texturas e um retângulo) e funciona com qualquer foto.

Exemplo funcional: `exemplo/index.html` (WebGL puro, sem CDN; foto e mapa desenhados por código). Abra com `?2d` para ver a reserva e com `?parado` para a versão parada.

## Relação com outras skills

- **`threejs-animation`** e as outras `threejs-*`: cenas com geometria 3D de verdade. Aqui não há geometria; se o projeto já usa Three.js, o mesmo shader entra num `ShaderMaterial` (veja `referencias/profundidade.md`).
- **`motor-rolagem-vars`**: de onde vem o progresso `p` da cena presa.
- **`maquete-para-foto`**: transição maquete → foto no mesmo enquadramento. Combina: primeiro a câmera anda na maquete, depois a foto aparece.
- **`hero-cinematografico`**: o mapa também serve para recortar automaticamente o primeiro plano do hero.

## 1. Os arquivos

- `sala.webp` (foto) e `sala-p.webp` (mapa): **mesmo tamanho, mesmo enquadramento**. Convenção do sufixo `-p` (profundidade). Não confunda com miniatura.
- Mapa em cinza: **preto = longe, branco = perto**. Desfocado de leve (3–6 px): borda dura no mapa vira rasgo na tela.
- Foto 1600–2000 px de largura para o computador; 960 px para o celular (troque pela largura da tela). Mapa pode ter metade da resolução da foto.

## 2. Gerar o mapa de profundidade (sem serviço pago)

**a) Modelo rodando no seu computador (recomendado).** `scripts/gerar_profundidade.py` usa o **Depth Anything V2 Small** (Apache-2.0) pela biblioteca `transformers`, em CPU:

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu && pip install transformers pillow numpy
python3 scripts/gerar_profundidade.py fotos/*.webp --desfoque 4
# sala.webp → sala-p.webp (1600×1000)
```

- Licença: use a versão **Small**. As versões Base e Large do Depth Anything V2 são **não comerciais** (CC-BY-NC-4.0). Alternativa MIT: `--modelo Intel/dpt-hybrid-midas` (MiDaS).
- O modelo devolve profundidade relativa (claro = perto); o script estica o contraste entre os percentis 2 e 98. Se o resultado sair invertido, use `--inverter`.
- Sem Python: o mesmo modelo roda no navegador com transformers.js (`onnx-community/depth-anything-v2-small`), localmente, numa página de ferramenta sua (veja `referencias/profundidade.md`).

**b) À mão** (fotos simples ou para corrigir o modelo), num editor com camadas (GIMP, Krita, Photopea):

1. Camada preta sobre a foto (céu e fundo = 0).
2. Selecione cada plano e pinte em cinza: montanha 15–25%, parede do fundo 30%, móveis do meio 50–60%, objeto da frente 85–100%.
3. Chão e teto: gradiente linear (longe escuro → perto claro), porque eles atravessam a profundidade.
4. Desfoque gaussiano de 4–8 px no fim. Exporte em cinza, mesmo tamanho.

**Revise sempre:** cantos de parede, vidros e reflexos (o modelo erra espelho e água), cabelo e plantas. Pinte por cima o que estiver errado.

## 3. O shader

```glsl
vec2 p = uO + v * uC, u = p;                 // uO/uC: recorte "cover" da foto na tela
for (int i = 0; i < 10; i++) {               // 10 iterações de ponto fixo
  float d = texture2D(uD, u).r;              // profundidade no ponto que estamos testando
  u = uF + (p - uF - uP * d) / (1. + uZ * d);// perto (d=1) cresce mais e anda mais
  u = clamp(u, vec2(.001), vec2(.999));
}
vec3 c = texture2D(uI, u).rgb;
```

| Uniform | O que faz | Faixa boa |
|---|---|---|
| `uZ` | quanto a câmera avançou (zoom dependente da profundidade) | 0,05 → 0,45 |
| `uF` | ponto de fuga, para onde a câmera vai (em coordenadas da foto) | o assunto principal |
| `uP` | deslocamento lateral (paralaxe) | ±0,03 |
| `uN` | dia → noite: tudo azula, luzes quentes continuam acesas | 0 → 0,85 |

Mais que `uZ ≈ .5` ou `uP ≈ .05` começa a esticar a borda dos objetos da frente: é o limite da técnica (não há informação atrás deles).

## 4. A cena

- Cena presa de 300–350vh por foto. **70% do trecho a câmera anda, 30% para** com o nome do lugar (rótulo que entra com `--t`).
- Várias fotos: uma por trecho, com corte por `opacity` ou entrando "pela porta" (aumente `uZ` até ~0,6 e troque).
- Ponteiro fino: pequena paralaxe com o mouse (`uP += mouse * .02`), com perseguição suave.
- Arrastar para girar (opcional): troque o mouse por `pointerdown/move` com `setPointerCapture`; no toque, use `touch-action: pan-y` para não travar a rolagem.
- Carregamento: a primeira foto primeiro; as outras em lotes de 3 quando a seção estiver perto; aviso "Carregando o passeio · N%" amarrado à carga real.
- Marque "Imagem ilustrativa" se a foto não for do lugar real.

## 5. Movimento reduzido (`prefers-reduced-motion`)

- Não crie o contexto WebGL: desenhe a foto uma vez num canvas 2D (ou use um `<img>`).
- A seção perde a altura extra (sem cena presa) e o rótulo aparece fixo.
- Ofereça também `?parado` (ou um botão) para revisar a versão parada.

## 6. Desempenho no celular

- `devicePixelRatio` limitado a **1,75**; `antialias: false`.
- Desenhe **só quando algo muda** (rolagem, ponteiro, redimensionar). Nada de laço contínuo.
- Pare quando a seção sai da tela (`IntersectionObserver`).
- Texturas: 960–1280 px de largura no celular; mapa com metade da resolução. Cada foto 1600×1000 em RGB ocupa ~5 MB de memória de GPU: descarregue (`gl.deleteTexture`) as que já passaram.
- `webglcontextlost`: chame `preventDefault()` e caia para a reserva 2D, sem quebrar a página.
- Reserva 2D: zoom simples em direção ao ponto de fuga (`drawImage` com recorte). Se nem canvas houver, a `<img>` com `alt` descritivo continua lá.
- Nomeie o canvas: `role="img"` + `aria-label` descrevendo a foto.

## Erros comuns

- Mapa invertido (o fundo vem na sua direção).
- Mapa sem desfoque: objetos "rasgam" nas bordas.
- Foto e mapa com recortes diferentes (um 16:9 e outro 3:2).
- `uZ` alto demais: a frente estica e parece borracha.
- Laço `requestAnimationFrame` rodando o tempo todo (bateria do celular).

## Arquivos

- `exemplo/index.html`: WebGL puro, reserva 2D, cena presa, noite no fim, versão parada.
- `scripts/gerar_profundidade.py`: mapa de profundidade local (Depth Anything V2 Small ou MiDaS).
- `referencias/profundidade.md`: transformers.js no navegador, versão Three.js do shader, vários cômodos e checklist.
