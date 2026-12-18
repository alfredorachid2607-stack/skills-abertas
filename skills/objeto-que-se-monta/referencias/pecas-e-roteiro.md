# Peças e roteiro por tipo de negócio

A regra de ouro: a ordem de chegada segue a ordem real de montagem do objeto. Quem entende do assunto reconhece, e quem não entende sente que "faz sentido".

| Negócio | Objeto | Peças, na ordem | Movimento |
|---|---|---|---|
| Imobiliária, construtora | casa ou prédio | terreno → paredes → telhado → janelas/porta → árvore | terreno sobe reto; paredes e telhado de lados opostos; janelas acendem por último |
| Restaurante | prato | prato → base (arroz, massa) → acompanhamento → proteína → folhas | prato sobe de baixo; folhas caem girando |
| Hamburgueria | lanche | pão de baixo → carne → queijo → salada → pão de cima | tudo cai reto, o pão de cima por último com leve quique |
| Oficina | roda | disco de freio → aro → pneu → parafusos | aro e pneu chegam de lados opostos girando 360° em sentidos contrários |
| Salão, perfumaria | frasco ou esmalte | corpo → líquido → tampa → rótulo | corpo sobe; tampa gira ao descer |
| Barbearia | navalha | cabo → lâmina (gira no pino) | lâmina abre em volta do pino medido |
| Odontologia | implante | pino → conector → coroa | na ordem da cirurgia |
| Energia solar | painel | estrutura → células → moldura → cabo | estrutura sobe; células "assentam" uma a uma |
| Academia | barra | barra → anilhas (dos dois lados) → presilhas | anilhas vêm de lados opostos |
| Floricultura | buquê | papel → caules → flores → laço | flores leves giram muito |

## Pedido para IA de imagem (modelo)

> Product photo of a [objeto], front view, centered, plain [cor] background, single soft key light from the left, no text, no hands, no logo, high detail. Then the same image split into separate parts.

Gere a imagem inteira **uma vez**. Faça os recortes num editor sobre essa mesma imagem (não peça imagens separadas: elas não vão casar). Se o modelo de IA tiver edição por máscara, use para "completar" a parte escondida de uma peça (ex.: o pedaço da parede atrás do telhado), mantendo o quadro.

## Recortes no editor

- Uma camada por peça; exporte cada camada com "tamanho da imagem" (não "recortar ao conteúdo").
- Borda: 1 px de suavização. Sem halo claro (passe "remover fundo" com contração de 1 px).
- Para peças que ficam atrás de outras, pinte a parte escondida (senão aparece um buraco enquanto ela voa).

## Notas laterais

Duas notas curtas que ensinam algo verdadeiro sobre o objeto (material, cuidado, diferencial). Nada de "qualidade" ou "excelência": diga o que é. Se for ilustração, marque "Imagem ilustrativa" perto do objeto.

## Checklist antes de entregar

- [ ] Todas as peças com o mesmo tamanho de quadro e alfa limpo (o script não deu aviso).
- [ ] A cena presa não começa vazia (palavra de fundo ou primeira peça já visível).
- [ ] Abertura: pular por botão, Esc e `#âncora`; some sozinha em menos de 5 s; só na primeira visita.
- [ ] Movimento reduzido: sem abertura, objeto montado, sem rolagem presa.
- [ ] 390 px: objeto, texto e botão cabem sem rolagem lateral; botão flutuante não cobre o "Pular".
