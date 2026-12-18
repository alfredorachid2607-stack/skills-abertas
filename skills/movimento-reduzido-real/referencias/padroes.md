# Padrões de movimento reduzido completo (CSS e JS)

Exemplo funcionando, com tudo abaixo junto: `assets/exemplo-calmo.html`.

## Índice
1. Decisão única no `<head>`
2. Interruptor global de CSS
3. API de movimento no JS
4. Componente por componente
5. Botão visível
6. Como testar à mão

## 1. Decisão única no `<head>`

Rode antes do CSS pintar, senão a pessoa vê um quadro da abertura antes de ela sumir.

```html
<script>
(function () {
  var q = new URLSearchParams(location.search), salvo = null;
  try { salvo = localStorage.getItem('movimento'); } catch (e) {}
  var sistema = matchMedia('(prefers-reduced-motion: reduce)').matches;
  // ordem: URL (para testes e demonstração) > escolha salva da pessoa > sistema
  var calmo = q.has('calmo') ? true : q.has('movimento') ? false : salvo ? salvo === 'reduzido' : sistema;
  document.documentElement.classList.toggle('calmo', calmo);
})();
</script>
```

`?calmo` continua útil para mostrar ao cliente, mas **não é** o interruptor: o sistema liga sozinho. Se o dono do site tem a animação desligada no próprio computador e quer ver o movimento, ele usa `?movimento` ou o botão; não se desliga a regra para todo mundo.

## 2. Interruptor global de CSS

```css
html.calmo{ scroll-behavior:auto }
html.calmo *, html.calmo *::before, html.calmo *::after{
  animation-duration:.01ms !important;
  animation-iteration-count:1 !important;
  transition-duration:.01ms !important;
  transition-delay:0s !important;
  scroll-behavior:auto !important;
}
/* rede de segurança se o JS falhar */
@media (prefers-reduced-motion: reduce){
  html:not(.movimento-forcado) *{ animation-duration:.01ms !important; animation-iteration-count:1 !important; transition-duration:.01ms !important }
}
```

Por que `.01ms` e não `animation: none`: com `fill-mode: both`, a animação de entrada termina no estado final (visível). Com `none`, um elemento que começa em `opacity:0` pela própria animação ficaria invisível para sempre. Para animações infinitas que andam (faixa que corre, rotação), use `animation:none` no seletor específico, senão elas param num ponto qualquer.

Esse interruptor **não basta**: ele não alcança o que o JS move (rolagem, canvas, WebGL, WAAPI com `fill`), nem desmonta cena presa. Por isso existem os itens 3 e 4.

## 3. API de movimento no JS

```js
const html = document.documentElement;
const calmo = () => html.classList.contains('calmo');

function definirMovimento(reduzido, salvar) {
  html.classList.toggle('calmo', reduzido);
  html.classList.toggle('movimento-forcado', !reduzido);
  if (salvar) try { localStorage.setItem('movimento', reduzido ? 'reduzido' : 'normal'); } catch (e) {}
  dispatchEvent(new CustomEvent('movimento', { detail: { reduzido } }));
}
matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change', (e) => {
  let salvo = null; try { salvo = localStorage.getItem('movimento'); } catch (er) {}
  if (!salvo) definirMovimento(e.matches, false);   // a escolha explícita da pessoa vence o sistema
});
```

Regra de ouro: **todo efeito pergunta `calmo()` antes de começar e escuta o evento `movimento`**. O laço de rolagem não agenda quadro em modo calmo; o canvas desenha um quadro estático e cancela o `requestAnimationFrame`; a WAAPI usa `duration: calmo() ? 0 : 900`.

## 4. Componente por componente

| Componente | Em modo calmo |
|---|---|
| Abertura / intro | não aparece (nem pisca): `html.calmo .abertura{display:none}` e o JS chama o "fim da abertura" na hora. |
| Entradas no scroll (`[data-rv]`) | já visíveis: `opacity:1; transform:none; filter:none`; o JS não cria o IntersectionObserver. |
| Títulos letra a letra | texto inteiro parado (as letras ficam, sem atraso). |
| Cena presa (sticky de 300vh) | vira bloco normal: `height:auto`, palco `position:static` ou escondido, e uma **lista** ou coluna com o mesmo conteúdo (etapas em texto, peças já montadas, `--p:1`). |
| Objeto que se monta | aparece montado (estado final). |
| Galeria horizontal presa | grade normal ou rolagem lateral nativa com `scroll-snap`, sem amarrar à rolagem vertical. |
| Conversa que se escreve | todas as mensagens visíveis, sem "digitando…". |
| Contadores | já no valor final. |
| Partículas, poeira, névoa (canvas) | um quadro estático ou nada; nenhum `requestAnimationFrame` contínuo. |
| WebGL / câmera na foto | um quadro renderizado; sem passeio automático; ou a foto simples. |
| Vídeo de fundo | sem `autoplay`: mostra o pôster e um botão de tocar. |
| Faixa que corre (marquee) | parada (`animation:none`), texto inteiro legível ou cortado com reticências. |
| Paralaxe, cursor personalizado, tilt | desligados. |
| Carrossel automático | sem troca automática; setas e pontos continuam. |
| Slider com "aceno" | sem aceno; a dica vira texto ("arraste ou use as setas"). |
| Rolagem suave (por CSS ou biblioteca) | desligada. |
| Hover com mudança de cor/opacidade | pode ficar (é curto e não desloca). Deslocamentos grandes, não. |

Mesmo **sem** modo reduzido, conteúdo que se move sozinho por mais de 5 s (faixa, carrossel, partículas, vídeo) precisa de um jeito de pausar (WCAG 2.2.2). O botão do item 5 resolve os dois.

## 5. Botão visível

```html
<button id="alternarMovimento" aria-pressed="false">Reduzir movimento</button>
```
```js
botao.addEventListener('click', () => definirMovimento(!calmo(), true));
// ao mudar: aria-pressed e o texto ("Reduzir movimento" / "Ativar movimento")
```

Lugar: rodapé e menu (no celular, dentro do menu aberto). 44px de altura. Nada de ícone sozinho.

## 6. Como testar à mão

- Chrome DevTools → Rendering → "Emulate CSS media feature prefers-reduced-motion: reduce".
- Windows: Configurações → Acessibilidade → Efeitos visuais → Efeitos de animação (desligado).
- macOS e iOS: Acessibilidade → Movimento/Tela → Reduzir movimento.
- Android: Acessibilidade → Remover animações.
- Depois: `node scripts/checar_movimento.js index.html`.
