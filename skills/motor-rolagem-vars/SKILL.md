---
name: motor-rolagem-vars
description: Motor de rolagem sem biblioteca, com um único laço requestAnimationFrame que calcula o progresso de cada seção e grava variáveis CSS (--p, --a, --b, --t, --q, --tx…) para o CSS mover tudo com translate, rotate, scale, opacity e clip-path. Inclui a variante "a rolagem dispara, a animação roda com tempo próprio" (WAAPI), que fica lisa mesmo com a roda do mouse dando saltos. Use sempre que for fazer cena presa, peças que chegam com a rolagem, título que desliza, painel que se abre, barra de progresso ou qualquer efeito amarrado ao scroll num site estático, sem GSAP nem Lenis (ou quando eles pesariam demais), mesmo que o pedido fale só em "animação no scroll" ou "parallax".
license: MIT
---

# motor-rolagem-vars

Um laço só, que escreve números em variáveis CSS. O CSS decide o que cada peça faz com eles. Assim a página tem dezenas de efeitos de rolagem e continua leve, porque:

- só há **um** `requestAnimationFrame` por rolagem, não um por efeito;
- o JS nunca mexe em estilo de peça: escreve `--a: .42` na seção e as peças herdam;
- o navegador só anima `transform`, `opacity`, `filter` e `clip-path`, que não refazem o layout.

Exemplo funcional: `exemplo/index.html` (abra direto no navegador, sem servidor).

## Quando usar outra skill

- **`gsap-scrolltrigger`**: se o projeto já carrega GSAP, ou precisa de `scrub` com inércia, `snap` ou linha do tempo complexa. Este motor cobre o caso "site estático leve", sem dependência.
- **`cena-presa-scroll`**: receita de uma cena com objeto girando e capítulos. Ela pode usar este motor por baixo (a parte "progresso `p` de 0 a 1" é exatamente o que este motor entrega).
- **`motion-foundations`**: tokens de duração e mola para React/Next com `motion/react`. Aqui é JS puro.

## O núcleo (3 funções e um laço)

```js
const limitar = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const fase    = (p, a, b) => limitar((p - a) / (b - a));   // janela [a,b] de p vira 0→1
const suave   = (x) => x * x * (3 - 2 * x);                // smoothstep: tira o tranco
```

- `fase(p, .2, .4)` liga uma peça só entre 20% e 40% da seção.
- `suave()` faz a peça acelerar e frear. Sem ela, todo movimento parece "de máquina".
- Janelas **sobrepostas** (cada peça começa antes da anterior terminar) dão o ritmo bonito: nunca há uma peça parada esperando a outra. Regra prática: início a cada 8–9% e duração de 14%.

O motor completo (cerca de 60 linhas) está em `exemplo/index.html`, na `<script>` marcada "MOTOR". Pontos que importam:

1. **Registrar cenas, não espalhar listeners.** `motor.cena(el, fn, {tipo})` guarda a seção e a função que recebe `p`.
2. **Medir só quando muda o layout.** `top` e `altura` de cada seção são guardados em `medir()`, chamado no `resize` e por um `ResizeObserver` no `<html>` (fontes e imagens mudam a altura). No quadro, o progresso sai de `scrollY` e dos números guardados. Chamar `getBoundingClientRect()` em várias seções a cada quadro é o erro mais comum.
3. **Só calcular o que está perto da tela.** Um `IntersectionObserver` com `rootMargin: "25% 0px"` marca `visivel`. Cena fora da tela não roda.
4. **Não reescrever o mesmo valor.** Se `p` não mudou, a função da cena nem é chamada.
5. **Dois tipos de progresso:**
   - `presa`: `p = (scrollY - topo) / (altura - innerHeight)`. Vai de 0 a 1 enquanto o palco `position: sticky` está preso.
   - `atravessa`: `p = (scrollY + innerHeight - topo) / (innerHeight + altura)`. Vai de 0 quando a seção aparece embaixo até 1 quando sai em cima. Serve para paralaxe e títulos que deslizam.

## Convenção de nomes

Use sempre os mesmos nomes; quem abrir o CSS entende sem ler o JS.

| Variável | Significado |
|---|---|
| `--p` | progresso bruto da seção (0→1) |
| `--a`, `--b`, `--c` | peças principais, cada uma com sua janela e `suave()` |
| `--l0…--l4` | camadas numeradas (objeto que se monta) |
| `--n0…--n2` | notas laterais |
| `--t` | texto final da cena |
| `--q` | painel que se abre (`clip-path`) |
| `--tx` | deslocamento lateral de título gigante |
| `--gp` | barra de progresso de uma cena |

**Estado final como padrão.** Declare no CSS `--a: 1; --t: 1;` na própria seção. Sem JS (ou em movimento reduzido) a página mostra tudo montado. O JS só sobrescreve enquanto anima.

## Receitas de CSS

Use as propriedades individuais `translate`, `rotate` e `scale` (não `transform`): uma não apaga a outra, e uma classe de hover pode mexer em `scale` sem quebrar a rolagem.

```css
/* peças que chegam de lados opostos */
.peca--a { translate: calc((1 - var(--a)) * -60vw) 0; rotate: calc((1 - var(--a)) * -40deg); }
.peca--b { translate: calc((1 - var(--b)) *  60vw) 0; rotate: calc((1 - var(--b)) *  40deg); }
.peca    { opacity: min(1, calc(var(--k, 1) * 5)); }       /* aparece logo no começo da janela */

/* o objeto abre espaço quando o texto entra */
.palco__obj   { translate: calc(var(--t) * -18vw) 0; scale: calc(1 - var(--t) * .08); }
.palco__texto { opacity: var(--t); translate: calc((1 - var(--t)) * 60px) 0; }

/* painel que nasce como cartão arredondado e cresce até a largura toda */
.monta { clip-path: inset(calc((1 - var(--q)) * 8%) calc((1 - var(--q)) * 5%) 0
         round calc((1 - var(--q)) * 64px) calc((1 - var(--q)) * 64px) 0 0); }
.monta.montada { clip-path: none; }        /* tira o custo de pintura quando terminou */

/* título gigante em parábola: entra pela esquerda, alinha no meio, sai pela esquerda */
.gigante { translate: var(--tx, 0) 0; }
```

```js
motor.cena(titulo, (p, el) => el.style.setProperty("--tx", `${(-Math.pow(p - .45, 2) * 80).toFixed(2)}vw`), { tipo: "atravessa" });
```

## Variante: a rolagem dispara, a animação tem tempo próprio

Problema: a roda do mouse anda em saltos de 100 px. Um objeto amarrado direto a `p` "teleporta" a cada clique da roda. Para quedas, chegadas de cartões e números, deixe a rolagem decidir **quando** e uma animação WAAPI decidir **como**:

```js
itens.forEach((el, i) => {
  const dentro = p >= .08 + i * .14;              // limiar de cada item
  if (dentro === el._dentro) return;              // só age quando cruza
  el._dentro = dentro;
  el._anim?.cancel();                              // nunca acumula animações
  el._anim = el.animate(dentro ? QUEDA : SUBIDA, {
    duration: dentro ? 1100 : 600,
    easing: dentro ? "linear" : "cubic-bezier(.5,0,.75,0)",   // o quique já está nos quadros
    fill: "forwards",
  });
});
```

- A queda com quique é uma lista de quadros gerada por uma função `easeOutBounce` (veja o exemplo). A volta, rolando para cima, usa outra curva e é mais curta (60–70% da ida).
- Como a animação é interrompível (`cancel()` e nova animação), ir e voltar rápido nunca quebra.

## Movimento reduzido (`prefers-reduced-motion`)

- Leia a preferência do sistema **e** ofereça um botão visível ("Reduzir movimento", `aria-pressed`). Guarde a escolha em `localStorage`.
- Em modo calmo o motor **não roda**: limpa as variáveis inline (o CSS volta ao estado final), as seções presas perdem a altura extra (`height: auto`) e o palco deixa de ser `sticky`. O conteúdo vira uma página comum, lida de cima para baixo.
- Animações WAAPI de tempo próprio são puladas: os itens já aparecem no lugar.
- Ouça a mudança ao vivo: `matchMedia("(prefers-reduced-motion: reduce)").addEventListener("change", …)`.

## Desempenho no celular

- Cenas presas mais curtas no celular (300vh em vez de 400vh) e no máximo 2 cenas presas antes do preço ou do contato. Rolagem presa demais cansa.
- Use `100dvh` no palco, com `100vh` antes como reserva: `height: 100vh; height: 100dvh;`.
- Sem `backdrop-filter` em elemento fixo: ele repinta a cada quadro de rolagem.
- `will-change` só nas peças que se movem e só durante a cena (ou não use). Em excesso, gasta memória de GPU.
- `filter: blur()` animado é caro: use em poucos elementos ao mesmo tempo.
- Não implemente rolagem suave por JS sequestrando a roda: trava em máquina fraca e briga com o teclado e o leitor de tela.
- `toFixed(4)` nas variáveis evita gravar números enormes, que o navegador precisa interpretar a cada quadro.

## Erros comuns

- Medir layout dentro do laço (`getBoundingClientRect` por seção, por quadro).
- Um `addEventListener("scroll")` por efeito.
- Animar `top`, `left`, `width` ou `height`.
- Esquecer o estado final no CSS: sem JS, a página fica com as peças fora da tela.
- Cena presa sem conteúdo no primeiro quadro (tela vazia por meio segundo de rolagem): comece a primeira janela em `p = .02`.

## Arquivos

- `exemplo/index.html`: motor completo, cena presa com peças de lados opostos e texto final, título em parábola, painel `.monta`, cena "dispara e roda com tempo próprio", barra de progresso e botão de movimento reduzido.
- `referencias/receitas.md`: mais receitas (cor de seção que muda, paralaxe por velocidade, contador amarrado ao scroll) e como portar o mesmo desenho para GSAP se o projeto já usar.
