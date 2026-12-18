---
name: gerador-de-nicho
description: Monta um site novo de negócio local a partir de um molde (motor comum + dados.js + bloco final de CSS + imagens) e troca de nicho sem deixar restos do anterior - ids, classes, textos de interface, tokens, imagens e preloads de outro nicho. Inclui a checagem vazamento-de-modelo, um script que procura palavras de outros nichos (lista configurável) em todo o site. Use sempre que a pessoa quiser "fazer o mesmo site para outro nicho", "adaptar o modelo da clínica para pizzaria", gerar um modelo novo, duplicar um site, criar template de site para vender a vários clientes, ou revisar um site gerado antes de mostrar ao cliente, mesmo que não use a palavra "molde" ou "gerador".
license: MIT
---

# gerador-de-nicho

Um molde reaproveitável é o que permite entregar um site de alto nível em horas. Mas ele cobra um preço: cada nicho deixa rastros no próximo. "Agende pelo WhatsApp" numa hamburgueria, `#tratamentos` numa imobiliária, a imagem da seringa baixada com prioridade alta e jogada fora pelo JS. O visitante não sabe o nome do defeito, mas sente que é "modelo", e o dono do negócio, que conhece o próprio ramo, percebe na hora. Esta skill organiza a troca para que o site novo pareça feito do zero.

## Anatomia do molde

O molde tem quatro partes, e só três mudam:

1. **Motor comum** (`index.html`, parte comum do `estilo.css`, `app.js`): não muda entre nichos. Nenhum texto de negócio, nenhuma cor escrita, nenhum id com nome de nicho.
2. **`dados.js`**: tudo o que é do cliente e do nicho: nome, contatos, serviços, preços, textos de interface (`ROTULOS`) e regras do conselho profissional. Formato e marca de "dados de exemplo": skill `dados-do-cliente`.
3. **Bloco final de CSS** ("NICHO · <nome>"): um `:root` com o tema (skill `tema-por-nicho`) e os ajustes de posição das peças do objeto.
4. **`imagens/`**: só o que o nicho usa, com nomes neutros.

Detalhes, árvore de arquivos e nomes neutros recomendados: `referencias/estrutura-do-molde.md`.

## Fluxo para criar um nicho novo

1. **Copie o molde limpo**, não o último site entregue. Copiar o site do cliente anterior é como herdar o nome, o telefone e as fotos dele.
2. **Defina o nicho** e o que ele usa: agendamento? sacola? consulta? regras de conselho? (skill `conformidade-por-nicho`). Isso decide quais seções entram e quais saem.
3. **Escreva o `dados.js`** do zero a partir do modelo da skill `dados-do-cliente`, com os textos de interface do nicho. Ex.: restaurante diz "Reserve sua mesa"; oficina, "Agende a revisão"; advocacia não fala em preço.
4. **Troque o bloco final de CSS**: novo `:root` (paleta, metal, fontes) e o `<link>` do Google Fonts. Não toque nos componentes.
5. **Troque as imagens** e apague as que sobrarem. Remova `preload`/`fetchpriority` de imagens que o nicho não usa.
6. **Remova as seções que não servem** (ex.: sacola num escritório de advocacia), apagando o HTML, o CSS e o JS delas, não só escondendo.
7. **Rode as checagens** (abaixo) até aprovar. Depois rode a skill `qa-site-artefato` no navegador.

## Checagem vazamento-de-modelo

```bash
python3 scripts/vazamento_de_modelo.py pasta-do-site --nicho imobiliaria
python3 scripts/vazamento_de_modelo.py pasta-do-site --nicho pizzaria \
        --extra "Nome do cliente anterior,5511999990000,dominio-antigo.com.br" --relatorio vazamento.md
python3 scripts/vazamento_de_modelo.py --listar     # nichos e grupos disponíveis
```

O script procura, em HTML, CSS, JS, JSON, SVG e nomes de arquivo:

- **palavras de outros nichos**, inclusive dentro de ids e nomes de código (quebra `planoSeringas`, `metodo__rosto`, `mini--dente`), em comentários e em textos padrão do `app.js`;
- **grupos de interface** que o nicho não usa (agendamento, sacola, saúde, comida…);
- **palavras extras** com `--extra`: use sempre com o nome, telefone, domínio e @ do cliente de onde o molde veio;
- **mídia quebrada** (citada e inexistente), **mídia órfã** (existe e ninguém usa) e **preload desperdiçado**;
- `:root` duplicado e marcadores `TROCAR` restantes.

A lista de palavras fica em `referencias/palavras-por-nicho.json`, editável: acrescente o nicho novo assim que criá-lo (palavras com `*` são prefixo; acento e maiúsculas são ignorados). Se uma palavra for legítima neste site (ex.: "CRM" como sistema numa imobiliária), libere com `--permitir "crm"`. O script sai com código 1 se achar vazamento, então pode travar um gerador automático.

## Depois da troca

- `python3 <skills>/tema-por-nicho/scripts/checar_tema.py pasta --js`: nenhuma cor fixa fora do tema (o botão dourado não vaza).
- Skill `dados-do-cliente`: dados de exemplo marcados e nenhum WhatsApp falso.
- Skill `conformidade-por-nicho`: o que o conselho do nicho novo proíbe saiu (preço, depoimento, antes e depois…).
- Skill `qa-site-artefato`: prints em 390 e 1440, toque, imagens, console.

## Sinais de que o molde precisa de conserto (e não o site)

Se a mesma correção aparece em todo nicho novo, conserte o molde uma vez: texto padrão de outro nicho no `app.js`, cor escrita num componente, id com nome de nicho, seção que só existe para um nicho sem como desligar pelo `dados.js`. Cada conserto no molde vale para todos os sites seguintes.
