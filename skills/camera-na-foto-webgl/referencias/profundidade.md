# Profundidade: ferramentas, Three.js e vários cômodos

## Modelos livres para gerar o mapa

| Modelo | Licença | Observação |
|---|---|---|
| Depth Anything V2 **Small** (`depth-anything/Depth-Anything-V2-Small-hf`) | Apache-2.0 | o melhor custo/benefício; roda em CPU em poucos segundos por foto |
| Depth Anything V2 Base / Large | CC-BY-NC-4.0 | **não comercial**: não use em site de cliente |
| MiDaS / DPT (`Intel/dpt-hybrid-midas`, `Intel/dpt-large`) | MIT | mais antigo, bordas mais moles |

Confira a licença na página do modelo antes de usar; ela pode mudar.

## No navegador, localmente (transformers.js)

Uma página de ferramenta (não o site do cliente) que roda o modelo no próprio navegador e baixa o mapa:

```html
<input type="file" id="f" accept="image/*"> <a id="baixar" download="foto-p.png">baixar mapa</a>
<script type="module">
  import { pipeline } from "https://cdn.jsdelivr.net/npm/@huggingface/transformers";
  const estimar = await pipeline("depth-estimation", "onnx-community/depth-anything-v2-small");
  f.onchange = async () => {
    const url = URL.createObjectURL(f.files[0]);
    const { depth } = await estimar(url);           // RawImage em cinza, claro = perto
    const c = depth.toCanvas(); baixar.href = c.toDataURL("image/png");
  };
</script>
```

O modelo é baixado uma vez e fica no cache do navegador. Depois desfoque o mapa (4 px) e redimensione para o tamanho da foto.

## O mesmo shader em Three.js

```js
const mat = new THREE.ShaderMaterial({
  uniforms: { uI: { value: fotoTex }, uD: { value: mapaTex }, uO: { value: new THREE.Vector2() }, uC: { value: new THREE.Vector2(1, 1) },
              uF: { value: new THREE.Vector2(.5, .5) }, uP: { value: new THREE.Vector2() }, uZ: { value: 0 }, uN: { value: 0 } },
  vertexShader: `varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }`,
  fragmentShader: FS_DO_EXEMPLO_SEM_A_LINHA_PRECISION,
  depthTest: false,
});
const tela = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat);
```

Atenção: em Three.js `uv.y` cresce para cima; se a foto sair de cabeça para baixo, use `fotoTex.flipY = false` nas duas texturas ou troque `v.y` no shader. `renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75))`.

## Vários cômodos em sequência

```js
const CENAS = [
  { foto: "sala.webp",    mapa: "sala-p.webp",    nome: "Sala",    fuga: [.6, .55] },
  { foto: "cozinha.webp", mapa: "cozinha-p.webp", nome: "Cozinha", fuga: [.45, .5] },
];
// altura da seção = CENAS.length × 85vh + 140vh
// cena atual = floor(p × n); dentro dela: 70% andando (uZ .05 → .45), 30% parada com o nome
```

- Troca de cena: as duas texturas da próxima já carregadas; corte com `uZ` alto na cena que sai e `opacity` do canvas de cima, ou um "flash" de 150 ms do papel.
- Carregamento: primeira cena antes de tudo; depois de 3 em 3 quando a seção estiver a uma tela de distância.
- Dia/noite: uma barra (`input type="range"`) controlando `uN`, ou fotos `-dia`/`-noite` do mesmo enquadramento.

## Recortar o primeiro plano a partir do mapa

```python
from PIL import Image, ImageFilter
foto = Image.open("hero.webp").convert("RGBA"); mapa = Image.open("hero-p.webp").convert("L")
alfa = mapa.point(lambda v: 255 if v > 170 else 0).filter(ImageFilter.GaussianBlur(1.2))
foto.putalpha(alfa); foto.save("hero-frente.webp")
```

Ajuste o limiar (170) até o recorte pegar só o que deve ficar na frente; corrija à mão o que sobrar.

## Checklist

- [ ] Foto e mapa com o mesmo tamanho e enquadramento; mapa com claro = perto e desfocado.
- [ ] `uZ` e `uP` dentro da faixa (sem borracha na frente).
- [ ] DPR ≤ 1,75; desenha só quando algo muda; para fora da tela.
- [ ] Reserva 2D testada (`?2d`), versão parada testada (`?parado` e movimento reduzido).
- [ ] `role="img"` + `aria-label` no canvas; "Imagem ilustrativa" quando couber.
