---
name: ritmo-da-pagina
description: Controla o ritmo de sites imersivos de negócio local - abertura (intro) de no máximo ~3 s, pulável por botão, Esc, toque e link, mostrada só na primeira visita e nunca com botão focável escondido do leitor de tela; no máximo 3 a 4 cenas presas de rolagem (sticky/scroll animado) antes do preço ou do contato; e a ordem de seções que converte para cada tipo de nicho. Traz um script Playwright que mede a abertura, mapeia as seções em telas e conta as cenas presas antes do contato. Use sempre que a pessoa disser que o site "demora para chegar no contato", "tem muita rolagem", "a intro é longa", quiser montar a estrutura/ordem das seções de uma landing page ou site, planejar cenas de scroll, ou revisar conversão de um site com muita animação.
license: MIT
---

# ritmo-da-pagina

Site imersivo vende porque encanta, e perde a venda quando o encanto fica no caminho. O padrão que dá errado é conhecido: uma abertura de 11 segundos que só sai se a pessoa rolar, depois quatro cenas presas de 300vh, e o preço, o endereço e o WhatsApp lá pela 14ª tela. No celular, isso é um minuto de polegar antes de saber se o lugar atende no sábado. Esta skill põe um orçamento no encanto.

## Os limites

1. **Abertura de no máximo ~3 s** sem interação, contando tudo (inclusive esperar imagens: ponha teto). Só na 1ª visita da sessão (`sessionStorage`), pulada em movimento reduzido e quando a pessoa chega por um link com `#`.
2. **Sempre pulável**: botão "Pular" visível, com 44px, alcançável pelo Tab, **fora** de `aria-hidden` (um botão focável dentro de `aria-hidden="true"` é alcançado pelo teclado e não é anunciado pelo leitor de tela); Esc, roda e toque também pulam.
3. **No máximo 3 a 4 cenas presas antes do preço/contato**, somando ~6–8 telas no celular. O resto do encanto vai depois do contato.
4. **Preço ou contato até a ~6ª–8ª tela** no celular. Mais de 12 telas é reprovação.
5. **CTA de contato na primeira tela** e atalho "Contato" no menu.
6. **Cada cena presa termina com um CTA** do contexto.

## Ordem das seções

Depende do tipo de nicho: urgente/confiança (oficina, advocacia) põe serviços e contato logo no começo; serviço agendado (salão, clínica) põe a ferramenta de uso e os preços cedo; desejo (perfumaria, imobiliária de alto padrão) aceita abertura e mais cenas; pedido rápido (delivery) põe o cardápio com sacola logo depois do hero. As quatro ordens completas estão em `referencias/ordem-por-nicho.md`. Leia antes de montar a estrutura de um site novo.

## Abertura curta

Código completo (decisão no `<head>`, botão fora do `aria-hidden`, Esc/roda/toque, `sessionStorage`, teto de espera, remover do DOM ao fim): `referencias/abertura-curta.md`. Ele combina com as skills de abertura (voo, objeto que se monta): elas fazem o visual, esta impõe o tempo e a saída.

## Medir

```bash
node scripts/medir_ritmo.js caminho/index.html
node scripts/medir_ritmo.js https://site.com.br --contato "#contato,#precos" --abertura ".intro" --saida ritmo
```

No celular e no computador, o script:

- cronometra a abertura sem interação (detecta sozinho a camada fixa de tela cheia ou usa `--abertura`), procura o botão de pular (visível? dentro de `aria-hidden`? o Tab chega?), testa o Esc e recarrega para ver se ela repete na mesma sessão;
- desenha o **mapa das seções** (em que tela cada uma começa e quantas telas ocupa) marcando as cenas presas (`sticky` dentro de bloco com mais de 1,5 tela);
- conta cenas presas e telas até o primeiro preço/contato (seletores padrão `#contato`, `#precos`, `#planos`… ou `--contato`);
- confere CTA na primeira tela e atalho no menu; salva o print da primeira tela.

Reprova (código 1) com abertura > 3,5 s (`--limite-abertura` muda), abertura sem botão de pular visível, botão dentro de `aria-hidden`, mais de 4 cenas presas antes do contato ou contato depois da 12ª tela. O resto vira aviso. Requer Node + Playwright com Chromium.

## Como consertar um site que estourou

- Junte cenas parecidas (duas cenas de "método" viram uma).
- Encurte a cena: 300vh → 180–220vh costuma bastar se a animação tem tempo próprio (a rolagem só dispara, a animação corre sozinha).
- Mova cenas para depois do contato.
- Troque cena presa por bloco comum com entrada simples quando ela só mostra texto.
- Abertura: corte para ≤ 3 s, ou transforme em hero animado (sem camada na frente).
