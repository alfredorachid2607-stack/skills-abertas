---
name: dados-do-cliente
description: Separa todo o conteúdo do cliente de um site de negócio local (nome, WhatsApp, endereço, horários, serviços, preços, fotos, registro profissional, textos de interface) num único dados.js ou JSON, com uma faixa visível "dados de exemplo" até o cliente preencher, registro "a preencher" em vez de número inventado e nenhum WhatsApp falso (tipo 5500000000000) em produção. Traz o modelo do dados.js, o código que o motor usa (linkWa, provisorio, data-campo) e um script que confere os dados antes de mostrar ou publicar. Use sempre que for montar um site para um cliente, trocar os dados de um modelo, preparar uma demonstração para vender, "colocar o telefone/endereço do cliente", configurar o botão de WhatsApp, ou antes de publicar, mesmo que a pessoa não fale em "dados.js".
license: MIT
---

# dados-do-cliente

O motor de um site de nicho só é reaproveitável se nenhum dado do cliente estiver espalhado pelo HTML e pelo JS. E um site de demonstração só é honesto se ficar claro que os dados são de exemplo: o visitante não pode ligar para um número inventado, ler um "CRO 00000" como se fosse real ou acreditar num depoimento que ninguém deu. Esta skill põe tudo do cliente num lugar só e faz o site mostrar, sozinho, o que ainda é exemplo.

## O padrão

1. **Um arquivo, `dados.js`** (ou `dados.json`), com `window.DADOS = {...}`: negócio, contato, endereço, horários, registro, regras do conselho, serviços, fotos, depoimentos e **todos os textos de interface** (`rotulos`). Modelo comentado: `referencias/modelo-dados.js`.
2. **Três estados para um campo**:
   - valor real;
   - `"TROCAR: texto de exemplo"`: aparece no site, marcado como exemplo;
   - `""` (vazio): o bloco some, ou vira "a preencher" no caso do registro.
3. **`exemplo: true` no topo** liga a faixa "Site de demonstração · dados de exemplo". Só vira `false` depois de o cliente conferir tudo. A faixa aparece uma vez, no topo, sem cobrir nada.
4. **WhatsApp**: só dígitos com 55 + DDD + número. Sem número válido, o link vai para `https://api.whatsapp.com/send?text=...` (a pessoa escolhe o contato), **nunca** para um número falso como `5500000000000`, que manda a mensagem para ninguém ou para um desconhecido.
5. **Registro profissional**: vazio até o cliente informar, e o motor mostra "CRECI a preencher" com a função `provisorio()`. Número inventado nunca (skill `conformidade-por-nicho`).
6. **Depoimentos**: só reais e autorizados. Em demonstração, a lista fica vazia e a seção some.
7. **Regras do conselho como dados** (`regras.mostrarPreco`, `regras.depoimentos`, `regras.antesDepois`): o motor obedece, sem `if` de nicho no código.

O código pronto que o motor usa (`pendente`, `provisorio`, `numeroWhats`, `linkWa`, `data-campo`, `data-wa`, faixa de exemplo e CSS) está em `referencias/uso-no-motor.md`.

## Fluxo

1. Copie `referencias/modelo-dados.js` para a pasta do site como `dados.js` e carregue-o antes do `app.js` (`<script src="dados.js"></script>`).
2. Preencha com o que o cliente já deu; o resto fica `TROCAR:` ou vazio. Não invente: telefone, endereço, CNPJ, registro e depoimentos vêm do cliente.
3. No HTML, troque textos fixos por `data-campo="negocio.nome"` e links de WhatsApp por `data-wa="mensagem do contexto"`. Se o motor ainda tiver texto de negócio, mova para `rotulos`.
4. Rode a checagem:
   ```bash
   node scripts/checar_dados.js site/dados.js                  # demonstração
   node scripts/checar_dados.js site/dados.js --producao       # antes de publicar
   node scripts/checar_dados.js dados.json --site site --relatorio dados.md
   ```
   - **Sempre falha**: WhatsApp/telefone falso ou mal formado, registro inventado, foto citada que não existe, preço com `mostrarPreco: false`, depoimentos com `depoimentos: false`, e-mail inválido.
   - **Aviso na demonstração, falha com `--producao`**: campos `TROCAR`, WhatsApp vazio, registro vazio, itens marcados `exemplo`, faixa de exemplo ligada.

   O script executa o `dados.js` numa caixa isolada do Node (sem rede, sem dependências) e também entende `const CONFIG = {...}` e outros nomes soltos de moldes antigos.
5. Ao entregar a demonstração, diga ao usuário a lista do que o cliente precisa mandar: a seção "Avisos" do relatório já é essa lista.

## Antes de publicar

- `exemplo: false`, nenhum `TROCAR`, WhatsApp e registro reais, fotos do cliente (ou "Imagens ilustrativas" visível).
- Rode também a skill `qa-site-artefato` (ela confere no navegador os links de WhatsApp e telefone).
