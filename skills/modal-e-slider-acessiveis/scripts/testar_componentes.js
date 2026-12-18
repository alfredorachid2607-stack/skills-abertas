#!/usr/bin/env node
/*
 * testar_componentes.js — testa por teclado (e arrasto) os modais e sliders de uma página.
 *
 * Uso:
 *   node testar_componentes.js caminho/index.html
 *   node testar_componentes.js index.html --abrir "#ver-servico,.card button" --saida comp
 *
 * Modais: acha os botões que abrem (aria-haspopup="dialog", aria-controls → diálogo, data-abre,
 * data-modal, ou --abrir), ativa cada um pelo TECLADO (Enter) e confere:
 *   - abriu um <dialog open> ou [role=dialog] com aria-modal="true" e nome acessível
 *   - o foco entrou no diálogo; 25 Tabs e 5 Shift+Tabs nunca saem dele (nem vão para o <body>)
 *   - Esc fecha, o foco volta para o botão que abriu e a página não pulou de lugar
 * Sliders ([role=slider] e input[type=range]):
 *   - focável, com nome acessível e aria-valuemin/max/now (role=slider)
 *   - setas mudam o valor (e aria-valuenow), Home/End vão aos limites
 *   - alvo de pelo menos 44px; arrastar com o ponteiro muda o valor; touch-action deixa a página rolar (pan-y)
 * Gera RELATORIO-COMPONENTES.md. Sai com código 1 se algo falhar.
 */
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const args = process.argv.slice(2);
if (!args.length || args.includes('--help')) { console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]); process.exit(0); }
const opt = (n, p) => { const i = args.indexOf(n); return i >= 0 && args[i + 1] ? args[i + 1] : p; };
const valores = new Set(['--abrir', '--saida'].map((o) => opt(o, null)).filter(Boolean));
const alvo = args.find((a) => !a.startsWith('--') && !valores.has(a));
const url = fs.existsSync(alvo) ? 'file://' + path.resolve(alvo) : alvo;
const ABRIR = opt('--abrir', '');
const SAIDA = path.resolve(opt('--saida', 'componentes-saida'));
fs.mkdirSync(SAIDA, { recursive: true });

const SEL_DIALOGO = 'dialog[open], [role=dialog], [role=alertdialog]';

async function dialogoAberto(page) {
  return page.evaluate((sel) => {
    const vis = (el) => { const cs = getComputedStyle(el); const r = el.getBoundingClientRect(); return cs.display !== 'none' && cs.visibility !== 'hidden' && Number(cs.opacity) > 0.05 && r.width > 0 && r.height > 0 && !el.hidden; };
    const d = [...document.querySelectorAll(sel)].find((el) => vis(el) && (el.tagName !== 'DIALOG' || el.open) && el.getAttribute('aria-hidden') !== 'true');
    if (!d) return null;
    const nome = d.getAttribute('aria-label') || (d.getAttribute('aria-labelledby') && document.getElementById(d.getAttribute('aria-labelledby'))?.textContent.trim()) || '';
    if (!d.id) d.id = '__dlg_teste';
    return { id: d.id, nativo: d.tagName === 'DIALOG' && d.matches(':modal'), ariaModal: d.getAttribute('aria-modal') === 'true', nome };
  }, SEL_DIALOGO);
}

const focoDentro = (page, id) => page.evaluate((i) => {
  const d = document.getElementById(i), a = document.activeElement;
  return { dentro: !!(d && a && d.contains(a) && a !== d) || (a === d && d.tabIndex >= 0), noBody: a === document.body || !a, onde: a ? a.tagName.toLowerCase() + (a.id ? '#' + a.id : '') + ` "${(a.textContent || a.getAttribute('aria-label') || '').trim().slice(0, 25)}"` : 'nada' };
}, id);

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage();
  const errosConsole = [];
  page.on('pageerror', (e) => errosConsole.push(String(e.message || e)));
  await page.goto(url, { waitUntil: 'load', timeout: 45000 });
  await page.waitForTimeout(800);
  await page.keyboard.press('Escape'); // abertura, se houver
  await page.waitForTimeout(500);

  const L = ['# Teste de modais e sliders', '', `Alvo: ${url}`, ''];
  const falhas = [], avisos = [];

  // ---------------- modais
  const abridores = await page.evaluate((extra) => {
    const sels = ['[aria-haspopup="dialog"]', '[data-abre]', '[data-modal]', '[data-abrir]'];
    const lista = new Set();
    for (const s of sels) document.querySelectorAll(s).forEach((e) => lista.add(e));
    document.querySelectorAll('[aria-controls]').forEach((e) => {
      const alvo = document.getElementById(e.getAttribute('aria-controls'));
      if (alvo && (alvo.tagName === 'DIALOG' || /dialog/.test(alvo.getAttribute('role') || ''))) lista.add(e);
    });
    if (extra) extra.split(',').forEach((s) => { try { document.querySelectorAll(s.trim()).forEach((e) => lista.add(e)); } catch (er) {} });
    return [...lista].slice(0, 6).map((e, i) => { e.setAttribute('data-teste-abre', String(i)); return { i, txt: (e.textContent || e.getAttribute('aria-label') || '').trim().slice(0, 40) }; });
  }, ABRIR);
  L.push(`## Modais (${abridores.length} botão(ões) que abrem)`, '');
  if (!abridores.length) L.push('- nenhum botão de abrir encontrado (marque com aria-haspopup="dialog" ou use --abrir)');
  for (const ab of abridores) {
    const sel = `[data-teste-abre="${ab.i}"]`;
    const prob = [];
    await page.locator(sel).scrollIntoViewIfNeeded();
    const y0 = await page.evaluate(() => scrollY);
    await page.focus(sel);
    await page.keyboard.press('Enter');
    await page.waitForTimeout(450);
    const d = await dialogoAberto(page);
    if (!d) { falhas.push(`"${ab.txt}": Enter no botão não abriu um diálogo visível`); L.push(`- "${ab.txt}": não abriu`); continue; }
    if (!d.nativo && !d.ariaModal) prob.push('sem <dialog> modal nem aria-modal="true"');
    if (!d.nome) prob.push('diálogo sem nome acessível (aria-labelledby → título)');
    const f0 = await focoDentro(page, d.id);
    if (!f0.dentro) prob.push(`o foco não entrou no diálogo (está em ${f0.onde})`);
    let saiu = '';
    // <dialog> modal nativo: o Chrome deixa o foco passar pela interface do navegador (activeElement = body)
    // entre um ciclo e outro; isso é aceito, porque o resto da página fica inerte.
    const escapou = (f) => !f.dentro && !(f.noBody && d.nativo);
    for (let i = 0; i < 25 && !saiu; i++) { await page.keyboard.press('Tab'); const f = await focoDentro(page, d.id); if (escapou(f)) saiu = f.noBody ? 'foi para o <body>' : `foi para ${f.onde}`; }
    for (let i = 0; i < 5 && !saiu; i++) { await page.keyboard.press('Shift+Tab'); const f = await focoDentro(page, d.id); if (escapou(f)) saiu = f.noBody ? 'foi para o <body> (Shift+Tab)' : `foi para ${f.onde} (Shift+Tab)`; }
    if (saiu) prob.push(`foco escapou do diálogo: ${saiu}`);
    await page.keyboard.press('Escape');
    await page.waitForTimeout(450);
    const aindaAberto = await dialogoAberto(page);
    if (aindaAberto) { prob.push('Esc não fechou'); await page.evaluate((id) => { const x = document.getElementById(id); if (x && x.close) x.close(); else if (x) x.hidden = true; }, aindaAberto.id); }
    else {
      const volta = await page.evaluate((s) => document.activeElement === document.querySelector(s), sel);
      if (!volta) prob.push('o foco não voltou para o botão que abriu');
      const y1 = await page.evaluate(() => scrollY);
      if (Math.abs(y1 - y0) > 4) prob.push(`a página pulou ${Math.round(y1 - y0)}px ao fechar (use focus({preventScroll:true}))`);
    }
    L.push(`- "${ab.txt}" → ${d.nativo ? '<dialog> nativo' : 'role=dialog'}${d.nome ? `, nome "${d.nome.slice(0, 30)}"` : ''}: ${prob.length ? prob.join('; ') : 'ok (foco entra, fica preso, Esc fecha, foco volta)'}`);
    prob.forEach((p) => falhas.push(`modal "${ab.txt}": ${p}`));
  }
  L.push('');

  // ---------------- sliders
  const sliders = await page.evaluate(() => [...document.querySelectorAll('[role=slider], input[type=range]')].slice(0, 6).map((e, i) => { e.setAttribute('data-teste-slider', String(i)); return { i, tipo: e.tagName === 'INPUT' ? 'range' : 'role=slider' }; }));
  L.push(`## Sliders (${sliders.length})`, '');
  const ler = (sel) => page.evaluate((s) => { const e = document.querySelector(s); return Number(e.tagName === 'INPUT' ? e.value : e.getAttribute('aria-valuenow')); }, sel);
  for (const s of sliders) {
    const sel = `[data-teste-slider="${s.i}"]`;
    const prob = [], av = [];
    const info = await page.evaluate((q) => {
      const e = document.querySelector(q);
      const nome = e.getAttribute('aria-label') || (e.getAttribute('aria-labelledby') && document.getElementById(e.getAttribute('aria-labelledby'))?.textContent) || (e.id && document.querySelector(`label[for="${e.id}"]`)?.textContent) || (e.closest('label')?.textContent) || '';
      const r = e.getBoundingClientRect();
      const filho = e.querySelector('*'); const rf = filho ? filho.getBoundingClientRect() : r;
      let ta = ''; for (let p = e; p && !ta; p = p.parentElement) { const t = getComputedStyle(p).touchAction; if (t && t !== 'auto') ta = t; }
      return { nome: nome.trim(), tab: e.tabIndex, min: e.getAttribute('aria-valuemin') ?? e.min, max: e.getAttribute('aria-valuemax') ?? e.max, now: e.getAttribute('aria-valuenow') ?? e.value, w: Math.max(r.width, rf.width), h: Math.max(r.height, rf.height), ta, texto: e.getAttribute('aria-valuetext') };
    }, sel);
    if (!info.nome) prob.push('sem nome acessível (aria-label/aria-labelledby/label)');
    if (info.tab < 0) prob.push('não é focável (tabindex="0")');
    if (s.tipo === 'role=slider' && (info.min == null || info.max == null || info.now == null)) prob.push('faltam aria-valuemin/max/now');
    if (s.tipo === 'role=slider' && info.ta && !/pan-y|none|manipulation/.test(info.ta)) av.push(`touch-action: ${info.ta}`);
    if (s.tipo === 'role=slider' && !info.ta) av.push('sem touch-action: pan-y no slider/área (no celular o arrasto pode brigar com a rolagem)');
    if (info.w < 44 || info.h < 44) prob.push(`alvo pequeno (${Math.round(info.w)}×${Math.round(info.h)}px; mínimo 44)`);
    await page.locator(sel).scrollIntoViewIfNeeded();
    await page.waitForTimeout(2200); // deixa terminar um eventual "aceno"
    await page.focus(sel);
    const v0 = await ler(sel);
    await page.keyboard.press('ArrowRight'); const v1 = await ler(sel);
    await page.keyboard.press('ArrowLeft'); await page.keyboard.press('ArrowLeft'); const v2 = await ler(sel);
    await page.keyboard.press('Home'); const vMin = await ler(sel);
    await page.keyboard.press('End'); const vMax = await ler(sel);
    if (!(v1 > v0)) prob.push('seta para a direita não aumentou o valor');
    if (!(v2 < v1)) prob.push('seta para a esquerda não diminuiu o valor');
    if (String(vMin) !== String(Number(info.min))) prob.push(`Home não foi ao mínimo (${vMin} ≠ ${info.min})`);
    if (String(vMax) !== String(Number(info.max))) prob.push(`End não foi ao máximo (${vMax} ≠ ${info.max})`);
    if (s.tipo === 'role=slider' && !info.texto) av.push('sem aria-valuetext (o leitor lê só o número; diga o que ele significa)');
    // arrasto com o ponteiro
    await page.keyboard.press('Home');
    const box = await page.locator(sel).boundingBox();
    if (box) {
      const area = await page.evaluate((q) => { const e = document.querySelector(q); const p = e.parentElement.getBoundingClientRect(); return { x: p.left, w: p.width, y: p.top + p.height / 2 }; }, sel);
      const antes = await ler(sel);
      await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
      await page.mouse.down();
      await page.mouse.move(area.x + area.w * 0.7, box.y + box.height / 2, { steps: 8 });
      await page.mouse.up();
      const depois = await ler(sel);
      if (depois === antes) av.push('arrastar com o mouse não mudou o valor (confira pointer events)');
    }
    L.push(`- ${s.tipo} "${info.nome.slice(0, 40)}" (${info.min}–${info.max}): ${prob.length ? prob.join('; ') : 'ok (teclado, Home/End, nome, 44px)'}${av.length ? ' · avisos: ' + av.join('; ') : ''}`);
    prob.forEach((p) => falhas.push(`slider "${info.nome.slice(0, 30)}": ${p}`));
    av.forEach((a) => avisos.push(`slider "${info.nome.slice(0, 30)}": ${a}`));
  }
  if (!sliders.length) L.push('- nenhum slider na página');
  L.push('');
  if (errosConsole.length) { L.push('## Erros de JS', '', ...errosConsole.map((e) => '- ' + e), ''); errosConsole.forEach((e) => falhas.push('erro de JS: ' + e)); }
  await page.screenshot({ path: path.join(SAIDA, 'pagina.png') });
  await browser.close();
  L.push('## Resultado', '', ...(falhas.length ? falhas.map((f) => '- FALHA ' + f) : ['- nenhuma falha']), ...avisos.map((a) => '- aviso ' + a), '', `**${falhas.length ? 'REPROVADO' : 'APROVADO'}**`);
  fs.writeFileSync(path.join(SAIDA, 'RELATORIO-COMPONENTES.md'), L.join('\n') + '\n');
  console.log(L.join('\n'));
  process.exit(falhas.length ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
