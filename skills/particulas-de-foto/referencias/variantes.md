# Variantes de partículas

## WebGL com `gl.POINTS` (50–200 mil pontos)

Cada ponto tem atributos fixos (origem, destino, cor, atraso); só o uniform `uM` muda por quadro. A GPU faz a conta.

```glsl
// vertex
attribute vec2 aOrigem, aDestino; attribute vec3 aCor; attribute float aAtraso;
uniform float uM, uT, uTam; uniform vec2 uTela; varying vec3 vCor;
void main(){
  float k = smoothstep(0., 1., clamp((uM - aAtraso) / .45, 0., 1.));
  vec2 p = mix(aOrigem, aDestino, k) + vec2(sin(uT + aAtraso * 50.), cos(uT * .8 + aAtraso * 70.)) * 6. * k;
  gl_Position = vec4(p / uTela * 2. - 1., 0., 1.); gl_Position.y *= -1.;
  gl_PointSize = uTam; vCor = aCor;
}
// fragment: ponto redondo com borda suave
precision mediump float; varying vec3 vCor;
void main(){ float d = length(gl_PointCoord - .5); if (d > .5) discard; gl_FragColor = vec4(vCor, smoothstep(.5, .3, d)); }
```

- Ative `gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE)` para brilho aditivo (bom em fundo escuro).
- Repulsão do mouse: passe `uMouse` e empurre no vertex shader.
- Em Three.js: `THREE.BufferGeometry` com os mesmos atributos + `THREE.ShaderMaterial` + `THREE.Points`.
- Reserva sem WebGL: a versão canvas 2D do exemplo com `passo` maior.

## Uma foto que vira outra

1. Amostre as duas imagens com o mesmo `passo`.
2. Iguale a quantidade: repita pontos aleatórios da lista menor até ficar do tamanho da maior.
3. Ordene as duas listas pelo mesmo critério (ex.: brilho, ou ângulo em volta do centro) para os pontos viajarem pouco.
4. Interpole posição **e** cor com `m`.

Bom para "antes → depois" (planta → foto do ambiente, esboço → produto pronto).

## Névoa por sprites

```js
const sprites = Array.from({ length: 40 }, () => ({ x: Math.random(), y: Math.random(), s: .4 + Math.random() * .8, r: Math.random() * 6.28, v: (Math.random() - .5) * .0002 }));
function quadro(t) {
  ctx.clearRect(0, 0, w, h); ctx.globalCompositeOperation = "lighter";
  for (const p of sprites) { p.r += p.v * 16; ctx.save(); ctx.translate(p.x * w, p.y * h); ctx.rotate(p.r); ctx.scale(p.s, p.s);
    ctx.globalAlpha = .35; ctx.drawImage(textura, -textura.width / 2, -textura.height / 2); ctx.restore(); }
}
```

- Textura: a foto de fumaça convertida (brilho → alfa) uma vez, num canvas fora da tela.
- Distribuição "natural" para jatos e borrifos: `gauss = (rnd() + rnd() + rnd() - 1.5) / 1.5`.
- Escala proporcional à tela (`SZ = min(W × 1.1, H) / 900`): a névoa tem o mesmo peso no celular e no computador.
- Recolorir por nicho: `canvas.style.filter = "hue-rotate(160deg)"` (barato, sem refazer a textura).

## Pontos de texto ou logotipo

Desenhe o texto num canvas fora da tela (`fillText` com a fonte já carregada: `await document.fonts.load("200 120px Jost")`), amostre e use igual a uma foto. Mantenha o texto real no HTML (`aria-label` ou texto escondido visualmente): os pontos são enfeite.
