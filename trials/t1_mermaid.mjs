// T1 mermaid：页面生成的流程图文本能否被 mermaid 13 正常渲染（15 条记录 + 反向对照）
import { chromium } from 'playwright-core';
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const BASE = process.env.URLX || 'http://127.0.0.1:8916/';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 1400, height: 900 } });
const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto(BASE + 'trials/t1_harness.html'); await p.waitForFunction(() => window.mermaid && window.TD);
const res = await p.evaluate(async () => {
  mermaid.initialize({ startOnLoad: false, securityLevel: 'strict', fontFamily: 'Noto Sans CJK SC, sans-serif' });
  const out = [], keys = Object.keys(TD_DATA.records);
  for (let i = 0; i < keys.length; i++) {
    const [sys, task] = keys[i].split('.'); const sc = TD.score(sys, task, TD.DEF, ''); const code = TD.mermaid(sc);
    const r = sc.rec, expect = (r.steps||[]).length + (r.branch||[]).length + (r.exc||[]).length;
    const t0 = performance.now(); let ok = true, err = '', svg = '';
    try { svg = (await mermaid.render('m' + i, code)).svg; } catch (e) { ok = false; err = String(e).slice(0, 160); }
    const ms = Math.round(performance.now() - t0);
    let nodes = 0, clipped = 0, labels = 0, cjk = false;
    if (ok) { const box = document.createElement('div'); box.innerHTML = svg; document.getElementById('out').appendChild(box);
      nodes = box.querySelectorAll('g.node').length;
      box.querySelectorAll('g.node').forEach(n => { const sh = n.querySelector('rect,polygon,path,circle'); const tx = n.querySelector('text,foreignObject'); if (sh && tx) { labels++; if (tx.getBBox().width > sh.getBBox().width + 1) clipped++; } });
      cjk = /[\u4e00-\u9fff]/.test(box.textContent); }
    out.push({ key: keys[i], ok, ms, nodes, expect, labels, clipped, cjk, err, svgLen: svg.length, svg: keys[i] === 'ex30.nav' || keys[i] === 'ps2.ota' ? svg : undefined });
  }
  // 反向对照：不清洗括号和引号
  const bad = 'flowchart LR\n  S0["点 (开始) "确认""] --> S1[语音 [唤醒]]';
  let badOk = true, badErr = ''; try { await mermaid.render('bad', bad); } catch (e) { badOk = false; badErr = String(e).slice(0, 120); }
  return { out, badOk, badErr, version: mermaid.version || (window.mermaid && mermaid.mermaidAPI && 'unknown') };
});
await p.locator('#out').screenshot({ path: path.join(HERE, '..', 'screenshots', 't1-mermaid.png') });
for (const x of res.out) if (x.svg) { fs.writeFileSync(path.join(HERE, '..', 'media', 'mermaid-' + x.key.replace('.', '-') + '.svg'), x.svg); delete x.svg; }
const ver = JSON.parse(fs.readFileSync(path.join(HERE, 'node_modules/mermaid/package.json'))).version;
const s = { records: res.out.length, rendered: res.out.filter(x => x.ok).length, nodesMatch: res.out.filter(x => x.nodes === x.expect).length, clipped: res.out.reduce((a, x) => a + x.clipped, 0), labelsChecked: res.out.reduce((a, x) => a + x.labels, 0), cjkAll: res.out.every(x => x.cjk), msMax: Math.max(...res.out.map(x => x.ms)), msMedian: res.out.map(x => x.ms).sort((a, b) => a - b)[Math.floor(res.out.length / 2)], negativeControlRendered: res.badOk, negativeErr: res.badErr, pageErrors: errs.length };
fs.writeFileSync(path.join(HERE, 't1_out.json'), JSON.stringify({ mermaid: ver, summary: s, rows: res.out }, null, 1));
console.log(JSON.stringify(s)); for (const x of res.out) if (!x.ok || x.nodes !== x.expect || x.clipped) console.log(x.key, x.ok, x.nodes, x.expect, x.clipped, x.err);
await b.close();
