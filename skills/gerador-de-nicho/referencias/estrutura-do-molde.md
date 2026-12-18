# Estrutura de um molde de site de nicho

Um molde bom separa o que **nunca** muda entre nichos (o motor) do que **sempre** muda (dados, tema, imagens). Se para trocar de nicho alguém precisa editar o motor, o molde está vazando.

## Índice
1. Árvore de arquivos
2. O que vai em cada parte
3. Nomes neutros (ids, classes, variáveis)
4. Bloco final de CSS do nicho
5. Textos de interface vêm dos dados
6. Gerador automático (opcional)

## 1. Árvore de arquivos

```
site-<nicho>/
├── index.html          ← motor: estrutura das seções, sem texto de negócio
├── estilo.css          ← motor (comum) + UM bloco final "NICHO · <nome>"
├── app.js              ← motor: rolagem, cenas, modal, WhatsApp; zero texto de nicho
├── dados.js            ← tudo do cliente e do nicho (ver skill dados-do-cliente)
└── imagens/
    ├── hero.webp, hero-m.webp        (paisagem e retrato)
    ├── objeto-1.webp … objeto-5.webp (recortes do mesmo quadro, se houver objeto que se monta)
    └── og.jpg                        (prévia para redes)
```

Sem build: o site abre direto do arquivo, funciona como artefato e pode ser publicado em qualquer hospedagem estática.

## 2. O que vai em cada parte

| Parte | Muda por nicho? | Contém |
|---|---|---|
| `app.js` | não | motor de rolagem (`limitar`, `fase`, `suave`), entradas, modal, slider, WhatsApp contextual, movimento reduzido |
| `index.html` | só a ordem e a presença de seções | esqueleto com ids neutros; os textos são preenchidos por `dados.js` ou ficam como `data-campo="..."` |
| `estilo.css` (parte comum) | não | componentes, layout, animações; só `var(--...)`, nenhuma cor escrita |
| `estilo.css` (bloco final) | sim | `:root` do tema (skill `tema-por-nicho`), fontes, ajustes do objeto do nicho |
| `dados.js` | sim | negócio, contatos, serviços, preços, textos de interface, regras do conselho |
| `imagens/` | sim | só o que o nicho usa |

## 3. Nomes neutros

Ids e classes descrevem a **função** na página, não o nicho de origem. Assim nada precisa ser renomeado, e o `vazamento_de_modelo.py` não acusa restos.

- Seções: `#inicio`, `#servicos`, `#monte` (montagem/combos), `#metodo`, `#galeria`, `#prova` (avaliações), `#planos` ou `#precos`, `#perguntas`, `#local`, `#contato`.
- Peças do objeto: `.peca-1 … .peca-5`, `.objeto`, `.palco` (nunca `.seringa`, `.burger__pao`, `.mini--dente`).
- Variáveis JS: `SERVICOS`, `PLANOS`, `ITENS`, `ROTULOS` (nunca `TRATAMENTOS`, `CLINICA`, `planoSeringas`).
- Imagens: `objeto-1.webp`, `ambiente-2.webp` (nunca `abertura-spray.webp`).

## 4. Bloco final de CSS do nicho

```css
/* ================= NICHO · imobiliária ================= */
:root{ /* tema completo: cores, fontes, escala (skill tema-por-nicho) */ }
/* ajustes do objeto deste nicho: só posição/tamanho/ordem das peças, sem cor */
.peca-1{ --dx: -18vw; --dy: 6vh; --r: -14deg; }
.peca-2{ --dx:  22vw; --dy: -4vh; --r:  10deg; }
/* ================= fim do NICHO ================= */
```

Regra: o bloco final tem **um** `:root`. Nada de `:root` em camadas de versões (v2, v3, v4.5) no meio do arquivo.

## 5. Textos de interface vêm dos dados

O vazamento mais caro é o texto de interface que ficou no motor: "Agende pelo WhatsApp" numa hamburgueria, "Toque no que quer mudar" num restaurante, o fallback "gostaria de agendar um horário" numa loja. Todo texto que um visitante lê vem de `dados.js`:

```js
// dados.js
const ROTULOS = {
  ctaPrincipal: "Ver cardápio",
  ctaWhats: "Pedir pelo WhatsApp",
  fimMensagem: "e gostaria de fazer um pedido.",
  mapaDica: "Toque num ponto do prato",
  vazio: "Sua sacola está vazia. Escolha um item no cardápio.",
};
```

No `app.js`, o texto padrão é neutro e curto (`ROTULOS.ctaWhats || "Falar no WhatsApp"`), nunca uma frase de outro nicho.

## 6. Gerador automático (opcional)

Se você gera nichos com um script (ex.: um `gerar-nicho` em Node ou Python que copia o molde, troca o bloco final e o `dados.js`), inclua no fim dele:

```bash
python3 <skills>/gerador-de-nicho/scripts/vazamento_de_modelo.py site-novo --nicho <nicho>
python3 <skills>/tema-por-nicho/scripts/checar_tema.py site-novo --js
```

e falhe a geração se algum dos dois sair com código 1.
