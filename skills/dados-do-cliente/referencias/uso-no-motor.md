# Como o motor usa o dados.js

Código pronto para o `app.js`. Ele nunca escreve um texto de negócio: só lê `window.DADOS`.

## Funções base

```js
const D = window.DADOS;

// Campo ainda sem valor real?
function pendente(v) {
  if (v === undefined || v === null) return true;
  const s = String(v).trim();
  return s === '' || /^TROCAR/i.test(s);
}

// Lê "contato.whatsapp" de dentro do objeto
const ler = (caminho) => caminho.split('.').reduce((o, k) => (o == null ? o : o[k]), D);

// Registro profissional: nunca mostra número inventado
function provisorio(reg) {
  const n = String(reg.numero || '').replace(/\D/g, '');
  const falso = !n || /^0+$/.test(n) || /^(\d)\1+$/.test(n);
  return falso ? `${reg.sigla} a preencher` : `${reg.sigla} ${reg.numero}`;
}

// WhatsApp: número válido do Brasil (55 + DDD + 8 ou 9 dígitos) ou nada
function numeroWhats() {
  const n = String(D.contato.whatsapp || '').replace(/\D/g, '');
  const ok = /^55[1-9]{2}9?\d{8}$/.test(n) && !/(\d)\1{6,}/.test(n);
  return ok ? n : '';
}

// Link com a mensagem do contexto. Sem número: a pessoa escolhe o contato
// (nunca um número falso como 5500000000000).
function linkWa(mensagem) {
  const texto = encodeURIComponent(`${D.contato.saudacao} ${mensagem || D.rotulos.fimMensagem}`.trim());
  const n = numeroWhats();
  return n ? `https://wa.me/${n}?text=${texto}` : `https://api.whatsapp.com/send?text=${texto}`;
}
```

## Ligar o HTML aos dados

```html
<h1 data-campo="negocio.nome"></h1>
<a data-wa="quero agendar uma visita">Agendar visita</a>
<p class="registro" data-registro></p>
```

```js
document.querySelectorAll('[data-campo]').forEach((el) => {
  const v = ler(el.dataset.campo);
  if (pendente(v)) {
    el.textContent = String(v || '').replace(/^TROCAR:\s*/i, '');   // mostra o texto de exemplo…
    el.classList.add('campo-exemplo');                             // …marcado como exemplo
  } else el.textContent = v;
});
document.querySelectorAll('[data-wa]').forEach((a) => {
  a.href = linkWa(a.dataset.wa);
  a.target = '_blank';
  a.rel = 'noopener';
});
document.querySelectorAll('[data-registro]').forEach((el) => { el.textContent = provisorio(D.registro); });

// Blocos opcionais somem quando vazios
if (!D.depoimentos.length || !D.regras.depoimentos) document.getElementById('prova')?.remove();
if (!D.regras.mostrarPreco) document.querySelectorAll('[data-preco]').forEach((el) => el.remove());
```

## Faixa "dados de exemplo"

Visível, discreta, uma vez só (não em cada card). Some sozinha quando `exemplo: false` e nada estiver pendente.

```js
const algumPendente = JSON.stringify(D).includes('"TROCAR');
if (D.exemplo || algumPendente) {
  const faixa = document.createElement('div');
  faixa.className = 'faixa-exemplo';
  faixa.setAttribute('role', 'note');
  faixa.textContent = D.rotulos.faixaExemplo || 'Site de demonstração · dados de exemplo';
  document.body.prepend(faixa);
}
```

```css
.faixa-exemplo{ position:relative; z-index:30; padding:6px 16px; text-align:center;
  font:500 12px/1.4 var(--f-display); letter-spacing:.12em; text-transform:uppercase;
  background:var(--metal-creme); color:var(--texto) }
.campo-exemplo{ text-decoration: underline dotted var(--acento-texto); text-underline-offset:.2em }
```

Não use `position: fixed` na faixa (ela não deve cobrir o hero nem os botões flutuantes).

## Avisos de "ilustrativo"

- `fotos.ilustrativas: true` → uma linha "Imagens ilustrativas" no rodapé ou sob a galeria.
- Conversa de exemplo, simulação e preço de referência: o rótulo fica junto do próprio bloco ("Conversa ilustrativa", "Simulação: valores estimados").
