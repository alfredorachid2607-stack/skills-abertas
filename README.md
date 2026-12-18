# skills-abertas

Skills abertas (licença MIT) para o **Claude Code**, escritas em português do Brasil. Cada skill
ensina o Claude a fazer um trabalho real usando **APIs oficiais**, com prévia e confirmação antes de
qualquer ação pública e com segredos sempre fora do chat.

## As skills

| Skill | O que faz |
|---|---|
| [`tiktok-total`](skills/tiktok-total/SKILL.md) | Opera uma conta do TikTok: publica vídeo e fotos (direto ou rascunho), lê perfil e métricas, OAuth do Login Kit; modo navegador opcional, com login manual. |
| [`clientes-no-google`](skills/clientes-no-google/SKILL.md) | Acha empresas locais pelo Google Places API (New), prioriza quem não tem site ou tem nota baixa, gera CSV e resumo com abordagem — respeitando a LGPD. |
| [`prospector-de-clientes`](skills/prospector-de-clientes/SKILL.md) | Prospecção um a um que só rascunha: acha empresas em fontes públicas, qualifica com fatos conferidos, escreve mensagem (WhatsApp, e-mail, DM) e 3 follow-ups, propõe reunião com rascunho `.ics` e gera pipeline CSV/Markdown. Não envia nada. |
| [`instagram-reels-publicador`](skills/instagram-reels-publicador/SKILL.md) | Publica Reels, foto e carrossel pela Instagram Graph API (container → status → publish), conferindo cota e legenda. |
| [`whatsapp-cloud-atendente`](skills/whatsapp-cloud-atendente/SKILL.md) | Atende pela WhatsApp Cloud API: modelos só com opt-in, respostas na janela de 24 h, webhook com assinatura validada e opt-out automático. |
| [`orquestrador-automatico`](skills/orquestrador-automatico/SKILL.md) | Para pedidos grandes, lista agentes, skills, comandos, plugins e MCPs instalados, monta um time por etapa e roda subagentes em paralelo. |
| [`video-ia-higgsfield`](skills/video-ia-higgsfield/SKILL.md) | Gera vídeo/imagem com IA na Higgsfield (via conector/MCP ou documentação oficial, sem inventar endpoints) e traz roteiro de anúncio: gancho 3 s, produto, prova, chamada. |
| [`biblioteca-de-prompts`](skills/biblioteca-de-prompts/SKILL.md) | Escolhe sozinho, na biblioteca de prompts do projeto (pasta prompts/ com INDICE.md), o prompt profissional que combina com o pedido, adapta os <...> ao caso da pessoa perguntando só o que falta e entrega o trabalho aos agentes e skills list |
| [`blocos-de-conversao`](skills/blocos-de-conversao/SKILL.md) | Monta os blocos que transformam visita em contato num site de negócio local, na ordem que converte - provas (avaliações, números, selos), preço/planos, garantia, FAQ e CTA final - com textos prontos e uma trava contra depoimento falso (tudo |
| [`camera-na-foto-webgl`](skills/camera-na-foto-webgl/SKILL.md) | Faz a câmera "andar" dentro de uma foto comum usando um mapa de profundidade (claro = perto) e um shader WebGL de paralaxe - o que está perto cresce e se desloca mais que o fundo, como um passeio filmado. |
| [`carregar-skill`](skills/carregar-skill/SKILL.md) | Use SEMPRE que a tarefa pedir uma técnica, ferramenta ou especialista que não está entre as skills carregadas (ex.: GSAP, Three.js, Remotion, SEO, anúncios, legenda, banco de dados, um agente especialista). |
| [`conformidade-por-nicho`](skills/conformidade-por-nicho/SKILL.md) | Regras de publicidade de conselhos profissionais e de anúncios para sites de negócio local - CRECI/COFECI (imobiliária), CRO/CFO (dentista), CRM/CFM (publicidade médica), CRMV (veterinária), CREFITO/COFFITO (fisioterapia), CRP/CFP (psicolog |
| [`conversa-whatsapp-no-scroll`](skills/conversa-whatsapp-no-scroll/SKILL.md) | Cria uma seção com um celular realista em que uma conversa de WhatsApp se escreve conforme a rolagem (mensagens, "digitando…", tiques azuis, foto, cartão de agenda), para mostrar o primeiro contato e reduzir o medo de chamar, com versão par |
| [`dados-do-cliente`](skills/dados-do-cliente/SKILL.md) | Separa todo o conteúdo do cliente de um site de negócio local (nome, WhatsApp, endereço, horários, serviços, preços, fotos, registro profissional, textos de interface) num único dados.js ou JSON, com uma faixa visível "dados de exemplo" até |
| [`entradas-no-scroll`](skills/entradas-no-scroll/SKILL.md) | Entradas de elementos ao rolar a página com IntersectionObserver - catálogo declarativo [seletor, tipo, escada, atraso], títulos que entram letra a letra ou palavra a palavra com desfoque e leve rotação (sem prejudicar o leitor de tela), pa |
| [`formulario-que-chega`](skills/formulario-que-chega/SKILL.md) | Faz o formulário de contato de um site estático chegar de verdade no e-mail do cliente sem servidor próprio (Web3Forms ou Formspree, com a chave fora do repositório e injetada no deploy) e uma newsletter que realmente envia a inscrição, com |
| [`galeria-horizontal-presa`](skills/galeria-horizontal-presa/SKILL.md) | Seção presa (sticky) em que a rolagem vertical anda uma fileira de fotos para o lado - portfólio, obras, pratos, ambientes, depoimentos - com distância medida pelo scrollWidth (qualquer quantidade de itens), fotos levemente desalinhadas, ba |
| [`gerador-de-nicho`](skills/gerador-de-nicho/SKILL.md) | Monta um site novo de negócio local a partir de um molde (motor comum + dados.js + bloco final de CSS + imagens) e troca de nicho sem deixar restos do anterior - ids, classes, textos de interface, tokens, imagens e preloads de outro nicho. |
| [`hero-cinematografico`](skills/hero-cinematografico/SKILL.md) | Receita de hero de alto nível para site de negócio local - foto ou vídeo de luz única em tela cheia (100dvh), camadas com profundidade (foto, palavra gigante "dentro" da foto, primeiro plano recortado por cima), véu de 90° para leitura, tít |
| [`linhas-sobre-foto`](skills/linhas-sobre-foto/SKILL.md) | Conteúdo que ensina em cima da foto - linhas SVG finas que se desenham sobre a imagem etapa por etapa (método, avaliação, medidas, como funciona) numa seção presa, e um mapa de pontos clicáveis de 44 px que explicam cada parte, com lista de |
| [`modal-e-slider-acessiveis`](skills/modal-e-slider-acessiveis/SKILL.md) | Padrões prontos e testados de modal (diálogo) acessível - dialog nativo com showModal, foco que entra e fica preso, Esc, fundo inerte, foco devolvido sem pular a página, folha inferior no celular - e de slider/régua arrastável (antes e depo |
| [`modo-vitrine`](skills/modo-vitrine/SKILL.md) | Acrescenta a um site de negócio local um "modo vitrine" para apresentar e vender o site ao cliente - liga por ?vitrine (e fica na sessão), pula a abertura, bloqueia pop-ups, aviso de cookies e medição, destaca cada dado de exemplo com etiqu |
| [`motor-rolagem-vars`](skills/motor-rolagem-vars/SKILL.md) | Motor de rolagem sem biblioteca, com um único laço requestAnimationFrame que calcula o progresso de cada seção e grava variáveis CSS (--p, --a, --b, --t, --q, --tx…) para o CSS mover tudo com translate, rotate, scale, opacity e clip-path. |
| [`movimento-reduzido-real`](skills/movimento-reduzido-real/SKILL.md) | Faz a versão parada COMPLETA de um site com muita animação, ligada sozinha pelo prefers-reduced-motion do sistema (sem depender de ?calmo na URL) - sem abertura, entradas já visíveis, cenas presas viram lista, canvas/partículas/WebGL param, |
| [`objeto-que-se-monta`](skills/objeto-que-se-monta/SKILL.md) | Faz o objeto-símbolo do negócio (casa, prato, roda, frasco, luminária, painel solar…) se montar na tela a partir de recortes de UMA imagem, todos no mesmo quadro. |
| [`particulas-de-foto`](skills/particulas-de-foto/SKILL.md) | Transforma uma foto ou ilustração em milhares de pontos coloridos que se espalham como areia e voltam a formar a imagem (com a rolagem, um clique ou o mouse), em canvas 2D com buffer de pixels ou em WebGL para dezenas de milhares de pontos. |
| [`pedido-com-sacola`](skills/pedido-com-sacola/SKILL.md) | Cria uma sacola de pedido sem servidor para site de negócio local - adicionar itens, quantidades com + e −, soma em reais, entrega ou retirada com taxa, endereço, pagamento, observação, sacola guardada no aparelho e sincronizada entre abas  |
| [`qa-site-artefato`](skills/qa-site-artefato/SKILL.md) | Checklist e script de QA (Playwright + Chromium, Node) para site estático de negócio local antes de dizer "pronto" ou mostrar ao cliente - abre o site em 390x844 e 1440x900, tira prints, mede rolagem lateral, alvos de toque menores que 44px |
| [`regua-antes-depois`](skills/regua-antes-depois/SKILL.md) | Régua arrastável que compara duas imagens do mesmo enquadramento - antes × depois (reforma, limpeza, restauração, paisagismo) ou foto × camadas (a mesma foto com e sem medidas, anotações, planta, leitura técnica, a "régua educativa") - aces |
| [`ritmo-da-pagina`](skills/ritmo-da-pagina/SKILL.md) | Controla o ritmo de sites imersivos de negócio local - abertura (intro) de no máximo ~3 s, pulável por botão, Esc, toque e link, mostrada só na primeira visita e nunca com botão focável escondido do leitor de tela; no máximo 3 a 4 cenas pre |
| [`secao-sazonal`](skills/secao-sazonal/SKILL.md) | Cria uma seção de data comemorativa (Natal, Black Friday, Dia das Mães, dos Pais, dos Namorados, das Crianças, Páscoa) que liga e desliga sozinha pela data no fuso America/Sao_Paulo, com contagem regressiva correta ("Faltam 7 dias", "Falta  |
| [`tema-por-nicho`](skills/tema-por-nicho/SKILL.md) | Monta e audita o tema visual de um site de negócio local (perfumaria, imobiliária, clínica, restaurante, oficina, advocacia…) como variáveis CSS - paleta de 4 papéis sem preto nem branco puros, um "metal" em 3 tons, 3 fontes com papéis fixo |
| [`video-em-destaque`](skills/video-em-destaque/SKILL.md) | Coloca um vídeo leve em destaque num site de negócio local - pôster local, muted + playsinline + loop, nenhum byte baixado até ele chegar perto da tela, toca só com 40% visível e pausa ao sair, botões próprios de pausar e ligar som (48px),  |
| [`whatsapp-contextual`](skills/whatsapp-contextual/SKILL.md) | Faz cada botão de WhatsApp de um site montar uma mensagem diferente a partir do que a pessoa escolheu (serviço, data, período, itens, imóvel, plano, resposta de quiz), com wa.me + encodeURIComponent, número vindo dos dados do cliente e um b |
| [`time-de-marketing`](skills/time-de-marketing/SKILL.md) | Monta e roda um time de marketing de uma pessoa só com o Claude: 7 módulos (pesquisa e conteúdo, estúdio criativo, distribuição e comunidade, e-mail, leads e agenda, busca e site, ciclo de análise) que funcionam em ciclo semanal, com aprova |

Cada pasta tem `SKILL.md` (instruções para o Claude), `scripts/` (Python 3 só com biblioteca padrão)
e `exemplos/`. Todos os scripts têm `--help`.

## Instalação

### Como plugin (recomendado)

No terminal:
```bash
claude plugin install tiktok-total --marketplace alfredorachid2607-stack/skills-abertas
```
Ou dentro do Claude Code:
```
/plugin marketplace add alfredorachid2607-stack/skills-abertas
/plugin install tiktok-total@skills-abertas
```
Troque `tiktok-total` pelo
nome da skill que quiser. Cada skill é um plugin separado: instale só as que for usar.

### Copiando a pasta

```bash
git clone https://github.com/alfredorachid2607-stack/skills-abertas.git
mkdir -p ~/.claude/skills
cp -r skills-abertas/skills/tiktok-total ~/.claude/skills/
```
Para valer só num projeto, copie para `.claude/skills/` dentro dele.

## Requisitos

- Claude Code e Python 3.8+ (os scripts não têm dependências externas).
- Contas e apps de desenvolvedor nas plataformas que for usar: TikTok for Developers, Google Cloud
  (Places API New), Meta for Developers (Instagram Graph API, WhatsApp Cloud API), Higgsfield.
- O modo navegador do `tiktok-total` é opcional e usa Playwright, que o próprio usuário instala no
  computador dele (`pip install playwright`).

Variáveis de ambiente usadas:

- `tiktok-total`: `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET`, `TIKTOK_ACCESS_TOKEN` (opcional)
- `clientes-no-google`: `GOOGLE_PLACES_API_KEY`
- `prospector-de-clientes`: nenhuma (o script é offline; para buscar no Google, use `clientes-no-google`)
- `instagram-reels-publicador`: `IG_ACCESS_TOKEN`, `IG_USER_ID`, `IG_GRAPH_HOST`, `IG_GRAPH_VERSION`
- `whatsapp-cloud-atendente`: `WHATSAPP_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_WABA_ID`,
  `WHATSAPP_APP_SECRET`, `WHATSAPP_VERIFY_TOKEN`, `WHATSAPP_GRAPH_VERSION`
- `video-ia-higgsfield`: `HIGGSFIELD_API_KEY` (ou o nome que a documentação oficial indicar)

## Segurança — leia antes de usar

- **Segredos nunca no chat.** Configure chaves e tokens como variáveis de ambiente (nas
  configurações do ambiente ou no seu terminal). Os scripts não imprimem segredos; tokens salvos em
  disco ficam com permissão 600. Se colar um token no chat por engano, revogue e gere outro.
- **Nada público sem confirmação.** Publicar, comentar e enviar mensagem só acontecem com
  `--confirmar`, depois de o Claude mostrar a prévia e você dizer "pode".
- **APIs oficiais primeiro.** Automatizar sites fora da API oficial (o modo navegador do TikTok)
  pode violar os Termos de Serviço e levar a bloqueio da conta. A skill avisa e nunca clica em
  "Publicar" por você.
- **Privacidade e LGPD.** Prospecção só com dados públicos de empresas, contato individual e opção de
  sair. WhatsApp só inicia conversa com quem deu opt-in registrado.
- **Sem código de terceiros.** Este repositório não tem hooks, `settings.json`, `.mcp.json`, nem
  scripts que baixam e executam código.
- **Varredura estática.** As skills foram verificadas com um scanner de segurança de skills
  (modo estático). Os alertas que sobram são esperados num cliente de API: o token lido de variável
  de ambiente vai para o host oficial fixo (TikTok, Google, Meta), e as skills não declaram
  `allowed-tools` — de propósito, porque no Claude Code esse campo pré-aprova ferramentas, o que
  diminuiria a segurança. Os hosts da Meta são uma lista fechada e IDs passam por validação.
- Endpoints e limites mudam: cada `SKILL.md` tem uma seção **"Conferir na documentação"** com o que
  deve ser confirmado na documentação oficial antes de usar em produção.

## Contribuindo

Pull requests são bem-vindos. Mantenha: português do Brasil, só APIs oficiais, scripts sem
dependências, prévia + `--confirmar` para qualquer ação pública, e nada de endpoint inventado — se
não tiver certeza, escreva "conferir na documentação".

## Licença

[MIT](LICENSE) © Escritório 2D contributors

---

## English (short)

**skills-abertas** is an MIT-licensed collection of Claude Code skills written in Brazilian
Portuguese: TikTok posting and analytics via official APIs (`tiktok-total`), local lead discovery with
Google Places API New (`clientes-no-google`), draft-only one-to-one B2B prospecting
(public sources, fact-based scoring, WhatsApp/e-mail/DM drafts, 3-step follow-up, `.ics` meeting draft, CSV
pipeline; LGPD-compliant, never sends anything) (`prospector-de-clientes`), Instagram Reels/carousel publishing via the Graph API
(`instagram-reels-publicador`), WhatsApp Cloud API customer service with mandatory opt-in
(`whatsapp-cloud-atendente`), automatic multi-agent orchestration (`orquestrador-automatico`) and
Higgsfield AI video with an ad-script framework (`video-ia-higgsfield`).

Install one skill as a plugin with `claude plugin install <name> --marketplace alfredorachid2607-stack/skills-abertas`
(or `/plugin marketplace add alfredorachid2607-stack/skills-abertas` then `/plugin install <name>@skills-abertas`), or
copy `skills/<name>` into `~/.claude/skills/`. Scripts are Python 3 standard library only. Secrets
live in environment variables, never in the chat; every public action requires an explicit
`--confirmar` after a preview.
