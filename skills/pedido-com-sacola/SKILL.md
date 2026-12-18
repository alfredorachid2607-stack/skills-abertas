---
name: pedido-com-sacola
description: Cria uma sacola de pedido sem servidor para site de negócio local - adicionar itens, quantidades com + e −, soma em reais, entrega ou retirada com taxa, endereço, pagamento, observação, sacola guardada no aparelho e sincronizada entre abas - que termina enviando o pedido completo e formatado pelo WhatsApp, sem pagamento real; inclui o modo "monte seu pacote/kit" (escolha até N com soma "a partir de"). Use para cardápio de restaurante, padaria, delivery, loja de bairro, encomendas, "monte seu combo", "monte seu pacote de serviços", lista de visitas de imóveis ou qualquer "carrinho" que feche no WhatsApp, mesmo que peçam "carrinho" ou "checkout".
license: MIT
---

# Pedido com sacola (e "monte seu pacote")

Para o negócio local, o checkout é uma conversa: a sacola junta o que a pessoa quer e vira **uma mensagem de WhatsApp com tudo formatado** (itens, quantidades, subtotal, taxa, total, entrega ou retirada, endereço, pagamento, observação). O dono não precisa de sistema nem de taxa de aplicativo; o cliente não precisa de cadastro.

**Não há pagamento no site.** Diga isso perto do botão ("Nada é cobrado aqui. A loja confirma o pedido e o pagamento na conversa."). Pix, cartão e dinheiro são só a escolha que vai escrita na mensagem.

Exemplo funcionando: `exemplo/index.html` (cardápio + sacola + kit de até 3).

## Regras, e por quê

1. **Dinheiro em centavos inteiros.** `0.1 + 0.2` não é `0.3`; some `centavos` e formate só na saída com `toLocaleString("pt-BR",{style:"currency",currency:"BRL"})` (trocando o U+00A0 por espaço na mensagem).
2. **Sacola no aparelho, com cuidado:**
   - `localStorage` sempre dentro de `try/catch` (navegação privada e cota cheia lançam erro).
   - Chave com versão (`sacola:{negocio}:v1`): mude a versão quando a estrutura do cardápio mudar.
   - Guarde `{ em: Date.now(), itens: {id: qtd} }` e descarte depois de 24 h (preço e estoque mudam).
   - Ao carregar, **revalide contra o cardápio atual**: ignore ids que não existem mais e use o preço atual, nunca o salvo.
   - Escute o evento `storage` para outra aba acompanhar sem recarregar.
3. **Quantidade acessível:** botões de 44px com `aria-label` com o nome ("Tirar um Bolo", "Pôr mais um Bolo"), `aria-live` anunciando a mudança, e o foco devolvido ao controle equivalente depois de redesenhar (senão o teclado "cai" para o topo).
4. **A sacola vazia ensina o próximo passo** ("Toque em Pôr na sacola…") em vez de ficar em branco.
5. **Gaveta com `<dialog>` + `showModal()`**: foco preso, Esc e fundo inerte nativos; `width:min(440px,100%)` (tela cheia no celular), toque fora fecha, foco volta ao botão que abriu.
6. **Botão da sacola que não esconde conteúdo**: no celular, barra inferior com contador e total e `padding-bottom` reservado no `body`; no computador, pílula no canto (há margem livre). Aparece com mola só quando há item.
7. **Validação antes de abrir o WhatsApp:** entrega sem endereço não sai; o erro aparece embaixo do campo, com `aria-invalid` e foco nele. Campos que só valem em um caso (endereço, troco) aparecem só nesse caso.
8. **A mensagem é a nota do pedido.** Formato em `referencias/formato-do-pedido.md`. Uma linha por item com subtotal, totais com o total em `*negrito*`, entrega/retirada, pagamento, observação, assinatura de origem. Mensagens acima de ~1.500 caracteres podem ser cortadas: resuma se a sacola for enorme.
9. **O `href` do botão final está sempre pronto** (atualizado a cada `input`), como na skill `whatsapp-contextual`.

## Modo "monte seu pacote" (ou kit, combo, plano)

Mesma ideia, para serviços ou presentes com limite de escolhas:

- Checkboxes reais estilizados, limite de N: ao atingir, os outros ficam `disabled` e o status diz "3 de 3 · limite atingido".
- Soma ao vivo com "a partir de" quando o valor final depende de avaliação, e `aria-live` no total.
- Mensagem com a lista e o total: "Montei este pacote: • A • B • C. Total a partir de *R$ X*. Pode confirmar o valor e um horário?"
- Para recipientes que enchem conforme a escolha (potes, copos, galões em SVG com `clipPath` + `scaleY`), mantenha a mesma lógica de estado; o visual é só uma camada.
- Em imóveis, o mesmo motor vira **lista de visitas**: favoritar imóveis e mandar "Dá para visitar todos no mesmo dia?".

Nichos regulados que não podem mostrar preço: monte o pacote sem valores e peça avaliação na mensagem.

## Checagem antes de entregar

- Somar 2 + 1 + 1 itens dá o total certo em centavos, com e sem taxa de entrega.
- Recarregar e abrir outra aba mantém a sacola; a outra aba atualiza sozinha.
- Entrega sem endereço não abre o WhatsApp e mostra o erro no campo.
- A mensagem decodificada (`new URL(href).searchParams.get("text")`) traz tudo que foi escolhido.
- Em 390px: sem rolagem lateral, a barra não cobre o fim da página, a gaveta ocupa a tela; Esc fecha e devolve o foco.
- Nenhuma tela, botão ou texto sugere pagamento online.
