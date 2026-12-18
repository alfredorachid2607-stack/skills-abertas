#!/usr/bin/env node
/*
 * checar_dados.js — confere o dados.js (ou .json) do cliente antes de mostrar ou publicar.
 *
 * Uso:
 *   node checar_dados.js caminho/dados.js                 # demonstração: pendências viram aviso
 *   node checar_dados.js caminho/dados.js --producao      # publicação: pendências viram falha
 *   node checar_dados.js dados.json --site pasta-do-site --relatorio dados.md
 *
 * Aponta:
 *   - WhatsApp/telefone falso ou mal formado (5500000000000, dígitos repetidos, sem DDI 55/DDD) — sempre falha
 *   - registro profissional falso (zeros, 1234…) — sempre falha
 *   - campos "TROCAR", vazios essenciais, "exemplo: true" — aviso na demonstração, falha em produção
 *   - fotos citadas que não existem na pasta do site
 *   - preço preenchido com regras.mostrarPreco = false; depoimentos com regras.depoimentos = false
 *   - depoimentos enquanto o site ainda é exemplo (não podem parecer reais)
 *   - e-mail e horários mal formados
 * Roda o .js numa caixa isolada (vm do Node), sem rede e sem dependências. Sai com 1 se houver falha.
 */
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const args = process.argv.slice(2);
if (!args.length || args.includes('--help')) { console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]); process.exit(0); }
const opt = (n, p) => { const i = args.indexOf(n); return i >= 0 && args[i + 1] ? args[i + 1] : p; };
const valores = new Set(['--site', '--relatorio'].map((o) => opt(o, null)).filter(Boolean));
const arquivo = args.find((a) => !a.startsWith('--') && !valores.has(a));
const PRODUCAO = args.includes('--producao');
const SITE = path.resolve(opt('--site', path.dirname(arquivo)));

// ---------------------------------------------------------------- carregar
function carregar(arq) {
  const txt = fs.readFileSync(arq, 'utf8');
  if (arq.endsWith('.json')) return JSON.parse(txt);
  const caixa = { window: {}, console: { log() {}, warn() {}, error() {} } };
  caixa.self = caixa.window; caixa.globalThis = caixa.window;
  vm.createContext(caixa);
  const nomes = ['DADOS', 'CONFIG', 'NEGOCIO', 'CONTATO', 'SERVICOS', 'PLANOS', 'ROTULOS', 'REGRAS', 'DEPOIMENTOS', 'HORARIOS'];
  const coleta = `;({${nomes.map((n) => `${n}: typeof ${n} !== 'undefined' ? ${n} : undefined`).join(',')}})`;
  const soltos = vm.runInContext(txt + '\n' + coleta, caixa, { timeout: 2000 });
  const d = caixa.window.DADOS || soltos.DADOS || {};
  for (const n of nomes) if (n !== 'DADOS' && soltos[n] !== undefined && d[n.toLowerCase()] === undefined) d[n.toLowerCase()] = soltos[n];
  for (const [k, v] of Object.entries(caixa.window)) if (k !== 'DADOS' && d[k.toLowerCase()] === undefined && typeof v === 'object') d[k.toLowerCase()] = v;
  return d;
}

const falhas = [], avisos = [], infos = [];
const pend = (msg) => (PRODUCAO ? falhas : avisos).push(msg);
let D;
try { D = carregar(arquivo); } catch (e) { console.error('Não consegui ler o arquivo:', e.message); process.exit(2); }

// ---------------------------------------------------------------- varredura
function* andar(o, caminho = []) {
  if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) yield* andar(v, caminho.concat(k));
  else yield [caminho.join('.'), caminho[caminho.length - 1] || '', o];
}

function telefoneRuim(n) {
  if (/^0+$/.test(n.replace(/^55/, ''))) return 'só zeros';
  if (/(\d)\1{6,}/.test(n)) return 'dígitos repetidos';
  if (/0{6,}/.test(n)) return 'sequência de zeros';
  if (/123456789|987654321/.test(n)) return 'sequência';
  if (!/^55[1-9]{2}9?\d{8}$/.test(n)) return 'formato: use 55 + DDD + número (12 ou 13 dígitos, só números)';
  return '';
}

const EXT_IMG = /\.(webp|avif|png|jpe?g|gif|svg|mp4|webm)$/i;
let temTrocar = 0;
for (const [cam, chave, v] of andar(D)) {
  const k = chave.toLowerCase();
  if (typeof v === 'string' && /^\s*TROCAR/i.test(v)) { temTrocar++; pend(`campo de exemplo "${cam}": ${v.slice(0, 60)}`); }
  if (typeof v === 'string' && /lorem ipsum/i.test(v)) pend(`texto lorem ipsum em "${cam}"`);
  if (/^(whats(app)?\d*|wa|celular\d*|telefone\d*|fone\d*|tel)$/.test(k) && typeof v !== 'object') {
    const n = String(v ?? '').replace(/\D/g, '');
    if (!n) pend(/whats|^wa$/.test(k) ? `"${cam}" vazio (o link cai em api.whatsapp.com sem número; preencha antes de publicar)` : `"${cam}" vazio`);
    else {
      const r = telefoneRuim(n);
      const falso = r && !r.startsWith('formato');
      if (falso) falhas.push(`"${cam}" = ${v} → número falso (${r})`);
      else if (r && /whats|^wa$|celular/.test(k)) falhas.push(`"${cam}" = ${v} → WhatsApp mal formado (${r})`);
      else if (r) avisos.push(`"${cam}" = ${v} → ${r}`);
    }
  }
  if (/email/.test(k) && v && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(String(v))) falhas.push(`"${cam}" não parece e-mail: ${v}`);
  if (/^(abre|fecha|inicio|fim)$/.test(k) && v && !/^([01]\d|2[0-3]):[0-5]\d$/.test(String(v))) avisos.push(`"${cam}" = ${v}: use HH:MM`);
  if (typeof v === 'string' && EXT_IMG.test(v) && !/^(https?:)?\/\//.test(v)) {
    if (!fs.existsSync(path.join(SITE, v))) falhas.push(`foto citada em "${cam}" não existe: ${v}`);
  }
  if (k === 'exemplo' && v === true && cam !== 'exemplo') pend(`item marcado como exemplo: "${cam.replace(/\.exemplo$/, '')}"`);
}

// registro
const reg = D.registro || {};
const numReg = String(reg.numero ?? '').replace(/\D/g, '');
if (reg.sigla) {
  if (!numReg) pend(`registro ${reg.sigla} vazio → o site mostra "${reg.sigla} a preencher"`);
  else if (/^0+$/.test(numReg) || /^(\d)\1+$/.test(numReg) || /^1234/.test(numReg)) falhas.push(`registro ${reg.sigla} "${reg.numero}" parece inventado: deixe vazio até o cliente informar`);
}
for (const [cam, chave, v] of andar(D)) {
  if (/^(creci|cro|crm|crmv|crefito|crp|oab|crn|cref)$/i.test(chave) && v && /^[\s0.\-/A-Z]*0{3,}[\s0.\-/]*$/i.test(String(v))) falhas.push(`"${cam}" = ${v} → registro de exemplo à mostra`);
}

// regras do conselho x conteúdo
const regras = D.regras || {};
const listaServ = [].concat(D.servicos || [], D.planos || []);
if (regras.mostrarPreco === false) {
  for (const s of listaServ) if (s && (s.preco || s.valor) && String(s.preco || s.valor).replace(/\D/g, '') !== '' && Number(String(s.preco || s.valor).replace(/\D/g, '')) > 0) falhas.push(`"${s.nome || s.id}" tem preço, mas regras.mostrarPreco = false (conselho do nicho)`);
}
const deps = D.depoimentos || [];
if (regras.depoimentos === false && deps.length) falhas.push('há depoimentos, mas regras.depoimentos = false');
if (D.exemplo && deps.length) avisos.push(`${deps.length} depoimento(s) num site de exemplo: só use depoimentos reais e autorizados; em demonstração, deixe a lista vazia`);

// essenciais
const nome = D.negocio && D.negocio.nome;
if (!nome) pend('negocio.nome vazio');
if (D.exemplo === true) (PRODUCAO ? falhas : infos).push('exemplo: true → a faixa "dados de exemplo" está ligada' + (PRODUCAO ? ' (desligue só depois de o cliente conferir tudo)' : ''));
if (D.exemplo === undefined) avisos.push('falta o campo "exemplo" no topo do dados.js (controla a faixa "dados de exemplo")');

// ---------------------------------------------------------------- relatório
const L = [`# Checagem de dados do cliente${PRODUCAO ? ' (modo produção)' : ' (modo demonstração)'}`, '', `Arquivo: \`${arquivo}\` · pasta do site: \`${SITE}\` · campos TROCAR: ${temTrocar}`, ''];
const sec = (t, xs) => { L.push(`## ${t} (${xs.length})`); L.push(...(xs.length ? [...new Set(xs)].map((x) => '- ' + x) : ['- nenhum'])); L.push(''); };
sec('Falhas', falhas); sec('Avisos', avisos); sec('Informações', infos);
L.push(`**Resultado: ${falhas.length ? 'REPROVADO' : 'APROVADO'}**`);
const texto = L.join('\n');
console.log(texto);
const rel = opt('--relatorio', null);
if (rel) fs.writeFileSync(rel, texto + '\n');
process.exit(falhas.length ? 1 : 0);
