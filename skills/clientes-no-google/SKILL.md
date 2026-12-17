---
name: clientes-no-google
description: Acha clientes em potencial (empresas locais) pelo Google — Google Places API (New), Text Search e Place Details — para um nicho e uma cidade, separa quem não tem site, só tem rede social, tem nota baixa ou poucas avaliações, gera um CSV priorizado e um resumo com abordagem sugerida, respeitando a LGPD. Use sempre que o usuário quiser prospectar clientes, montar lista de leads (lead generation), "achar empresas sem site", "quem precisa de site em <cidade>", prospecção local para agência, freelancer de sites, marketing ou SEO local, mesmo que ele não fale em "Google Places".
---

# clientes-no-google

Transforma "quero achar clientes para vender site/marketing em Campinas" numa lista curta, priorizada
e com o que dizer a cada um — usando só dados públicos de empresas vindos da API oficial do Google.

## Por que assim

- **API oficial, não raspagem do Google Maps.** Raspar o Maps viola os Termos do Google e quebra à toa;
  a Places API é estável, tem cota e custo previsíveis.
- **Poucos e bons, não mil contatos frios.** O valor está em priorizar quem realmente precisa (sem site,
  nota baixa) e abordar um a um. Disparo em massa queima a reputação de quem vende e é spam.
- **LGPD.** Empresas não são titulares de dados, mas MEI e profissionais liberais muitas vezes usam
  nome e telefone pessoais — isso é dado pessoal. Por isso: só o que a própria empresa publicou no
  perfil comercial, uso para um contato comercial pertinente (legítimo interesse), opção clara de sair
  da lista, e apagar quem pedir ou quem não virou conversa.

## Configuração

O usuário cria uma chave no Google Cloud Console com a **Places API (New)** ativada, restringe a chave
a essa API e guarda em `GOOGLE_PLACES_API_KEY` nas configurações do ambiente. Não peça a chave no chat.

Custo: a Places API cobra por requisição conforme os campos pedidos (o `X-Goog-FieldMask`). Campos
como site e nota ficam em faixas de preço mais altas. Avise o usuário e prefira `--paginas` baixo no
primeiro teste (conferir os preços atuais e a cota gratuita na documentação do Google Maps Platform).

## Fluxo

1. **Entenda o alvo.** Nicho (ex.: "dentista", "pet shop", "oficina mecânica") e cidade/bairro. Se o
   usuário vende algo específico (site, tráfego pago, gestão de avaliações), isso muda o filtro.
2. **Busque** (até 3 páginas de 20 = 60 resultados por consulta):
   ```bash
   python3 scripts/buscar_clientes.py buscar --nicho "dentista" --cidade "Campinas, SP" --saida lugares.json
   ```
   Para cobrir uma cidade grande, repita por bairro ("dentista em Cambuí, Campinas") em vez de aumentar
   páginas — a busca de texto devolve no máximo cerca de 60 por consulta.
3. **Filtre e priorize** (offline, não gasta cota):
   ```bash
   python3 scripts/buscar_clientes.py filtrar --entrada lugares.json --csv clientes.csv --nota-max 4.0 --min-avaliacoes 20
   ```
   Pontuação: sem site +3, site que é só Instagram/Facebook/WhatsApp/Linktree +2, nota abaixo de
   `--nota-max` +2, menos de `--min-avaliacoes` avaliações +1. Empresas fechadas e duplicadas saem.
   Use `--sem-site` para quem vende site; `--todos` para ver a lista inteira.
4. **Resuma** com abordagem sugerida:
   ```bash
   python3 scripts/buscar_clientes.py resumo --csv clientes.csv --nicho dentista --top 10
   ```
5. **Refine com o usuário.** Mostre o resumo, pergunte se quer detalhar algum (`detalhes --place-id`),
   escrever a mensagem de primeiro contato de um lead específico, ou buscar outros bairros.

## Mensagem de primeiro contato

Quando pedirem, escreva uma por empresa, curta, específica e honesta. Estrutura:
- quem é você e por que está falando com *aquela* empresa (algo real do perfil dela);
- um problema observado sem humilhar ("não achei um site de vocês no Google");
- uma oferta pequena e concreta;
- saída fácil: "se não fizer sentido, é só me avisar que não volto a escrever".

Não invente números ("vocês perdem 70% dos clientes"), não finja ser cliente, não prometa posição no
Google nem remover avaliações. Para mandar pelo WhatsApp, lembre que a WhatsApp Business exige opt-in
para mensagens iniciadas pela empresa — o primeiro contato frio deve ser por ligação, e-mail comercial
publicado ou visita.

## Cuidados com os dados

- O CSV é uma lista de trabalho. Não monte base para revender, não cruze com dados pessoais de outras
  fontes, não colete e-mails pessoais de sócios.
- Os Termos do Google Maps Platform limitam guardar conteúdo da API por muito tempo (o `place_id` pode
  ser guardado; o resto deve ser atualizado pela API). Conferir na documentação as regras atuais de
  cache antes de transformar o CSV em CRM permanente.
- Nunca grave a chave da API no CSV, em commits ou em logs.

## Conferir na documentação

- Preços por SKU (Essentials/Pro/Enterprise) de cada campo do field mask e a cota gratuita atual.
- Limite de resultados por consulta e por página do Text Search.
- Regras de cache/armazenamento dos Termos de Serviço do Google Maps Platform.

Exemplo offline (sem chave) em `exemplos/`: `lugares_exemplo.json` (empresas fictícias) e o
`clientes_exemplo.csv` gerado por `filtrar`.
