---
name: video-ia-higgsfield
description: Gera vídeo e imagem com IA na Higgsfield para anúncios e redes sociais — prefere o conector/MCP da Higgsfield se estiver instalado, senão lê a documentação oficial da API antes de qualquer chamada — e traz um roteiro de prompts de vídeo para anúncios (gancho de 3 s, produto, prova, chamada para ação/CTA). Use sempre que o usuário falar em Higgsfield, vídeo com IA, gerar vídeo de anúncio, criativo em vídeo para Reels/TikTok/Ads, image-to-video, text-to-video ou "fazer um comercial com IA", mesmo sem citar a Higgsfield.
---

# video-ia-higgsfield

Ajuda a transformar uma ideia de anúncio em clipes gerados na Higgsfield, com um roteiro que vende
e sem inventar como a API funciona.

## Regra número 1: não invente a API

Esta skill **não traz endpoints, nomes de modelos nem parâmetros da Higgsfield**, de propósito:
eles mudam e um endpoint inventado só gera erro (ou cobrança inesperada). A ordem é:

1. **Conector/MCP da Higgsfield instalado?** Procure ferramentas com "higgsfield" no nome na lista de
   ferramentas da sessão (ou `claude mcp list`). Se houver, use-as: elas já sabem os modelos, os
   parâmetros e a autenticação. Leia a descrição de cada ferramenta antes de chamar.
2. **Sem conector:** leia a documentação oficial da API antes da primeira chamada. Peça ao usuário o
   link da documentação (ou abra o site oficial da Higgsfield, se a sessão tiver acesso à internet) e
   confirme ali: URL base, autenticação (nome do cabeçalho), endpoint de geração, como consultar o
   status do trabalho (geração de vídeo costuma ser assíncrona), formatos, limites e preço por
   geração. Se não conseguir acessar a documentação, diga isso ao usuário e pare na etapa do roteiro.
3. **Sem acesso nenhum:** entregue o roteiro e os prompts prontos para o usuário colar no site.

## A chave

Use `HIGGSFIELD_API_KEY` (ou o nome que a documentação oficial indicar). Ela é configurada pelo
usuário nas configurações do ambiente — nunca colada no chat; se alguém colar, recomende revogar e
gerar outra. Para conferir sem expor o valor:
```bash
python3 scripts/roteiro_anuncio.py checar-chave
python3 scripts/roteiro_anuncio.py checar-chave --nome OUTRO_NOME_DA_DOCUMENTACAO
```

## Custo e confirmação

Gerar vídeo consome créditos. Antes de disparar gerações, diga quantos clipes vai gerar, com qual
modelo/qualidade e, se a documentação informar, quanto custa; espere o "pode gerar". Comece com
**um** clipe de teste antes de gerar o roteiro inteiro.

## Roteiro de anúncio: gancho, produto, prova, chamada

Anúncio curto que funciona segue quatro tempos:

1. **Gancho (0–3 s)** — prende o polegar. Movimento já no primeiro frame, um problema reconhecível,
   um resultado surpreendente ou uma pergunta direta. Sem logo e sem "olá" no começo.
2. **Produto** — o produto em uso, por alguém parecido com o público, com o benefício principal
   (um só) claro.
3. **Prova** — algo verdadeiro que sustenta a promessa: demonstração, antes/depois real, número ou
   depoimento autorizado. Nunca invente depoimento, número ou "antes e depois" que não aconteceu.
4. **Chamada (CTA)** — o que fazer agora, com o produto em destaque e espaço para o texto.

Gere o esqueleto com:
```bash
python3 scripts/roteiro_anuncio.py roteiro --produto "garrafa térmica Aurora" \
  --beneficio "café quente por 12 horas" --publico "uma trabalhadora indo cedo para o serviço" \
  --dor "toma café frio no meio da manhã" --chamada "Garanta a sua com frete grátis" \
  --formato vertical --duracao 15
```
Opções: `--gancho problema|curiosidade|resultado|pergunta`, `--formato vertical|quadrado|horizontal|feed`,
`--json` para mandar cena a cena ao conector. Depois **reescreva** os prompts com o usuário: o script
dá a estrutura; o que vende é o detalhe específico do produto.

### Como escrever um bom prompt de vídeo

- Uma ação principal por clipe; descreva sujeito, ação, cenário, luz, câmera e estilo, nessa ordem.
- Repita a mesma descrição de personagem e de estilo em todas as cenas (consistência).
- Para fidelidade ao produto real, prefira **imagem → vídeo** usando foto do produto enviada pelo
  usuário, se a ferramenta oferecer.
- Texto na tela, logo e preço entram na edição, não no prompt: modelos de vídeo erram letras.
- Evite pedir pessoas reais famosas, marcas de terceiros ou estilos que imitem obra protegida.

## Depois da geração

- Baixe e guarde os arquivos com nomes claros (`cena1-gancho-v1.mp4`).
- Monte na edição: cortes rápidos, legenda queimada (muita gente assiste sem som), CTA no fim.
- Para publicar, use as skills de publicação instaladas (por exemplo, de Instagram ou TikTok), que
  têm suas próprias regras de confirmação.
- Rotule como conteúdo gerado por IA quando a plataforma pedir.

## Conferir na documentação

Tudo sobre a API da Higgsfield: URL base, endpoints, nome do cabeçalho de autenticação, modelos
disponíveis, parâmetros (duração, proporção, imagem de referência), consulta de status, limites e
preços. Esta skill propositalmente não afirma nada disso.

Exemplo de roteiro gerado em `exemplos/roteiro-garrafa-termica.md`.
