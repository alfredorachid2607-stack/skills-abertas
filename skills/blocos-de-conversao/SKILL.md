---
name: blocos-de-conversao
description: Monta os blocos que transformam visita em contato num site de negócio local, na ordem que converte - provas (avaliações, números, selos), preço/planos, garantia, FAQ e CTA final - com textos prontos e uma trava contra depoimento falso (tudo que o cliente ainda não enviou aparece marcado "exemplo" e some sozinho ao publicar). Use ao criar ou revisar landing page, página de serviço, seção de depoimentos, tabela de preços, perguntas frequentes, garantia ou "chamada final" de site de negócio local, ou quando pedirem para "aumentar a conversão" de um site, mesmo que não citem os blocos.
license: MIT
---

# Blocos de conversão

Depois do hero, a página precisa responder, nesta ordem, às perguntas que a pessoa faz antes de chamar: **"funciona mesmo?" → "quanto custa?" → "e se der errado?" → "e aquela dúvida…" → "como começo?"**. Cada bloco responde a uma e termina num caminho para o WhatsApp.

Exemplo funcionando: `exemplo/index.html` (abra também com `?publicado` para ver a versão sem nenhum conteúdo de exemplo).

## A ordem, e por quê

1. **Provas** logo depois do hero: números (com fonte), 3 avaliações curtas e selos concretos. A confiança vem antes do preço, senão o preço parece caro.
2. **Preço / planos**: 2 a 4 opções, uma em destaque só se for verdade ("Mais pedido"), "a partir de" quando o valor varia, o que está incluso em tópicos, um botão por plano que manda o **nome do plano** no WhatsApp.
3. **Garantia** logo depois do preço, onde nasce o medo. Concreta: prazo, o que cobre, como acionar em passos.
4. **FAQ**: 4 a 7 perguntas que são objeções reais (prazo, preço que muda, quem precisa estar presente, pagamento, área atendida). Gera também os dados estruturados `FAQPage` a partir do mesmo conteúdo.
5. **CTA final**: repete a promessa do hero em outra frase, um botão só, e uma linha de reforço (tempo de resposta, sem compromisso).

Variações por tipo de negócio (urgente, considerado, regulado, loja) em `referencias/ordem-e-textos.md`.

## Honestidade: a trava contra depoimento falso

Depoimento, número ou selo inventado é publicidade enganosa (CDC, art. 37) e, quando descoberto, derruba a confiança no site inteiro. Por isso:

- **Todo item que o cliente não enviou leva `exemplo: true`** nos dados e aparece com uma etiqueta amarela "Exemplo", mais uma faixa no topo da página.
- **`DADOS.publicado = true` esconde tudo que é exemplo**, e o bloco que ficar vazio some (não sobra título sem conteúdo). Preços de exemplo escondem a seção de planos inteira. Selo "Mais pedido" sem confirmação (`destaqueReal: false`) não aparece.
- Nome do autor de exemplo é "Cliente de exemplo", nunca um nome de pessoa inventado.
- Avaliação real só com autorização de quem escreveu; prefira trechos do perfil do próprio cliente no Google com link para lá (`linkAvaliacoes`). Nunca link para perfil, vídeo ou avaliação de outro negócio.
- Não gere `AggregateRating`/`Review` em JSON-LD com dados de exemplo (e o Google ignora avaliações que o próprio negócio publica sobre si).
- Nichos regulados (saúde, psicologia, advocacia e outros): sem depoimento de resultado, sem antes/depois de paciente, sem preço quando o conselho proíbe. Veja `referencias/honestidade.md`.

## Detalhes de construção

- Os blocos são desenhados a partir de um objeto `DADOS`; o HTML só tem as seções e os títulos. Trocar de cliente = trocar os dados.
- Números: `font-variant-numeric: tabular-nums`, contador que corre até o valor só quando aparece e só sem movimento reduzido; o texto final já está no HTML (sem JS, aparece o número certo).
- Estrelas em SVG com `role="img"` e `aria-label="5 de 5 estrelas"`; nada de emoji.
- FAQ com `<details>/<summary>` nativo (teclado e leitor de tela sem JS), alvo mínimo de 48px.
- Plano em destaque com borda de 2px e sombra longa e fraca; os outros com botão secundário. Um botão principal por bloco.
- Links de WhatsApp com mensagem do contexto (veja `whatsapp-contextual`).

## Checagem antes de entregar

- Com `publicado` ligado não aparece nenhuma etiqueta "Exemplo", nenhum depoimento, número ou selo não confirmado, e nenhum bloco vazio.
- Sem `publicado`, todo conteúdo de exemplo está marcado e a faixa aparece.
- Cada botão de plano abre o WhatsApp com o nome e o valor do plano.
- 390px sem rolagem lateral; FAQ abre pelo teclado; sem erro de console.
