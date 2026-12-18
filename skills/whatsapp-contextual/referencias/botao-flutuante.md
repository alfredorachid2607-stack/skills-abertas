# Botão flutuante de WhatsApp: variações e teste

## Quando esconder (resumo)

| Situação | Motivo |
|---|---|
| Hero na tela | O hero já tem o CTA principal; o flutuante duplicaria e cobriria a legenda. |
| Seção com `data-sem-flutuante` | Seções com CTA próprio (formulário, sacola, plano, CTA final). |
| Algo clicável sob o botão (+10px de folga) | Nunca roubar o toque de um link, botão ou campo. |
| Campo em foco em aparelho de toque | O teclado virtual sobe e o botão "pula" para cima do campo. |
| `dialog[open]` ou gaveta aberta | O modal tem o próprio botão de enviar. |

## Variações

**Barra inferior no celular.** Para sites em que quase todo visitante quer falar logo (oficina, delivery, emergência), troque o círculo por uma barra fixa de 56–64px com "Chamar no WhatsApp" e reserve o espaço: `body{padding-bottom:calc(64px + env(safe-area-inset-bottom))}`. A barra continua sumindo sobre formulários e com teclado aberto.

**Balão de convite.** Se o cliente quiser o balão ("Posso ajudar?"), mostre só depois de 10–15 s **fora do hero**, uma vez por sessão (`sessionStorage`), com botão de fechar de 44px. Nunca sobre o conteúdo do meio da tela no celular.

**Rótulo no computador.** Em telas largas (`min-width: 1024px`) o botão pode virar pílula com texto ("Conversar"), porque há margem lateral livre.

## Por que medir a caixa em vez de `elementsFromPoint`

`elementsFromPoint` só olha alguns pontos; um campo que encosta 3px na borda do botão passa despercebido. Comparar a caixa do botão (com folga) com a caixa de cada elemento clicável é exato e barato: rode no máximo uma vez por quadro (`requestAnimationFrame`) e só depois de rolagem, redimensionamento ou mudança de foco.

Se a página tiver centenas de elementos clicáveis, filtre por quem está perto da borda inferior: pule os que têm `bottom < caixa.t` ou `top > caixa.b` antes de comparar na horizontal (o exemplo já faz isso).

## Teste automatizado (Playwright)

```js
await page.setViewportSize({ width: 390, height: 844 });
const altura = await page.evaluate(() => document.documentElement.scrollHeight);
for (let y = 0; y < altura; y += 120) {
  await page.evaluate((y) => scrollTo(0, y), y);
  await page.waitForTimeout(80);
  const cobertos = await page.evaluate(() => {
    const b = document.querySelector('.wa-flutuante');
    if (!b.classList.contains('visivel')) return [];
    const r = b.getBoundingClientRect();
    return [...document.querySelectorAll('a,button,input,select,textarea,label,summary')]
      .filter((el) => el !== b && !b.contains(el))
      .filter((el) => { const e = el.getBoundingClientRect();
        return e.width && e.left < r.right && e.right > r.left && e.top < r.bottom && e.bottom > r.top; })
      .map((el) => el.outerHTML.slice(0, 60));
  });
  if (cobertos.length) console.log('cobre em', y, cobertos);
}
```

Confira também que cada `href` de WhatsApp tem `?text=` e que o texto decodificado (`new URL(href).searchParams.get('text')`) contém o que foi escolhido.
