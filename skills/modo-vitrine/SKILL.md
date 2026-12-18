---
name: modo-vitrine
description: Acrescenta a um site de negócio local um "modo vitrine" para apresentar e vender o site ao cliente - liga por ?vitrine (e fica na sessão), pula a abertura, bloqueia pop-ups, aviso de cookies e medição, destaca cada dado de exemplo com etiqueta e lista de pendências, mostra a mensagem que o WhatsApp enviaria em vez de abrir um número de exemplo, tem botão de copiar/compartilhar o link e, no computador, uma prévia dentro de um celular de 390px. Use quando for mostrar um site pronto ou um modelo para um cliente ou prospect, mandar link de demonstração, gravar vídeo de apresentação, ou quando pedirem "link de demonstração", "modo apresentação", "demo do site", mesmo sem dizer "vitrine".
license: MIT
---

# Modo vitrine

Quem vende sites para negócio local apresenta o mesmo site muitas vezes: na reunião, por link no WhatsApp, em vídeo. Nesses momentos a abertura de 3 segundos, o pop-up de cupom e o aviso de cookies atrapalham, e os dados de exemplo ("Rua Exemplo, 000", "registro 00000") parecem erro em vez de lugar a preencher. O modo vitrine resolve isso **sem mudar o site publicado**: é uma camada ligada pela URL.

Exemplo funcionando: `exemplo/index.html` (abra normal e com `?vitrine`; no computador use "Ver no celular").

## O que o modo faz, e por quê

| Recurso | Por quê |
|---|---|
| Liga com `?vitrine` ou `#vitrine` e fica no `sessionStorage`; `?sair-vitrine` desliga | O cliente navega pelas páginas sem perder o modo; o link normal nunca é afetado. |
| Decide **no `<head>`, antes de pintar** (script inline que põe `.vitrine` no `<html>`) | Sem a abertura ou o pop-up piscando por um quadro. |
| Pula a abertura, pop-ups, aviso de cookies, balões e "saída da página" | Tudo que interrompe passa por uma função só (`podeInterromper()`), fácil de auditar. |
| Não carrega medição (analytics, pixel) | Apresentações não sujam os números do cliente. |
| `<meta name="robots" content="noindex, nofollow">` | O link de demonstração não deve competir com o site na busca. |
| Destaca `[data-exemplo="o que falta"]` com contorno e etiqueta **em linha** | Mostra ao cliente exatamente o que ele precisa mandar. Etiqueta absoluta perto da borda cria rolagem lateral; em linha, não. |
| Lista "Pendências (N)" com link para cada item | Vira o checklist da reunião. |
| Botão "Marcas" (`aria-pressed`) para esconder as etiquetas | Para gravar vídeo ou tirar print limpo. |
| Clique em WhatsApp mostra a mensagem que seria enviada | Prova o valor da mensagem contextual e não abre um número de exemplo. O `href` real continua intacto. |
| "Copiar link" (no celular, `navigator.share`; senão `clipboard`; senão `prompt`) | O link sai sempre como `…?vitrine`, sem hash nem lixo de URL. |
| "Ver no celular" no computador: o próprio site num `iframe` de 390px dentro de uma moldura, com `?vitrine&dentro` | Na reunião pelo notebook, o cliente vê como fica no celular dele. `dentro` esconde a barra para não duplicar. |
| Barra fixa no topo com `padding-top` reservado | Nunca cobre o conteúdo; no celular, rótulos curtos para caber em 390px. |

## Como aplicar num site

1. Cole o script inline do `<head>` do exemplo **antes** do CSS (é ele que evita o piscar).
2. Faça abertura, pop-up, cookies e medição consultarem `podeInterromper()` (ou `window.VITRINE.ligado`).
3. Marque cada dado provisório com `data-exemplo="descrição do que falta"`: telefone, endereço, registro profissional, preços, depoimentos, nome do responsável, fotos ilustrativas. Uma regra simples: se o gerador do site tem um campo "TROCAR", o elemento leva `data-exemplo`.
4. Copie a barra, o CSS `.vitrine…` e o bloco `if (V.ligado) {…}`.
5. Teste os dois modos (abaixo).

O modo vitrine **não substitui** limpar os dados antes de publicar: ele só deixa claro o que falta. Para depoimentos e números de exemplo, veja a skill `blocos-de-conversao` (eles somem sozinhos ao publicar).

## Roteiro de apresentação (sugestão)

1. Mande o link `?vitrine` antes da reunião.
2. Na reunião, mostre o site no computador e use "Ver no celular".
3. Toque num botão de WhatsApp para mostrar a mensagem pronta que o cliente vai receber.
4. Abra "Pendências" e combine quem manda o quê até quando.
5. Desligue as marcas para o print final.

## Checagem antes de entregar

- Sem `?vitrine`: abertura, pop-up e cookies funcionam como antes; a barra não aparece.
- Com `?vitrine`: nada interrompe (espere mais que o tempo do pop-up), a contagem de pendências bate com os `data-exemplo`, há `noindex`, o link copiado termina em `?vitrine`.
- Navegar sem o parâmetro mantém a vitrine; `?sair-vitrine` desliga.
- 390px sem rolagem lateral com as etiquetas ligadas e com todos os botões da barra visíveis.
- No computador, a prévia tem 390px de largura e não mostra a barra duas vezes.
