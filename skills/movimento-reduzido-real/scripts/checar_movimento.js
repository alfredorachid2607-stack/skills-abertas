#!/usr/bin/env node
/*
 * checar_movimento.js — confere se o site tem uma versão parada COMPLETA com prefers-reduced-motion.
 *
 * Uso:
 *   node checar_movimento.js caminho/index.html
 *   node checar_movimento.js https://site.com.br --espera 2500 --saida mov-saida
 *
 * Abre o site duas vezes no celular (390x844): movimento normal e prefers-reduced-motion: reduce
 * (sem ?calmo na URL: tem que ligar pelo sistema). No modo reduzido, exige:
 *   - nenhuma animação CSS/WAAPI rodando (infinita ou > 50 ms) depois de carregar
 *   - nenhum laço de requestAnimationFrame com a página parada (canvas, partículas, rolagem suave)
 *   - nenhuma camada fixa de tela cheia (abertura) visível
 *   - nenhuma cena presa (position: sticky dentro de bloco com mais de 1,5 tela)
 *   - nenhum vídeo tocando sozinho; scroll-behavior diferente de smooth
 *   - depois de rolar até o fim, nenhum elemento ainda invisível esperando "entrada" (opacity 0 + transform)
 * Avisa se não houver botão visível para reduzir movimento.
 * Gera prints e um relatório .md. Sai com código 1 se a versão parada estiver incompleta.
 */
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const args = process.argv.slice(2);
if (!args.length || args.includes('--help')) { console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]); process.exit(0); }
const opt = (n, p) => { const i = args.indexOf(n); return i >= 0 && args[i + 1] ? args[i + 1] : p; };
const valores = new Set(['--espera', '--saida'].map((o) => opt(o, null)).filter(Boolean));
const alvo = args.find((a) => !a.startsWith('--') && !valores.has(a));
const ESPERA = Number(opt('--espera', 2000));
const SAIDA = path.resolve(opt('--saida', 'movimento-saida'));
const url = fs.existsSync(alvo) ? 'file://' + path.resolve(alvo) : alvo;
fs.mkdirSync(SAIDA, { recursive: true });

async function medir(browser, modo) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, reducedMotion: modo });
  await ctx.addInitScript(() => {
    window.__raf = 0;
    const orig = window.requestAnimationFrame.bind(window);
    window.requestAnimationFrame = (cb) => orig((t) => { window.__raf++; cb(t); });
  });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'load', timeout: 45000 });
  await page.waitForTimeout(ESPERA);
  const print1 = path.join(SAIDA, `${modo === 'reduce' ? 'reduzido' : 'normal'}-1-inicio.png`);
  await page.screenshot({ path: print1 });

  const inicio = await page.evaluate(async () => {
    const d = (el) => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/)[0] : '');
    const rodando = document.getAnimations().filter((a) => {
      if (a.playState !== 'running') return false;
      const t = a.effect && a.effect.getComputedTiming ? a.effect.getComputedTiming() : {};
      return t.iterations === Infinity || (t.duration || 0) > 50;
    }).map((a) => `${a.animationName || a.transitionProperty || 'WAAPI'} em ${a.effect && a.effect.target ? d(a.effect.target) : '?'}`);
    const r0 = window.__raf;
    await new Promise((ok) => setTimeout(ok, 2000));
    const rafSeg = (window.__raf - r0) / 2;
    const vis = (el) => { const cs = getComputedStyle(el); return cs.display !== 'none' && cs.visibility !== 'hidden' && Number(cs.opacity) > 0.1; };
    const telaCheia = [...document.querySelectorAll('body *')].filter((el) => {
      const r = el.getBoundingClientRect();
      return getComputedStyle(el).position === 'fixed' && r.width >= innerWidth * .95 && r.height >= innerHeight * .95 && vis(el);
    }).map(d);
    const cenas = [...document.querySelectorAll('body *')].filter((el) => {
      if (getComputedStyle(el).position !== 'sticky' || !vis(el)) return false;
      const pai = el.parentElement; return pai && pai.getBoundingClientRect().height > innerHeight * 1.5;
    }).map((el) => `${d(el)} (bloco de ${(el.parentElement.getBoundingClientRect().height / innerHeight).toFixed(1)} telas)`);
    const videos = [...document.querySelectorAll('video')].filter((v) => !v.paused).map(d);
    const suave = getComputedStyle(document.documentElement).scrollBehavior === 'smooth';
    const botao = [...document.querySelectorAll('button, [role=button], a, [role=switch]')].some((b) => /movimento|anima/i.test(b.textContent + ' ' + (b.getAttribute('aria-label') || '')) && vis(b));
    return { rodando, rafSeg, telaCheia, cenas, videos, suave, botao, classe: document.documentElement.className, telas: +(document.documentElement.scrollHeight / innerHeight).toFixed(1) };
  });

  // rola até o fim e procura elementos que ainda esperam a "entrada"
  const alt = await page.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y <= alt; y += 600) { await page.evaluate((yy) => window.scrollTo(0, yy), y); await page.waitForTimeout(60); }
  await page.waitForTimeout(500);
  const escondidos = await page.evaluate(() => [...document.querySelectorAll('body *')].filter((el) => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || el.closest('[aria-hidden="true"]')) return false;
    return Number(cs.opacity) < 0.05 && cs.transform !== 'none' && (el.textContent || '').trim().length > 0;
  }).slice(0, 10).map((el) => el.tagName.toLowerCase() + ' "' + el.textContent.trim().slice(0, 40) + '"'));
  await page.evaluate(() => window.scrollTo(0, 0));
  const print2 = path.join(SAIDA, `${modo === 'reduce' ? 'reduzido' : 'normal'}-2-topo.png`);
  await page.waitForTimeout(300);
  await page.screenshot({ path: print2 });
  await ctx.close();
  return { ...inicio, escondidos, prints: [print1, print2] };
}

(async () => {
  const browser = await chromium.launch();
  const normal = await medir(browser, 'no-preference');
  const red = await medir(browser, 'reduce');
  await browser.close();

  const falhas = [];
  const L = ['# Checagem de movimento reduzido', '', `Alvo: ${url}`, ''];
  const linha = (nome, n, r) => L.push(`- ${nome}: normal **${n}** · reduzido **${r}**`);
  linha('animações rodando', normal.rodando.length, red.rodando.length);
  linha('requestAnimationFrame/s com a página parada', normal.rafSeg.toFixed(0), red.rafSeg.toFixed(0));
  linha('camadas fixas de tela cheia', normal.telaCheia.length, red.telaCheia.length);
  linha('cenas presas (sticky em bloco > 1,5 tela)', normal.cenas.length, red.cenas.length);
  linha('vídeos tocando', normal.videos.length, red.videos.length);
  linha('altura da página (telas)', normal.telas, red.telas);
  linha('classe no <html>', `"${normal.classe}"`, `"${red.classe}"`);
  L.push('');
  if (red.rodando.length) falhas.push('animações ainda rodando: ' + red.rodando.slice(0, 8).join('; '));
  if (red.rafSeg > 5) falhas.push(`laço de requestAnimationFrame ativo (${red.rafSeg.toFixed(0)}/s): pare canvas/partículas/rolagem suave e desenhe um quadro estático`);
  if (red.telaCheia.length) falhas.push('camada de tela cheia visível (abertura não pulada?): ' + red.telaCheia.join(', '));
  if (red.cenas.length) falhas.push('cena presa ainda existe: ' + red.cenas.join('; ') + ' — vire lista/coluna');
  if (red.videos.length) falhas.push('vídeo tocando sozinho: ' + red.videos.join(', '));
  if (red.suave) falhas.push('scroll-behavior: smooth ainda ligado');
  if (red.escondidos.length) falhas.push('conteúdo que nunca aparece (opacity 0 + transform): ' + red.escondidos.join('; '));
  const avisos = [];
  if (!red.botao && !normal.botao) avisos.push('não achei botão visível "Reduzir movimento" (o sistema basta, mas o botão ajuda quem não sabe da configuração)');
  if (normal.telas - red.telas < 0.5 && normal.cenas.length) avisos.push('a página não encurtou no modo reduzido: as cenas presas viraram mesmo lista?');
  L.push('## Falhas no modo reduzido', '', ...(falhas.length ? falhas.map((f) => '- ' + f) : ['- nenhuma']), '');
  L.push('## Avisos', '', ...(avisos.length ? avisos.map((a) => '- ' + a) : ['- nenhum']), '');
  L.push('## Prints', '', ...[...normal.prints, ...red.prints].map((p) => '- `' + path.relative(process.cwd(), p) + '`'), '');
  L.push(`**Resultado: ${falhas.length ? 'REPROVADO' : 'APROVADO'}**`);
  fs.writeFileSync(path.join(SAIDA, 'RELATORIO-MOVIMENTO.md'), L.join('\n') + '\n');
  console.log(L.join('\n'));
  process.exit(falhas.length ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
