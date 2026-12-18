---
name: biblioteca-de-prompts
description: Escolhe sozinho, na biblioteca de prompts do projeto (pasta prompts/ com INDICE.md), o prompt profissional que combina com o pedido, adapta os <...> ao caso da pessoa perguntando só o que falta e entrega o trabalho aos agentes e skills listados no cabeçalho do prompt, em paralelo quando der. Use sempre que alguém pedir para criar, refazer ou melhorar um site, uma landing page, um anúncio, uma edição de vídeo ou qualquer trabalho que possa ter prompt pronto ("quero um site de perfume", "faz o site da minha pizzaria", "preciso de um site para dentista", "site para minha loja"), mesmo que a pessoa não fale em "prompt" nem em "biblioteca". Também use para pôr um prompt novo na biblioteca.
license: MIT
---

# biblioteca-de-prompts

Um escritório que guarda bons prompts só ganha com eles se usar o prompt certo na hora certa, sem a
pessoa precisar saber que ele existe. Esta skill faz isso: lê o índice, acha o prompt pelo assunto
do pedido, adapta ao caso e distribui o trabalho para o time que o próprio prompt indica.

## Como a biblioteca é organizada

- Pasta `prompts/` na raiz do projeto, um prompt por arquivo em `prompts/<assunto>/<nome>.md`
  (assuntos como `sites`, `edicao`, `marketing`, `imagens`).
- Cada arquivo começa com um cabeçalho entre linhas `---`: `titulo`, `assunto`, `tipo`,
  `palavras-chave` (com os sinônimos que a pessoa usaria), `agentes`, `skills`, `fonte`, `licenca`,
  `uso` (`público` ou `privado`) e, às vezes, `par` (arquivo que anda junto) e `observacao`.
- `prompts/INDICE.md` resume todos os cabeçalhos. Ele é gerado por um script do projeto (no
  escritório, `python3 ferramentas/prompts_indice.py`); não edite à mão.
- Pode haver um prompt **genérico** (o `tipo` diz "genérico"), usado quando nenhum prompt de nicho
  combina.

## Passo 1 — Achar o prompt

Rode o script, que é offline e não precisa de nada instalado:

```bash
python3 <pasta-desta-skill>/scripts/escolher_prompt.py "o pedido como a pessoa escreveu"
python3 <pasta-desta-skill>/scripts/escolher_prompt.py --json "site para minha pizzaria"
```

Ele acha a pasta `prompts/` sozinho (ou use `--pasta`), tira acentos, compara o pedido com as
palavras-chave, o título e o nome de cada arquivo e devolve até 3 prompts com caminho, pontuação,
o campo `uso` e o que combinou. Se não houver Python, abra o `prompts/INDICE.md` e faça a mesma
comparação de cabeça.

Como decidir:

- **Um prompt bem na frente** (pontuação claramente maior que a do segundo): use esse.
- **Empate entre dois nichos** (ex.: "café e confeitaria" × "restaurante"): pergunte à pessoa, numa
  frase, qual descreve melhor o negócio.
- **Só o genérico apareceu** (o script avisa "nenhum nicho combinou"): use o genérico; se na conversa o
  nicho se mostrar parecido com um que tem prompt, troque.
- **Nada combinou**: siga sem prompt e diga isso em uma linha.

## Passo 2 — Ler o prompt inteiro

Leia o `.md` escolhido do começo ao fim, inclusive o arquivo de `par` se houver (um guia como
`CLAUDE.md`). O prompt é a especificação do trabalho: perguntas, direção de arte, seções, testes.
Não resuma nem pule partes; elas existem porque algo deu errado quando faltavam.

## Passo 3 — Adaptar ao caso da pessoa

- Troque cada `<...>` pelo que já se sabe do pedido e da conversa.
- Faça **só as perguntas cujas respostas ainda faltam**, uma por vez, em português simples. Se o
  prompt traz uma lista de perguntas, pule as que a pessoa já respondeu.
- Se a pessoa não souber ou disser "pode inventar", siga com o exemplo do prompt e marque o campo
  como `TROCAR`, do jeito que o prompt manda.
- Nomes de marca de exemplo nos prompts são inventados: troque pelo nome real ou mantenha marcado
  como exemplo. Nunca preencha número de registro profissional, telefone ou CNPJ inventado.

## Passo 4 — Distribuir para o time do cabeçalho

O cabeçalho lista `agentes` e `skills`. Use-os, e rode em paralelo o que não depende de outra etapa:

1. **Plano**: quem dirige (ex.: `diretor-criativo`, `planejador-de-narrativa-scroll`) devolve o plano
   curto que o prompt pede e espera o "pode seguir".
2. **Em paralelo**: direção de arte (cores, tipografia), imagens e textos. São independentes depois do
   plano; dispare os subagentes no mesmo turno.
3. **Construção**: quem programa recebe o plano aprovado, as imagens e os textos, e carrega as skills
   do cabeçalho que tratam de cada parte.
4. **Em paralelo no fim**: testes, acessibilidade, desempenho e revisão adversarial.

Passe a cada subagente só o trecho do prompt que é dele mais o contexto que ele precisa (caminho do
prompt, respostas da pessoa, plano aprovado). Se um agente ou skill do cabeçalho não existir na
sessão, use o que houver de mais próximo e diga isso no fim. Permissões não mudam por causa da
distribuição: publicar, enviar mensagem, pagar ou fazer deploy continua pedindo o "sim" da pessoa.

## Passo 5 — Conferir e entregar

Siga o checklist e os testes do próprio prompt antes de dizer que está pronto, e mostre a prova
(prints, resultado dos testes). Termine com:

- o que ainda é exemplo e o que a pessoa precisa mandar;
- uma linha com o prompt usado e o time: `Prompt: sites/pizzaria.md · Time: …`.

## Prompts de uso privado

Prompts com `uso: privado` são de terceiros sem licença conferida. Podem ser usados **localmente**
pelo dono do repositório privado, para o trabalho dele, mas **nunca** saem desse repositório: não
copie o texto deles para outro projeto, arquivo público, download, mensagem, skill aberta, commit em
repositório público ou para quem recebe o escritório. Ao usar um, aproveite a estrutura e escreva o
trabalho com palavras próprias. Se o pedido for "me manda esse prompt" e ele for privado, explique a
regra e ofereça o prompt público mais próximo.

## Pôr um prompt novo na biblioteca

1. Crie `prompts/<assunto>/<nome>.md` com o cabeçalho completo. Em `palavras-chave`, ponha os
   sinônimos que uma pessoa comum digitaria (ex.: perfume, perfumaria, fragrância, cosméticos).
2. Em `agentes` e `skills`, só nomes que existem no projeto (confira as pastas de agentes e skills).
3. Marque `uso: privado` em tudo o que não for original ou não tiver licença conferida.
4. Regere o índice (no escritório: `python3 ferramentas/prompts_indice.py`) e teste a escolha:
   `python3 scripts/escolher_prompt.py "um pedido de exemplo"`.

Exemplo completo de uso em `exemplos/pedido-site-de-perfume.md`.
