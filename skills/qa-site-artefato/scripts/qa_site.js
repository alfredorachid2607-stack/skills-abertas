#!/usr/bin/env node
/*
 * qa_site.js — QA de site estático no navegador (Playwright + Chromium), com relatório .md.
 *
 * Uso:
 *   node qa_site.js caminho/index.html
 *   node qa_site.js https://exemplo.com.br --saida qa-saida --espera 2000
 *   node qa_site.js index.html --sem-pular --sem-movimento --max-telas 12
 *
 * Abre em 390x844 (celular, toque) e 1440x900 (computador) e mede:
 *   - prints (topo, depois de pular a abertura, e página inteira)
 *   - rolagem lateral (e quem causa)
 *   - alvos de toque menores que 44px
 *   - imagens quebradas, requisições que falharam, respostas 4xx/5xx, mídia pesada
 *   - erros de console e exceções de página
 *   - altura em vh/svh sem 100dvh
 *   - botões flutuantes (position: fixed) cobrindo texto, botões ou outros flutuantes
 *   - foco dentro de aria-hidden, WhatsApp/telefone falso, emoji como ícone, img sem alt
 *   - com movimento reduzido ligado: animações ainda rodando e laço de requestAnimationFrame
 * Gera RELATORIO-QA.md na pasta de saída. Sai com código 1 se houver falha grave.
 *
 * Requer: npm i playwright && npx playwright install chromium (offline depois de instalado).
 */
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

// ---------------------------------------------------------------- argumentos
const args = process.argv.slice(2);
if (!args.length || args.includes('-h') || args.includes('--help')) {
  console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]);
  process.exit(0);
}
const opt = (nome, padrao) => {
  const i = args.indexOf(nome);
  return i >= 0 && args[i + 1] && !args[i + 1].startsWith('--') ? args[i + 1] : padrao;
};
const flag = (nome) => args.includes(nome);
const valoresDeOpcao = new Set(['--saida', '--espera', '--max-telas'].map((o) => opt(o, null)).filter(Boolean));
const alvo = args.find((a) => !a.startsWith('--') && !valoresDeOpcao.has(a));
const SAIDA = path.resolve(opt('--saida', 'qa-saida'));
const ESPERA = Number(opt('--espera', 1500));
const MAX_TELAS = Number(opt('--max-telas', 8));
const PULAR = !flag('--sem-pular');
const MOVIMENTO = !flag('--sem-movimento');

let url = alvo;
if (fs.existsSync(alvo)) url = 'file://' + path.resolve(alvo);
fs.mkdirSync(SAIDA, { recursive: true });

const TELAS = [
  { nome: 'celular', viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 },
  { nome: 'computador', viewport: { width: 1440, height: 900 }, isMobile: false, hasTouch: false, deviceScaleFactor: 1 },
];

// ---------------------------------------------------------------- medições dentro da página
async function medir(page) {
  return page.evaluate(() => {
    const vw = document.documentElement.clientWidth;
    const vh = window.innerHeight;
    const desc = (el) => {
      if (!el || !el.tagName) return '?';
      let s = el.tagName.toLowerCase();
      if (el.id) s += '#' + el.id;
      const cls = (typeof el.className === 'string' ? el.className : '').trim().split(/\s+/).filter(Boolean).slice(0, 2);
      if (cls.length) s += '.' + cls.join('.');
      const txt = (el.getAttribute('aria-label') || el.textContent || el.getAttribute('alt') || '').trim().replace(/\s+/g, ' ').slice(0, 40);
      return txt ? `${s} "${txt}"` : s;
    };
    const visivel = (el) => {
      const r = el.getBoundingClientRect();
      if (r.width < 1 || r.height < 1) return false;
      const cs = getComputedStyle(el);
      return cs.visibility !== 'hidden' && cs.display !== 'none' && Number(cs.opacity) > 0.05;
    };
    const res = {};

    // 1. rolagem lateral
    const antesX = window.scrollX;
    window.scrollTo(99999, window.scrollY);
    const rolouX = window.scrollX;
    window.scrollTo(antesX, window.scrollY);
    const cortado = (el) => {
      for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
        const ox = getComputedStyle(p).overflowX;
        if (ox === 'hidden' || ox === 'clip' || ox === 'auto' || ox === 'scroll') return true;
      }
      return false;
    };
    const culpados = [];
    if (document.documentElement.scrollWidth > vw + 1 || rolouX > 0) {
      for (const el of document.body.querySelectorAll('*')) {
        const r = el.getBoundingClientRect();
        const dentroDeFixo = (() => { for (let q = el; q && q !== document.body; q = q.parentElement) if (getComputedStyle(q).position === 'fixed') return true; return false; })();
        if ((r.right > vw + 1 || r.left < -1) && r.width > 0 && !cortado(el) && !dentroDeFixo) {
          culpados.push(`${desc(el)} (vai de ${Math.round(r.left)} a ${Math.round(r.right)}px)`);
          if (culpados.length >= 10) break;
        }
      }
    }
    res.lateral = { scrollWidth: document.documentElement.scrollWidth, largura: vw, rolouX, culpados };

    // 2. alvos de toque
    const SEL_INTER = 'a[href], button, input:not([type=hidden]), select, textarea, summary, [role=button], [role=link], [role=slider], [role=tab], [role=checkbox], [role=switch], [tabindex]:not([tabindex="-1"])';
    const pequenos = [];
    for (const el of document.querySelectorAll(SEL_INTER)) {
      if (!visivel(el) || el.disabled) continue;
      const cs = getComputedStyle(el);
      // exceção WCAG: link dentro de frase
      if (el.tagName === 'A' && cs.display === 'inline' && el.parentElement && (el.parentElement.textContent || '').trim().length > (el.textContent || '').trim().length + 10) continue;
      const r = el.getBoundingClientRect();
      if (r.width < 44 || r.height < 44) pequenos.push(`${desc(el)} — ${Math.round(r.width)}×${Math.round(r.height)}px`);
    }
    res.pequenos = [...new Set(pequenos)];

    // 3. imagens
    res.imgQuebradas = [];
    res.imgSemAlt = [];
    for (const img of document.images) {
      const src = img.currentSrc || img.src;
      if (src && img.complete && img.naturalWidth === 0) res.imgQuebradas.push(src.split('/').slice(-2).join('/'));
      if (!img.hasAttribute('alt')) res.imgSemAlt.push(desc(img) + ' ' + (src || '').split('/').pop());
    }

    // 4. vh sem dvh
    const props = ['height', 'min-height', 'max-height', 'block-size', 'min-block-size'];
    const vhSemDvh = [];
    let temDvh = false;
    const varrer = (regras) => {
      for (const r of regras) {
        if (r.cssRules && !r.style) { try { varrer(r.cssRules); } catch (e) {} continue; }
        if (!r.style) continue;
        if (r.cssRules) { try { varrer(r.cssRules); } catch (e) {} }
        for (const p of props) {
          const v = r.style.getPropertyValue(p);
          if (!v) continue;
          if (/dvh/.test(v)) temDvh = true;
          else if (/\d(s|l)?vh\b/.test(v) && /(100|9\d)(s|l)?vh/.test(v)) vhSemDvh.push(`${r.selectorText} { ${p}: ${v} }`);
        }
      }
    };
    for (const sh of document.styleSheets) { try { varrer(sh.cssRules); } catch (e) { /* folha de outro domínio */ } }
    for (const el of document.querySelectorAll('[style*="vh"]')) {
      const s = el.getAttribute('style');
      if (/dvh/.test(s)) temDvh = true; else if (/(100|9\d)(s|l)?vh/.test(s)) vhSemDvh.push(`${desc(el)} style="${s.slice(0, 60)}"`);
    }
    res.vh = { temDvh, vhSemDvh: [...new Set(vhSemDvh)].slice(0, 15) };

    // 5. foco dentro de aria-hidden
    res.ariaHiddenFoco = [];
    for (const el of document.querySelectorAll('[aria-hidden="true"] :is(a[href], button, input, select, textarea, [tabindex]:not([tabindex="-1"]))')) {
      if (el.disabled || el.closest('[inert]')) continue;
      if (getComputedStyle(el).display === 'none' || getComputedStyle(el).visibility === 'hidden') continue;
      res.ariaHiddenFoco.push(desc(el));
    }

    // 6. WhatsApp e telefone falsos
    res.contatoFalso = [];
    res.waSemNumero = [];
    for (const a of document.querySelectorAll('a[href*="wa.me"], a[href*="whatsapp.com"], a[href^="tel:"]')) {
      const h = a.getAttribute('href');
      let num = '';
      const m = h.match(/wa\.me\/(\d*)/) || h.match(/[?&]phone=(\d*)/) || h.match(/tel:([\d+\-\s()]*)/);
      if (m) num = (m[1] || '').replace(/\D/g, '');
      if (!num) { if (!/tel:/.test(h)) res.waSemNumero.push(desc(a)); continue; }
      const resto = num.replace(/^55/, '');
      if (/^0+$/.test(resto) || /(\d)\1{7,}/.test(num) || /0000000/.test(num) || /123456789/.test(num) || num.length < 10)
        res.contatoFalso.push(`${desc(a)} → ${h.slice(0, 80)}`);
    }

    // 7. emoji como ícone
    res.emoji = [];
    const reEmoji = /^[\p{Extended_Pictographic}\u200d\ufe0f\s]+$/u;
    for (const el of document.querySelectorAll('button, a, [role=button], .icone, [class*="icon"]')) {
      const t = (el.textContent || '').trim();
      if (t && reEmoji.test(t)) res.emoji.push(desc(el) + (el.getAttribute('aria-label') ? ' (tem aria-label)' : ' (sem aria-label)'));
    }

    // 8. fontes
    res.fontes = { ok: 0, erro: [] };
    if (document.fonts) for (const f of document.fonts) { if (f.status === 'loaded') res.fontes.ok++; else if (f.status === 'error') res.fontes.erro.push(f.family); }

    res.alturaPagina = document.documentElement.scrollHeight;
    res.telas = +(document.documentElement.scrollHeight / vh).toFixed(1);
    return res;
  });
}

async function flutuantes(page) {
  return page.evaluate(() => {
    const vw = document.documentElement.clientWidth, vh = window.innerHeight;
    const desc = (el) => {
      let s = el.tagName.toLowerCase();
      if (el.id) s += '#' + el.id;
      const cls = (typeof el.className === 'string' ? el.className : '').trim().split(/\s+/).filter(Boolean).slice(0, 2);
      if (cls.length) s += '.' + cls.join('.');
      const txt = (el.getAttribute('aria-label') || el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 30);
      return txt ? `${s} "${txt}"` : s;
    };
    const vis = (el) => {
      const r = el.getBoundingClientRect();
      const cs = getComputedStyle(el);
      return r.width > 1 && r.height > 1 && cs.visibility !== 'hidden' && cs.display !== 'none' && Number(cs.opacity) > 0.05 && r.bottom > 0 && r.top < vh;
    };
    const flts = [];
    for (const el of document.body.querySelectorAll('*')) {
      const cs = getComputedStyle(el);
      if (cs.position !== 'fixed' || !vis(el) || cs.pointerEvents === 'none') continue;
      const r = el.getBoundingClientRect();
      if (r.width > vw * 0.6 || r.height > vh * 0.45) continue; // barras de topo, véus, aberturas
      if (flts.some((f) => f.contains(el))) continue;
      flts.push(el);
    }
    const achados = [];
    const inter = (a, b) => {
      const x = Math.max(a.left, b.left), y = Math.max(a.top, b.top);
      const w = Math.min(a.right, b.right) - x, h = Math.min(a.bottom, b.bottom) - y;
      return w > 4 && h > 4 ? { x, y, w, h } : null;
    };
    for (let i = 0; i < flts.length; i++) {
      const fr = flts[i].getBoundingClientRect();
      for (let j = i + 1; j < flts.length; j++) {
        if (inter(fr, flts[j].getBoundingClientRect())) achados.push(`flutuante ${desc(flts[i])} sobre flutuante ${desc(flts[j])}`);
      }
      const alvos = document.querySelectorAll('a[href], button, input, select, textarea, [role=button], h1, h2, h3, p, figcaption, label, li');
      for (const el of alvos) {
        if (flts[i].contains(el) || el.contains(flts[i]) || flts.some((f) => f.contains(el))) continue;
        if (!vis(el)) continue;
        const r = el.getBoundingClientRect();
        const o = inter(fr, r);
        if (!o) continue;
        const topo = document.elementFromPoint(o.x + o.w / 2, o.y + o.h / 2);
        if (topo && flts[i].contains(topo) && !el.contains(topo)) {
          // ignora pais grandes (ex.: <li> de uma lista longa) se um filho já foi apontado
          achados.push(`${desc(flts[i])} cobre ${desc(el)}`);
        }
      }
    }
    return { quantos: flts.map(desc), achados: [...new Set(achados)] };
  });
}

async function pularAbertura(page) {
  await page.keyboard.press('Escape').catch(() => {});
  const botao = page.locator('button, a, [role=button]').filter({ hasText: /pular|skip|entrar no site/i }).first();
  if (await botao.isVisible().catch(() => false)) await botao.click({ timeout: 1500 }).catch(() => {});
  await page.waitForTimeout(900);
}

// ---------------------------------------------------------------- roda uma tela
async function rodarTela(browser, tela) {
  const ctx = await browser.newContext({ viewport: tela.viewport, isMobile: tela.isMobile, hasTouch: tela.hasTouch, deviceScaleFactor: tela.deviceScaleFactor, reducedMotion: 'no-preference' });
  const page = await ctx.newPage();
  const consoleErros = [], falhas = [], pesadas = [];
  page.on('console', (m) => { if (m.type() === 'error') consoleErros.push(m.text().slice(0, 200)); });
  page.on('pageerror', (e) => consoleErros.push('exceção: ' + String(e.message || e).slice(0, 200)));
  page.on('requestfailed', (r) => falhas.push(`${r.failure()?.errorText || 'falhou'} — ${r.url().slice(0, 120)}`));
  page.on('response', async (r) => {
    if (r.status() >= 400) falhas.push(`HTTP ${r.status()} — ${r.url().slice(0, 120)}`);
    const tipo = r.request().resourceType();
    if (tipo === 'image' || tipo === 'media') {
      let tam = Number(r.headers()['content-length'] || 0);
      if (!tam && r.url().startsWith('file://')) { try { tam = fs.statSync(decodeURIComponent(new URL(r.url()).pathname)).size; } catch (e) {} }
      if (tam > 400 * 1024) pesadas.push(`${(tam / 1024).toFixed(0)} KB — ${r.url().split('/').slice(-2).join('/')}`);
    }
  });

  const t0 = Date.now();
  await page.goto(url, { waitUntil: 'load', timeout: 45000 });
  await page.waitForTimeout(ESPERA);
  const prints = [];
  const p1 = path.join(SAIDA, `${tela.nome}-1-carregou.png`);
  await page.screenshot({ path: p1 });
  prints.push(p1);
  if (PULAR) await pularAbertura(page);
  const p2 = path.join(SAIDA, `${tela.nome}-2-topo.png`);
  await page.screenshot({ path: p2 });
  prints.push(p2);

  // rola a página inteira (dispara lazy e IntersectionObserver) checando flutuantes nas primeiras telas
  const vh = tela.viewport.height;
  const altura = await page.evaluate(() => document.documentElement.scrollHeight);
  const sobreposicoes = new Set();
  let nomesFlut = [];
  const passos = Math.min(80, Math.ceil(altura / (vh * 0.5)));
  for (let i = 0; i <= passos; i++) {
    const y = Math.round(i * vh * 0.5);
    await page.evaluate((yy) => window.scrollTo(0, yy), y);
    await page.waitForTimeout(110);
    if (y <= MAX_TELAS * vh) {
      const f = await flutuantes(page);
      if (f.quantos.length > nomesFlut.length) nomesFlut = f.quantos;
      f.achados.forEach((a) => sobreposicoes.add(`${a} (rolagem ${(y / vh).toFixed(1)} tela)`));
    }
  }
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(400);
  const m = await medir(page);
  const p3 = path.join(SAIDA, `${tela.nome}-3-pagina-inteira.png`);
  try { await page.screenshot({ path: p3, fullPage: true, timeout: 30000 }); prints.push(p3); } catch (e) { /* página gigante */ }
  await ctx.close();
  // agrupa sobreposições iguais em posições diferentes
  const agrup = {};
  for (const s of sobreposicoes) { const k = s.replace(/ \(rolagem .*\)$/, ''); (agrup[k] = agrup[k] || []).push(s.match(/rolagem ([\d.]+)/)[1]); }
  const sobrep = Object.entries(agrup).map(([k, v]) => `${k} (nas telas ${v.slice(0, 6).join(', ')}${v.length > 6 ? '…' : ''})`);
  return { tela, m, consoleErros: [...new Set(consoleErros)], falhas: [...new Set(falhas)], pesadas: [...new Set(pesadas)], prints, sobrep, nomesFlut, ms: Date.now() - t0 };
}

async function rodarMovimento(browser) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, reducedMotion: 'reduce' });
  await ctx.addInitScript(() => {
    window.__raf = 0;
    const orig = window.requestAnimationFrame.bind(window);
    window.requestAnimationFrame = (cb) => orig((t) => { window.__raf++; cb(t); });
  });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'load', timeout: 45000 });
  await page.waitForTimeout(ESPERA + 800);
  const r = await page.evaluate(async () => {
    const reduz = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const rodando = document.getAnimations().filter((a) => {
      if (a.playState !== 'running') return false;
      const t = a.effect && a.effect.getComputedTiming ? a.effect.getComputedTiming() : {};
      return t.iterations === Infinity || (t.duration || 0) > 50;
    });
    const nomes = rodando.slice(0, 10).map((a) => {
      const alvo = a.effect && a.effect.target;
      const nome = a.animationName || a.transitionProperty || 'WAAPI';
      return `${nome} em ${alvo ? alvo.tagName.toLowerCase() + (alvo.id ? '#' + alvo.id : '') + (typeof alvo.className === 'string' && alvo.className ? '.' + alvo.className.split(/\s+/)[0] : '') : '?'}`;
    });
    const r0 = window.__raf;
    await new Promise((ok) => setTimeout(ok, 2000));
    const rafSeg = (window.__raf - r0) / 2;
    const telaCheia = [...document.querySelectorAll('body *')].filter((el) => {
      const cs = getComputedStyle(el); const rr = el.getBoundingClientRect();
      return cs.position === 'fixed' && rr.width >= innerWidth * 0.95 && rr.height >= innerHeight * 0.95 && cs.visibility !== 'hidden' && cs.display !== 'none' && Number(cs.opacity) > 0.1;
    }).map((el) => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).join('.') : ''));
    return { reduz, rodando: rodando.length, nomes, rafSeg, telaCheia, classeHtml: document.documentElement.className };
  });
  const p = path.join(SAIDA, 'celular-movimento-reduzido.png');
  await page.screenshot({ path: p });
  await ctx.close();
  return { ...r, print: p };
}

// ---------------------------------------------------------------- relatório
(async () => {
  const browser = await chromium.launch();
  const resultados = [];
  for (const t of TELAS) resultados.push(await rodarTela(browser, t));
  const mov = MOVIMENTO ? await rodarMovimento(browser) : null;
  await browser.close();

  const L = [];
  const graves = [];
  const lista = (titulo, itens, grave, max = 15) => {
    L.push(`- ${itens.length ? (grave ? 'FALHA' : 'AVISO') : 'ok'} · ${titulo}: ${itens.length}`);
    itens.slice(0, max).forEach((i) => L.push(`  - ${i}`));
    if (itens.length > max) L.push(`  - … e mais ${itens.length - max}`);
  };
  L.push('# Relatório de QA do site', '', `Alvo: ${url}`, `Data: ${new Date().toISOString().slice(0, 16).replace('T', ' ')}`, '');
  for (const r of resultados) {
    const { m, tela } = r;
    const celular = tela.nome === 'celular';
    L.push(`## ${tela.nome} · ${tela.viewport.width}×${tela.viewport.height}`, '');
    L.push(`Prints: ${r.prints.map((p) => '`' + path.relative(process.cwd(), p) + '`').join(', ')}`);
    L.push(`Página: ${m.alturaPagina}px (${m.telas} telas) · carregou e foi medida em ${(r.ms / 1000).toFixed(1)} s · fontes carregadas: ${m.fontes.ok}`, '');
    const lat = m.lateral.rolouX > 0 || m.lateral.scrollWidth > m.lateral.largura + 1;
    lista(`rolagem lateral (largura ${m.lateral.largura}px, conteúdo ${m.lateral.scrollWidth}px, rolou ${m.lateral.rolouX}px)`, lat ? (m.lateral.culpados.length ? m.lateral.culpados : ['(sem culpado isolado: confira margens negativas e 100vw)']) : [], true);
    lista('alvos de toque menores que 44px', m.pequenos, celular);
    lista('imagens quebradas', m.imgQuebradas, true);
    lista('requisições que falharam / HTTP ≥ 400', r.falhas, true);
    lista('erros de console e exceções', r.consoleErros, true);
    lista('botões flutuantes cobrindo conteúdo' + (lat && celular ? ' (com rolagem lateral os fixos saem do lugar: corrija a lateral e rode de novo)' : ''), r.sobrep, celular);
    lista('foco dentro de aria-hidden="true" (leitor de tela não vê, teclado alcança)', m.ariaHiddenFoco, true);
    lista('WhatsApp/telefone com número falso', m.contatoFalso, true);
    if (celular) {
      lista(`altura em vh/svh sem dvh${m.vh.temDvh ? '' : ' (o site não usa 100dvh em lugar nenhum)'}`, m.vh.vhSemDvh.length ? m.vh.vhSemDvh : (m.vh.temDvh ? [] : ['nenhuma regra de altura de tela usa dvh']), false);
      lista('links de WhatsApp sem número (ok em demonstração; em produção, preencha)', m.waSemNumero, false, 5);
      lista('emoji usado como ícone', m.emoji, false);
      lista('img sem atributo alt', m.imgSemAlt, false, 8);
      lista('mídia acima de 400 KB', r.pesadas, false);
      lista('fontes que falharam', m.fontes.erro, false);
      if (r.nomesFlut.length) L.push(`- flutuantes encontrados: ${r.nomesFlut.join(' · ')}`);
    }
    L.push('');
    const g = (cond, txt) => { if (cond) graves.push(`${tela.nome}: ${txt}`); };
    g(lat, 'rolagem lateral');
    g(celular && m.pequenos.length, `${m.pequenos.length} alvo(s) de toque < 44px`);
    g(m.imgQuebradas.length, 'imagem quebrada');
    g(r.falhas.length, 'requisição falhou');
    g(r.consoleErros.length, 'erro de console');
    g(celular && r.sobrep.length, 'flutuante cobrindo conteúdo');
    g(m.ariaHiddenFoco.length, 'foco dentro de aria-hidden');
    g(m.contatoFalso.length, 'contato falso');
  }
  if (mov) {
    L.push('## Movimento reduzido (celular, prefers-reduced-motion: reduce)', '');
    L.push(`Print: \`${path.relative(process.cwd(), mov.print)}\` · classe no <html>: "${mov.classeHtml || ''}"`);
    lista('animações ainda rodando (infinitas ou > 50 ms)', mov.nomes.length ? mov.nomes.concat(mov.rodando > 10 ? [`(${mov.rodando} no total)`] : []) : [], true);
    lista(`laço de requestAnimationFrame parado (${mov.rafSeg.toFixed(0)} quadros/s com a página parada)`, mov.rafSeg > 5 ? ['algo continua desenhando a cada quadro (canvas, partículas, rolagem suave)'] : [], true);
    lista('camada fixa de tela cheia visível (abertura que não foi pulada?)', mov.telaCheia, true);
    L.push('');
    if (mov.rodando || mov.rafSeg > 5 || mov.telaCheia.length) graves.push('movimento reduzido incompleto (skill movimento-reduzido-real)');
  }
  L.push('## Resumo', '');
  L.push(graves.length ? `**REPROVADO** — ${graves.length} falha(s) grave(s):` : '**APROVADO** nas checagens automáticas. Falta a revisão manual da checklist.');
  graves.forEach((g) => L.push(`- ${g}`));
  L.push('', 'Checagens manuais que o script não faz: ver a checklist da skill qa-site-artefato (textos de outro nicho, dados de exemplo, conformidade, leitura dos prints).');
  const rel = path.join(SAIDA, 'RELATORIO-QA.md');
  fs.writeFileSync(rel, L.join('\n') + '\n');
  console.log(L.join('\n'));
  console.log(`\nRelatório: ${rel}`);
  process.exit(graves.length ? 1 : 0);
})().catch((e) => { console.error('Erro no QA:', e); process.exit(2); });
