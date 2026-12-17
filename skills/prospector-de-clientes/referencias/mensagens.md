# Mensagens, follow-up, respostas e reunião

Todas as mensagens são rascunhos. A pessoa copia, revisa e envia uma por uma, do aparelho ou da
conta dela.

## Anatomia da primeira mensagem (qualquer canal)

1. Quem é você e o que faz, em uma frase, com a cidade ("Faço sites para imobiliárias em Campinas").
2. O gancho: o fato observado, sem humilhar ("abri o site de vocês no celular e o filtro fica cortado").
3. Uma oferta pequena e real que você já tem pronta ou consegue fazer hoje (3 prints com o que mudaria,
   um rascunho da página de um imóvel). Nada de "diagnóstico gratuito" que você não vai fazer.
4. A chamada: 15 minutos por vídeo, com 2 horários concretos ou o link de agenda do dono.
5. A linha de saída, sempre: "Se não fizer sentido, me avisa que não volto a escrever."

Tom: primeira pessoa, frases curtas, sem travessão, sem ponto de exclamação em sequência, sem
"espero que esteja bem", sem "solução inovadora". Leia em voz alta: se soa como anúncio, reescreva.

## Por canal

| Canal | Tamanho | Quando usar |
|---|---|---|
| E-mail | 80 a 140 palavras + assinatura | Primeiro contato padrão, para o e-mail comercial que a empresa publicou. Assunto com o fato, em minúsculas, sem isca: "Busca de imóveis do site de vocês no celular". |
| DM no Instagram | até ~500 caracteres | Empresa ativa no Instagram, sem e-mail publicado. Do perfil comercial do dono, à mão. Cite um post real e recente. |
| WhatsApp | até ~700 caracteres, 3 a 5 linhas | Só se a empresa divulga o WhatsApp como canal de atendimento (site, bio, Perfil da Empresa) ou se a pessoa já respondeu em outro canal. Do celular do dono, uma conversa por vez. A Política de Mensagens do WhatsApp Business pede opt-in para mensagens iniciadas por empresas: na dúvida, use e-mail, ligação ou visita. |
| Ligação ou visita | roteiro de 4 frases | Quando não há canal escrito ou a região é pequena. Mesma anatomia, falada. |

Nunca: lista de transmissão para quem não pediu, robô no WhatsApp pessoal, API não oficial,
extensão que envia sozinha, várias contas para driblar limite.

## Follow-up em 3 passos

Só se não houver resposta. Resposta "não" ou "sair" encerra na hora.

| Passo | Quando | Conteúdo |
|---|---|---|
| 1 | 3 dias úteis depois | Lembrete curto + a oferta pequena pronta ("os 3 prints estão prontos, posso mandar?"). |
| 2 | 7 dias depois do primeiro | Um valor novo: um trabalho real seu parecido, ou o rascunho da página de um imóvel deles. Se o dono não tem trabalho real para mostrar, escreva `[NEED: link de um trabalho real]` e não invente. Repete os 2 horários. |
| 3 | 14 dias depois do primeiro | Encerramento gentil: "vou parar de escrever por aqui", deixa o contato. Depois disso, status `sem_interesse` e prazo para apagar. |

Toda mensagem do follow-up também tem a linha de saída (o passo 3 já é a própria saída).

## Quando a pessoa responde

O dono cola a resposta; classifique e rascunhe a próxima mensagem.

| Resposta | O que fazer |
|---|---|
| Interessada | Mande os prints/rascunho prometidos e 2 horários ou o link de agenda. Quando ela escolher, gere o `.ics` (abaixo). Status `respondeu`, depois `reuniao_marcada`. |
| "Já temos site do sistema" | Pergunte qual sistema usam e se ele exporta os imóveis (muitos sistemas imobiliários exportam o XML que vai para os portais). Se exportar, o site novo pode ler a mesma carteira. Não afirme que exporta antes de conferir. |
| "Quanto custa?" | Dê a faixa real do dono, ou diga que depende do tamanho e que os 15 minutos servem para isso. Não invente desconto com prazo. |
| "Agora não" | Agradeça, pergunte se pode voltar em uma data que ela escolher. Sem data, encerre. |
| "Não" / "Sair" / sem educação | Agradeça em uma linha, não argumente. Status `descadastrado`, apague rascunhos e dados; guarde só o nome da empresa numa lista de "não contatar". |

## Reunião

1. Ofereça 2 horários do dono (em dias úteis, horário comercial) ou o link de agenda que ele
   informar (Google Agenda com agendamento de horários, Calendly, Cal.com). Não invente link.
2. Quando a pessoa confirmar um horário, gere o rascunho:
   ```bash
   python3 scripts/prospector.py ics --com "Imobiliária X" --inicio 2026-12-22T10:00 \
     --link "https://meet.example/abc" --saida reuniao-imobiliaria-x.ics
   ```
   O `.ics` vem sem convidados e com status provisório. O dono importa na agenda dele, confere e
   convida a pessoa por lá.
3. Rascunhe a confirmação ("Combinado, terça 22/12 às 10h, 15 minutos. Te mando o link por aqui.")
   e um lembrete para o dia, que o dono envia se quiser.
