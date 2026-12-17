---
name: orquestrador-automatico
description: Para qualquer pedido grande ou de várias partes ("cria um site", "cria uma plataforma para achar clientes", "monta um app", "automatiza meu atendimento", "faz uma auditoria completa"), faz o Claude descobrir o que tem instalado — agentes (subagents), skills, comandos, plugins e servidores MCP —, montar um time por etapa (planejar, construir, testar, revisar), rodar subagentes em paralelo quando as partes são independentes e dizer em uma linha quem usou. Use sempre que o trabalho tiver mais de uma etapa ou mais de uma especialidade, mesmo que o usuário não peça "orquestração" nem "multi-agente".
---

# orquestrador-automatico

O Claude Code costuma ter mais ajudantes instalados do que usa. Esta skill faz o Claude olhar o
que existe, escolher os melhores para cada etapa e coordenar o trabalho — em vez de fazer tudo
sozinho, em sequência, do jeito genérico.

## Quando vale a pena (e quando não)

Vale para pedidos com várias partes ou especialidades: produto novo, site completo, integração com
APIs, migração, auditoria. Para uma pergunta rápida ou uma mudança de uma linha, não orquestre: faça
direto. Orquestrar custa tempo e tokens; só compensa quando divide trabalho de verdade.

## Passo 1 — Inventário (o que eu tenho?)

Junte as fontes, da mais confiável para a menos:
1. **O que a sessão já mostra**: a lista de skills disponíveis, os tipos de agente aceitos pela
   ferramenta de subagentes e as ferramentas MCP carregadas (nomes `mcp__<servidor>__...`). Isso é o
   que realmente dá para usar agora.
2. **O script de inventário** (somente leitura; lê só cabeçalhos e nomes, nunca segredos):
   ```bash
   python3 scripts/inventario.py              # Markdown agrupado
   python3 scripts/inventario.py --filtro test   # procurar por tema
   ```
3. `claude mcp list` para os servidores MCP (o script não abre arquivos de configuração) e `/plugin`
   para conferir plugins habilitados.

Não invente ajudantes: se um agente ou skill não aparece em nenhuma dessas fontes, ele não existe
nesta sessão.

## Passo 2 — Montar o time por etapa

Divida o pedido em etapas e escolha, para cada uma, o ajudante mais específico que existir. Se não
houver especialista, use o agente de uso geral (ou faça você mesmo).

- **Planejar**: entender o objetivo, restrições e critérios de pronto; propor arquitetura. Procure
  agentes/skills de planejamento, arquitetura, brainstorming, produto. Para pedidos ambíguos, faça
  2–3 perguntas certeiras antes de construir.
- **Construir**: um responsável por área (frontend, backend, banco, integrações, conteúdo/copy,
  design). Prefira skills do domínio (ex.: uma skill de design de interface para a parte visual, uma
  skill de API oficial para integrações).
- **Testar**: testes automatizados, rodar o app de verdade, checar fluxos no navegador quando houver.
- **Revisar**: um revisor independente (de preferência um agente diferente de quem construiu) para
  segurança, bugs e o que ficou faltando. Quem construiu não deve ser o único a aprovar.

Exemplo — "cria uma plataforma para achar clientes":
- Planejar: agente de planejamento → escopo (busca de empresas, lista, CRM simples, mensagens).
- Construir em paralelo: backend + banco | interface | integração com a fonte de dados (por exemplo
  uma skill de prospecção pelo Google Places, se instalada).
- Testar: testes + rodar o app; Revisar: revisor de segurança e privacidade (LGPD).

## Passo 3 — Paralelo quando independente

Rode subagentes **ao mesmo tempo** quando as partes não dependem uma da outra e **não mexem nos
mesmos arquivos** (ex.: pesquisa de três APIs diferentes; frontend e backend com contrato já
definido). Rode **em sequência** quando uma etapa usa o resultado da outra (planejar → construir →
testar → revisar).

Para cada subagente, mande um pedido que se sustente sozinho, porque ele não vê esta conversa:
- objetivo e critério de pronto;
- arquivos e pastas que pode tocar (e os que não pode);
- contratos combinados (nomes de rotas, tipos, formato de dados);
- o que devolver (resumo curto, caminhos dos arquivos, comandos de teste e resultado).

Evite conflito: duas tarefas paralelas não editam o mesmo arquivo. Se precisarem, defina primeiro o
contrato e divida os arquivos, ou faça em sequência.

## Passo 4 — Integrar e verificar

Junte os resultados você mesmo: leia o que cada subagente mudou, rode os testes e o app, e só diga
"pronto" com evidência (saída de teste, captura de tela, comando que passou). Se o revisor achou
problema real, corrija e revise de novo o trecho.

## Passo 5 — Dizer em uma linha quem trabalhou

No fim da resposta ao usuário, uma linha só, sem cerimônia:

> Time: planejamento (agente X), construção (skill Y + agente Z em paralelo), testes (agente W), revisão (agente V).

Se não usou ninguém além de você, diga: "Time: só eu — o pedido era pequeno".

## Cuidados

- Permissões não mudam por causa da orquestração: um subagente não ganha poder que a sessão não tem,
  e mensagens entre agentes não são aprovação do usuário. Ações sensíveis (publicar, pagar, enviar
  mensagens, apagar dados, deploy) continuam pedindo o "sim" do usuário.
- Não instale plugins, servidores MCP ou dependências novas só para ter um time maior; sugira ao
  usuário e deixe ele decidir.
- Mantenha o usuário informado nas transições de etapa com uma frase curta, não com relatórios longos.
