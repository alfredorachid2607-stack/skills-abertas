---
name: carregar-skill
description: "Use SEMPRE que a tarefa pedir uma técnica, ferramenta ou especialista que não está entre as skills carregadas (ex.: GSAP, Three.js, Remotion, SEO, anúncios, legenda, banco de dados, um agente especialista). A biblioteca do projeto tem cerca de 1.300 skills e 700 agentes guardados fora do contexto para economizar crédito; esta skill acha o certo e o carrega só quando precisa."
license: MIT
---
# Carregar skill sob demanda

A biblioteca fica em `biblioteca/skills/` e `biblioteca/agentes/` e NÃO entra no contexto de cada mensagem (isso gastava muito crédito). Só as skills de `.claude/skills/` ficam sempre carregadas.

## Quando a tarefa precisar de algo que não está carregado
1. Procure: `python3 .claude/skills/carregar-skill/scripts/buscar.py "<o que precisa, em poucas palavras>"`.
2. Leia SÓ o `SKILL.md` escolhido (o caminho aparece na busca) e siga-o; abra os arquivos de referência dele só se precisar.
3. Agente especialista: leia o `.md` do agente e use o texto dele como instrução de um subagente `general-purpose`, só se a tarefa for grande. Tarefa pequena: faça direto.
4. Se a skill vai ser usada sempre neste projeto: `buscar.py --ativar <nome>`. Para tirar de novo: `--desativar <nome>`.

## Economia
- Não leia a biblioteca inteira nem o `biblioteca/INDICE.md` todo: use a busca.
- Carregue no máximo 1 a 3 skills por tarefa.
- Caminho antigo `.claude/skills/<nome>/` que não existe mais: está em `biblioteca/skills/<nome>/`.
