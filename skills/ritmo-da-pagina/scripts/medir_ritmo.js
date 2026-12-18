#!/usr/bin/env node
/*
 * medir_ritmo.js — mede o ritmo de uma página: abertura, cenas presas e distância até preço/contato.
 *
 * Uso:
 *   node medir_ritmo.js caminho/index.html
 *   node medir_ritmo.js https://site.com.br --contato "#contato,#precos" --abertura ".intro" --saida ritmo
 *
 * Mede no celular (390x844) e no computador (1440x900):
 *   - abertura: quanto tempo a camada de tela cheia fica na frente sem interação (meta: <= 3 s),
 *     se tem botão "Pular" visível e alcançável por teclado (fora de aria-hidden),
 *     se Esc pula, e se volta a aparecer ao recarregar (deveria ser só na 1ª visita da sessão)
 *   - mapa das seções: posição e altura em telas, e quais são cenas presas (sticky em bloco > 1,5 tela)
 *   - quantas cenas presas e quantas telas vêm antes do primeiro preço/contato (meta: <= 3-4 cenas e ~6-8 telas)
 *   - CTA visível na primeira tela e atalho para o contato no menu
 * Gera RELATORIO-RITMO.md. Sai com código 1 se algum limite for estourado.
 */
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const args = process.argv.slice(2);
if (!args.length || args.includes('--help')) { console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]); process.exit(0); }
const opt = (n, p) => { const i = args.indexOf(n); return i >= 0 && args[i + 1] ? args[i + 1] : p; };
const valores = new Set(['--contato', '--abertura', '--saida', '--limite-abertura'].map((o) => opt(o, null)).filter(Boolean));
const alvo = args.find((a) => !a.startsWith('--') && !valores.has(a));
const url = fs.existsSync(alvo) ? 'file://' + path.resolve(alvo) : alvo;
const SEL_CONTATO = opt('--contato', '#contato, #precos, #preco, #planos, #orcamento, #agendar, [id*="contato"], [id*="preco"], [id*="plano"]');
const SEL_ABERTURA = opt('--abertura', '');
const LIMITE_ABERTURA = Number(opt('--limite-abertura', 3.5));
const SAIDA = path.resolve(opt('--saida', 'ritmo-saida'));
fs.mkdirSync(SAIDA, { recursive: true });

// camada de abertura: seletor dado ou qualquer fixed de tela cheia visível
const achaAbertura = (sel) => {
  const vis = (el) => { const cs = getComputedStyle(el); const r = el.getBoundingClientRect(); return cs.display !== 'none' && cs.visibility !== 'hidden' && Number(cs.opacity) > 0.1 && r.width > 0 && r.height > 0; };
  if (sel) { const el = document.querySelector(sel); return el && vis(el) ? (el.id ? '#' + el.id : el.tagName.toLowerCase() + '.' + el.className) : null; }
  const el = [...document.querySelectorAll('body *')].find((e) => {
    const r = e.getBoundingClientRect();
    return getComputedStyle(e).position === 'fixed' && r.width >= innerWidth * .95 && r.height >= innerHeight * .95 && vis(e);
  });
  return el ? el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/)[0] : '') : null;
};

async function medirAbertura(browser, tela) {
  const ctx = await browser.newContext(tela.ctx);
  const page = await ctx.newPage();
  const t0 = Date.now();
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 });
  let camada = null, fim = null;
  while (Date.now() - t0 < 15000) {
    const c = await page.evaluate(achaAbertura, SEL_ABERTURA).catch(() => null);
    if (c) camada = camada || c;
    if (!c && (camada || Date.now() - t0 > 1500)) { fim = Date.now(); break; }
    await page.waitForTimeout(100);
  }
  const duracao = camada ? ((fim || Date.now()) - t0) / 1000 : 0;
  const res = { camada, duracao, semFim: camada && !fim };
  if (camada) {
    // pular: botão, teclado, Esc, segunda visita
    await page.reload({ waitUntil: 'domcontentloaded' });
    await page.evaluate(() => { try { sessionStorage.clear(); } catch (e) {} });
    await page.reload({ waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(300);
    res.botao = await page.evaluate(() => {
      const b = [...document.querySelectorAll('button, a, [role=button]')].find((x) => /pular|skip|entrar/i.test(x.textContent + ' ' + (x.getAttribute('aria-label') || '')));
      if (!b) return null;
      const cs = getComputedStyle(b), r = b.getBoundingClientRect();
      return { texto: b.textContent.trim().slice(0, 30), visivel: cs.display !== 'none' && cs.visibility !== 'hidden' && Number(cs.opacity) > 0.1 && r.width > 0, escondidoLeitor: !!b.closest('[aria-hidden="true"]'), tamanho: `${Math.round(r.width)}×${Math.round(r.height)}` };
    });
    let alcancou = false;
    for (let i = 0; i < 8 && res.botao; i++) {
      await page.keyboard.press('Tab');
      alcancou = await page.evaluate(() => /pular|skip|entrar/i.test((document.activeElement && (document.activeElement.textContent + ' ' + (document.activeElement.getAttribute('aria-label') || ''))) || ''));
      if (alcancou) break;
    }
    res.teclado = alcancou;
    await page.reload({ waitUntil: 'domcontentloaded' });
    await page.evaluate(() => { try { sessionStorage.clear(); } catch (e) {} });
    await page.reload({ waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(300);
    await page.keyboard.press('Escape');
    await page.waitForTimeout(700);
    res.esc = !(await page.evaluate(achaAbertura, SEL_ABERTURA));
    // segunda visita na mesma sessão
    await page.waitForTimeout(Math.min(15000, duracao * 1000 + 500));
    await page.reload({ waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(400);
    res.repete = !!(await page.evaluate(achaAbertura, SEL_ABERTURA));
  }
  await ctx.close();
  return res;
}

async function medirMapa(browser, tela) {
  const ctx = await browser.newContext(tela.ctx);
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'load', timeout: 45000 });
  await page.waitForTimeout(800);
  await page.keyboard.press('Escape').catch(() => {});
  await page.waitForTimeout(800);
  const print = path.join(SAIDA, `${tela.nome}-primeira-tela.png`);
  await page.screenshot({ path: print });
  const r = await page.evaluate((selContato) => {
    const vh = innerHeight, y0 = scrollY;
    const desc = (el) => {
      const h = el.querySelector('h1, h2, h3');
      return el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (h ? ` "${h.textContent.trim().replace(/\s+/g, ' ').slice(0, 40)}"` : '');
    };
    const raiz = document.querySelector('main') || document.body;
    let blocos = [...raiz.children].filter((el) => !['SCRIPT', 'STYLE', 'LINK', 'NOSCRIPT', 'TEMPLATE'].includes(el.tagName) && getComputedStyle(el).position !== 'fixed' && el.getBoundingClientRect().height > 40);
    if (raiz !== document.body) blocos = [...document.body.children].filter((el) => el !== raiz && /HEADER|FOOTER|SECTION/.test(el.tagName) && getComputedStyle(el).position !== 'fixed').concat(blocos);
    const cenas = new Set();
    for (const el of document.querySelectorAll('body *')) {
      if (getComputedStyle(el).position !== 'sticky') continue;
      const pai = el.parentElement;
      if (pai && pai.getBoundingClientRect().height > vh * 1.5) cenas.add(pai);
    }
    const mapa = blocos.map((el) => {
      const r = el.getBoundingClientRect();
      const presa = [...cenas].some((c) => c === el || el.contains(c));
      return { nome: desc(el), topo: +((r.top + y0) / vh).toFixed(1), altura: +(r.height / vh).toFixed(1), presa };
    }).sort((a, b) => a.topo - b.topo);
    const contatoEl = [...document.querySelectorAll(selContato)].filter((el) => getComputedStyle(el).position !== 'fixed').sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top)[0];
    const topoContato = contatoEl ? (contatoEl.getBoundingClientRect().top + y0) / vh : null;
    const cenasAntes = [...cenas].filter((c) => topoContato === null || (c.getBoundingClientRect().top + y0) / vh < topoContato).length;
    const telasPresasAntes = [...cenas].filter((c) => topoContato === null || (c.getBoundingClientRect().top + y0) / vh < topoContato).reduce((s, c) => s + c.getBoundingClientRect().height / vh, 0);
    const ctaPrimeira = [...document.querySelectorAll('a[href*="wa.me"], a[href*="whatsapp"], a[data-wa], a[href^="tel:"], a[href^="#contato"], button, a.btn, [class*="cta"]')].some((el) => {
      const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
      return r.top >= 0 && r.bottom <= vh && r.width > 0 && cs.visibility !== 'hidden' && Number(cs.opacity) > .1 && cs.position !== 'fixed' && /whats|agend|or[cç]a|contato|reserv|pedir|pe[cç]a|marcar|visita|fale|ligar|comprar|ver /i.test(el.textContent + ' ' + (el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('href') || ''));
    });
    const atalhoMenu = !!document.querySelector('nav a[href^="#contato"], nav a[href^="#preco"], nav a[href^="#plano"], header a[href^="#contato"], nav a[href*="wa.me"], header a[href*="wa.me"]');
    return { mapa, totalTelas: +(document.documentElement.scrollHeight / vh).toFixed(1), contato: contatoEl ? desc(contatoEl) : null, topoContato: topoContato === null ? null : +topoContato.toFixed(1), cenasTotal: cenas.size, cenasAntes, telasPresasAntes: +telasPresasAntes.toFixed(1), ctaPrimeira, atalhoMenu };
  }, SEL_CONTATO);
  await ctx.close();
  return { ...r, print };
}

(async () => {
  const TELAS = [
    { nome: 'celular', ctx: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } },
    { nome: 'computador', ctx: { viewport: { width: 1440, height: 900 } } },
  ];
  const browser = await chromium.launch();
  const L = ['# Ritmo da página', '', `Alvo: ${url}`, ''];
  const falhas = [], avisos = [];
  for (const t of TELAS) {
    const ab = await medirAbertura(browser, t);
    const m = await medirMapa(browser, t);
    L.push(`## ${t.nome}`, '');
    if (ab.camada) {
      L.push(`- abertura \`${ab.camada}\`: ${ab.semFim ? 'não saiu sozinha em 15 s' : ab.duracao.toFixed(1) + ' s'} sem interação`);
      L.push(`- botão de pular: ${ab.botao ? `"${ab.botao.texto}" ${ab.botao.tamanho}${ab.botao.visivel ? '' : ' (invisível)'}${ab.botao.escondidoLeitor ? ' DENTRO de aria-hidden' : ''}` : 'não encontrado'} · teclado alcança: ${ab.teclado ? 'sim' : 'não'} · Esc pula: ${ab.esc ? 'sim' : 'não'} · repete ao recarregar: ${ab.repete ? 'sim' : 'não'}`);
      if (ab.semFim || ab.duracao > LIMITE_ABERTURA) falhas.push(`${t.nome}: abertura de ${ab.semFim ? '15+' : ab.duracao.toFixed(1)} s (meta ≤ 3 s)`);
      if (!ab.botao || !ab.botao.visivel) falhas.push(`${t.nome}: abertura sem botão "Pular" visível`);
      else if (ab.botao.escondidoLeitor) falhas.push(`${t.nome}: botão "Pular" dentro de aria-hidden (leitor de tela não vê, teclado alcança)`);
      if (ab.botao && !ab.teclado) avisos.push(`${t.nome}: o Tab não chega no botão "Pular" nas primeiras 8 teclas`);
      if (!ab.esc) avisos.push(`${t.nome}: Esc não pula a abertura`);
      if (ab.repete) avisos.push(`${t.nome}: a abertura volta ao recarregar (mostre só na 1ª visita: sessionStorage)`);
    } else L.push('- sem abertura de tela cheia');
    L.push(`- página: ${m.totalTelas} telas · cenas presas: ${m.cenasTotal} (${m.cenasAntes} antes do contato, somando ${m.telasPresasAntes} telas)`);
    L.push(`- primeiro preço/contato: ${m.contato ? `${m.contato} na tela ${m.topoContato}` : 'NÃO ENCONTRADO (use --contato "seletor")'}`);
    L.push(`- CTA na primeira tela: ${m.ctaPrimeira ? 'sim' : 'não'} · atalho para contato no menu: ${m.atalhoMenu ? 'sim' : 'não'}`);
    L.push(`- print: \`${path.relative(process.cwd(), m.print)}\``, '', 'Mapa (tela onde começa · altura em telas):');
    m.mapa.forEach((s) => L.push(`  - ${String(s.topo).padStart(5)} · ${String(s.altura).padStart(4)}  ${s.nome}${s.presa ? '  ← CENA PRESA' : ''}`));
    L.push('');
    if (m.cenasAntes > 4) falhas.push(`${t.nome}: ${m.cenasAntes} cenas presas antes do preço/contato (meta ≤ 3–4)`);
    else if (m.cenasAntes === 4) avisos.push(`${t.nome}: 4 cenas presas antes do contato (no limite)`);
    if (m.topoContato !== null && m.topoContato > 12) falhas.push(`${t.nome}: preço/contato só na tela ${m.topoContato} (meta ~6–8)`);
    else if (m.topoContato !== null && m.topoContato > 8) avisos.push(`${t.nome}: preço/contato na tela ${m.topoContato} (meta ~6–8)`);
    if (m.topoContato === null) avisos.push(`${t.nome}: não achei a seção de preço/contato`);
    if (!m.ctaPrimeira) avisos.push(`${t.nome}: nenhum CTA de contato visível na primeira tela`);
    if (!m.atalhoMenu) avisos.push(`${t.nome}: menu sem atalho para contato/preço`);
  }
  await browser.close();
  L.push('## Resultado', '', ...(falhas.length ? falhas.map((f) => '- FALHA ' + f) : ['- nenhuma falha']), ...avisos.map((a) => '- aviso ' + a), '', `**${falhas.length ? 'REPROVADO' : 'APROVADO'}**`);
  fs.writeFileSync(path.join(SAIDA, 'RELATORIO-RITMO.md'), L.join('\n') + '\n');
  console.log(L.join('\n'));
  process.exit(falhas.length ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
