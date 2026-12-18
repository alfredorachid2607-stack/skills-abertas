---
name: tema-por-nicho
description: Monta e audita o tema visual de um site de negócio local (perfumaria, imobiliária, clínica, restaurante, oficina, advocacia…) como variáveis CSS - paleta de 4 papéis sem preto nem branco puros, um "metal" em 3 tons, 3 fontes com papéis fixos - e garante que nenhuma cor fique escrita fora dos tokens, para o botão dourado de um nicho não vazar para o outro. Inclui checagem de contraste WCAG AA e um script que lê o CSS e aponta cores fixas fora do :root. Use sempre que a pessoa falar em paleta, cores do site, tokens, variáveis CSS, tema, trocar a cor, "o botão ficou dourado na oficina", contraste, fonte do título, par tipográfico, design system de site pequeno, ou for criar ou adaptar um site para um nicho novo, mesmo que não diga "token".
license: MIT
---

# tema-por-nicho

Um site de nicho bem feito tem uma identidade que parece nascida do produto: o chocolate e o ouro da perfumaria, o petróleo e o bronze da imobiliária, a brasa da hamburgueria. E quando o mesmo molde atende vários nichos, ele só continua bonito se **toda** cor e fonte morar num lugar só. O defeito mais comum desses moldes é o tema vazar: um gradiente dourado escrito direto no `.btn`, uma seção marrom fixa, a cor da partícula no JS. O site da oficina vermelha sai com botão dourado e o cliente percebe que é "modelo".

Esta skill resolve as duas coisas: **montar** o tema certo e **provar** que nada escapa dele.

## O sistema (o que todo tema precisa ter)

1. **Paleta de 4 papéis, sem #000 e sem #fff.**
   - `--escuro`: escuro tingido (chocolate, petróleo, tijolo, noite azulada). Preto puro achata a foto e parece tela desligada.
   - `--papel`: claro quente ou frio, nunca branco de tela.
   - `--texto`: para texto corrido no papel.
   - `--texto-2`: o escuro clareado, para texto secundário (ainda ≥ 4,5:1).
2. **Um metal em 3 tons**: `--metal` (base), `--metal-claro` (brilho), `--metal-creme` (quase-creme). "Metal" é o papel, não o material: em pet shop pode ser pêssego, em nutrição pode ser mel.
3. **Papéis derivados**, para que componente nenhum precise inventar cor: `--sobre-escuro`, `--sobre-escuro-2`, `--acento-texto` (metal escurecido que passa como texto no claro), `--sobre-metal` (texto do botão), `--metal-grad`, `--secao-escura`, `--linha`, `--sombra-cor`, `--brilho-metal`, `--cursor`, `--particula-rgb`.
4. **3 fontes com papéis fixos**: `--f-display` (H1 fino e gigante, e também corpo/interface), `--f-titulo` (H2/H3), `--f-sotaque` (uma palavra manuscrita por título, a 1.1em, na cor de destaque; nunca em parágrafo, botão ou preço). Em nichos sóbrios (advocacia, imobiliária de alto padrão) o sotaque vira o itálico da própria serifa.
5. **Nomes de papel, nunca de cor.** `--metal`, não `--ouro`. Quando o nicho seguinte usar cobre, `--ouro: #C7733A` vira mentira e alguém vai "consertar" escrevendo a cor no componente.

O bloco pronto, comentado, está em `referencias/tokens-modelo.css`. As paletas e trios de fontes de 14 nichos, já aprovados no contraste, estão em `referencias/paletas-por-nicho.md` (leia quando for escolher a paleta).

## Fluxo

1. **Ache a paleta no produto.** Abra as fotos do cliente (ou as que vão ao site) e tire delas o escuro, o claro e o tom que brilha. Use a paleta do nicho em `referencias/paletas-por-nicho.md` só como ponto de partida. Se tiver a skill `ui-ux-pro-max`, `--domain color "<nicho>"` e `--domain typography` ajudam a variar.
2. **Escreva um único `:root`** a partir de `referencias/tokens-modelo.css`. Um só: CSS com `:root` empilhado de versões antigas faz ninguém saber qual valor vale.
3. **Ligue os componentes aos papéis.** Botão: `background: var(--metal-grad); color: var(--sobre-metal)`. Seção escura: `background: var(--secao-escura); color: var(--sobre-escuro)`. Sombra colorida: `var(--brilho-metal)`.
4. **Tire as cores do JS.** Canvas, partículas e cursores leem o tema:
   ```js
   const css = getComputedStyle(document.documentElement);
   const rgb = css.getPropertyValue('--particula-rgb').trim();   // "220 193 149"
   ctx.fillStyle = `rgb(${rgb} / ${alfa})`;
   ```
   Para SVG inline, use `fill="currentColor"` ou `style="fill: var(--metal)"`.
5. **Rode a checagem** e corrija até aprovar:
   ```bash
   python3 scripts/checar_tema.py caminho/do/site --js            # pasta inteira, CSS + HTML + JS
   python3 scripts/checar_tema.py estilo.css --matriz              # para que serve cada token
   python3 scripts/checar_tema.py estilo.css --par "--preco:--papel" --relatorio tema.md
   ```
   Ele aponta: cor fixa fora dos blocos de tema (com arquivo, linha e seletor), token redefinido com cor fixa dentro de componente, preto/branco puros no tema, `:root` duplicado, cores e trincas RGB no JS, e contraste abaixo de AA nos 9 pares padrão, nos pares pedidos com `--par` e em toda regra que declara `color` junto com `background`. Sai com código 1 se reprovar.
6. **Confira no navegador** o que o script não vê: o botão principal e as seções escuras com a cor do nicho, o sotaque em uma palavra só, o contraste de texto sobre foto (véu de 90°, escuro à esquerda).

## Regras de contraste (WCAG 2.x AA)

- Texto normal: **4,5:1**. Texto grande (≥ 24px, ou ≥ 18,66px em negrito) e ícones/bordas que informam: **3:1**.
- Metal claro quase nunca passa como texto no papel. Por isso existe `--acento-texto`. Se a pessoa insistir em texto dourado no claro, use o `--acento-texto` e guarde o metal para fios, ícones grandes e fundos.
- Texto sobre gradiente: o script testa contra cada ponta. O texto tem que passar nas duas.
- Texto sobre foto não é calculável estaticamente: garanta um véu (`linear-gradient(90deg, color-mix(in srgb, var(--escuro) 88%, transparent), transparent 62%)`) e confira no print.

## Onde cor fixa é aceitável

- Dentro de `:root`, `html`, `[data-tema=...]` e `.tema-...` (blocos de tema). Outros seletores de tema: `--tema-sel ".modo-noite"`.
- Preto ou branco **com transparência** em sombra e véu genéricos (`rgb(0 0 0 / .3)`): o script lista à parte, sem reprovar. Use `--estrito` se o nicho pede sombra tingida (fica mais rico: `var(--sombra-cor)`).
- Imagens e SVG de arquivo: fora do escopo do CSS; se forem ícones, prefira SVG com `currentColor`.

## Trocar de nicho

Trocar de nicho = trocar o `:root` (cores e fontes) e o `<link>` do Google Fonts. Se for preciso mexer em qualquer outro seletor para a cor mudar, há um vazamento: crie o papel que falta no tema e use-o. Para o resto da troca (textos, ids, imagens, dados), use a skill `gerador-de-nicho`.
