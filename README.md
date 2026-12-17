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
