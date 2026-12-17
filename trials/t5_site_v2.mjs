// T5 改版回归（v2）：生成器矩阵、独立手算、下载、键盘、筛选、分支播放、复制、axe、响应式、资源体积
import { chromium } from 'playwright-core';
import fs from 'node:fs'; import path from 'node:path';
import { fileURLToPath } from 'node:url'; import { createRequire } from 'node:module';
const HERE = path.dirname(fileURLToPath(import.meta.url)); const require = createRequire(import.meta.url);
const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const URL0 = process.env.URLX || 'http://127.0.0.1:8916/';
const data = JSON.parse(fs.readFileSync(path.join(HERE, '../samples/teardown-data.json'), 'utf8'));
const checks = []; const ok = (name, pass, info = '') => checks.push({ name, pass: !!pass, info });

// 独立手算（不调用页面代码）
const P = { tap: 1, find: 1.5, type: 1.2, drag: 1.3, physical: 0.5, thr: 12 };
const CNT = new Set(['tap', 'find', 'type', 'drag', 'voice', 'physical']);
function hand(key) {
  const r = data.records[key], task = key.split('.')[1]; let n = 0, g = [];
  for (const s of r.steps) {
    if (CNT.has(s.kind)) n++;
    if (s.kind === 'type') for (let i = 0; i < (s.glances || 5); i++) g.push(P.type);
    else if (P[s.kind]) g.push(P[s.kind]);
  }
  const T = Math.round(g.reduce((a, b) => a + b, 0) * 10) / 10;
  const d = [Math.max(0, 20 - 4 * Math.max(0, n - 1))];
  if (!['park', 'ota'].includes(task)) d.push(Math.round(20 * Math.max(0, Math.min(1, 1 - T / 12))));
  if (r.voice !== null) d.push(Math.min(20, 5 * (r.voice || []).length));
  d.push(Math.min(20, 4 * (r.exc || []).length));
  return Math.round(d.reduce((a, b) => a + b, 0) / d.length * 5);
}

const executablePath = process.env.CHROME || [
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'
].find(p => fs.existsSync(p));
const b = await chromium.launch(executablePath ? { executablePath, args: ['--no-sandbox'] } : { channel: 'chrome' });
const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, acceptDownloads: true });
await ctx.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: new URL(URL0).origin }).catch(() => {});
const p = await ctx.newPage();
const errs = [], bad = [];
p.on('pageerror', e => errs.push(String(e)));
p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
p.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); });
await p.goto(URL0, { waitUntil: 'networkidle', timeout: 30000 });
await p.waitForFunction(() => window.TD);
ok('页面无脚本错误', errs.length === 0, errs.join(' | '));
ok('无 4xx/5xx 资源', bad.length === 0, bad.join(' | '));

// DOM 基础
const dom = await p.evaluate(() => {
  const ids = [...document.querySelectorAll('[id]')].map(e => e.id);
  const dup = [...new Set(ids.filter((id, i) => ids.indexOf(id) !== i))];
  const noAlt = [...document.images].filter(i => !i.getAttribute('alt')).map(i => i.getAttribute('src'));
  const badAnchor = [...document.querySelectorAll('a[href^="#"]')].map(a => a.getAttribute('href')).filter(h => h && h !== '#' && !document.querySelector(h));
  const badCtl = [...document.querySelectorAll('[aria-controls]')].filter(x => !document.getElementById(x.getAttribute('aria-controls'))).map(x => x.id);
  return { dup, noAlt, badAnchor: [...new Set(badAnchor)], badCtl, h1: document.querySelectorAll('h1').length };
});
ok('无重复 id', dom.dup.length === 0, dom.dup.join(','));
ok('所有图片有 alt', dom.noAlt.length === 0, dom.noAlt.join(','));
ok('页内锚点都有落点', dom.badAnchor.length === 0, dom.badAnchor.join(','));
ok('aria-controls 都指向存在的面板', dom.badCtl.length === 0, dom.badCtl.join(','));
ok('只有一个 h1', dom.h1 === 1, String(dom.h1));

// 15 条记录分数与手算一致
const all = await p.evaluate(() => Object.keys(TD_DATA.records).map(k => { const [s, t] = k.split('.'); return [k, TD.score(s, t, TD.DEF, '').total]; }));
const mism = all.filter(([k, v]) => hand(k) !== v);
ok('15 条记录分数与独立手算一致', all.length === 15 && mism.length === 0, JSON.stringify(mism));

// 5 任务 × 2 车型
const totals = {};
for (const t of ['nav', 'climate', 'voice', 'park', 'ota']) {
  await p.locator(`label.opt:has(input[name=task][value=${t}])`).click();
  await p.waitForTimeout(70);
  const res = await p.evaluate(() => ({
    cards: [...document.querySelectorAll('.td-card')].map(c => ({ h: c.querySelector('.td-title h3')?.innerText || '', ring: +c.querySelector('.score-ring b').innerText, dims: c.querySelectorAll('.td-dim').length })),
    md: document.querySelector('#o-md').textContent,
    flow: document.querySelectorAll('#o-card .td-flow svg rect').length
  }));
  totals[t] = res.cards.map(c => c.ring);
  ok(`任务 ${t}：2 张卡 × 5 维`, res.cards.length === 2 && res.cards.every(c => c.dims === 5), JSON.stringify(res.cards));
  ok(`任务 ${t}：Markdown 含 mermaid 与来源`, res.md.includes('```mermaid') && res.md.includes('## 来源'));
  ok(`任务 ${t}：流程图有节点`, res.flow > 4, String(res.flow));
}
ok('导航默认分 20 / 59', totals.nav[0] === 20 && totals.nav[1] === 59, JSON.stringify(totals.nav));

// 3 车型 + 参数敏感度 + 重置
await p.locator('label.opt:has(input[name=task][value=nav])').click();
await p.locator('label.opt:has(input[name=sys][value=demo])').click();
await p.waitForTimeout(100);
ok('勾选示例车机后 3 张卡', await p.locator('.td-card').count() === 3);
await p.locator('#p-tap').fill('2.0'); await p.waitForTimeout(100);
const afterTap = await p.evaluate(() => [...document.querySelectorAll('.score-ring b')].map(x => +x.innerText));
ok('改点按参数后分数变化', afterTap[0] !== 20, JSON.stringify(afterTap));
await p.locator('#resetParams').click(); await p.waitForTimeout(100);
const reset = await p.evaluate(() => ({ v: document.querySelector('#p-tap').value, cards: document.querySelectorAll('.td-card').length, first: +document.querySelector('.score-ring b').innerText }));
ok('恢复默认参数', reset.v === '1.0' && reset.cards === 2 && reset.first === 20, JSON.stringify(reset));

// 对比图 + 键盘 tabs + 法规
await p.locator('#tab-cmp').click();
ok('对比图渲染 SVG', await p.locator('#o-cmp svg').count() === 1 && await p.locator('#o-cmp').isVisible());
await p.locator('#tab-cmp').press('ArrowRight');
ok('方向键切换 tab 到 Markdown', (await p.locator('#tab-md').getAttribute('aria-selected')) === 'true' && await p.locator('#o-md').isVisible());
await p.locator('#tab-md').press('End');
ok('End 键切到法规路况', (await p.locator('#tab-src').getAttribute('aria-selected')) === 'true');
ok('法规路况有 5 条', await p.locator('#o-src .src-item').count() === 5, String(await p.locator('#o-src .src-item').count()));

// 下载
await p.locator('#tab-card').click();
const [dl1] = await Promise.all([p.waitForEvent('download'), p.locator('#dlMd').click()]);
ok('Markdown 下载文件名', dl1.suggestedFilename() === 'cockpit-teardown-nav.md', dl1.suggestedFilename());
const mdText = fs.readFileSync(await dl1.path(), 'utf8');
ok('Markdown 下载内容完整', mdText.includes('# 座舱交互拆解周刊') && mdText.includes('```mermaid') && mdText.includes('## 来源'));
const [dl2] = await Promise.all([p.waitForEvent('download'), p.locator('#dlJson').click()]);
const js = JSON.parse(fs.readFileSync(await dl2.path(), 'utf8'));
ok('JSON 下载内容', js.results.length === 2 && js.results[0].total === 20 && js.results[0].dims.steps === 4);

// 筛选
await p.locator('[data-lb-filter="ok"]').click();
const lbOk = await p.locator('.lb-row:not(.is-hidden)').count();
await p.locator('[data-lb-filter="doc"]').click();
const lbDoc = await p.locator('.lb-row:not(.is-hidden)').count();
await p.locator('[data-lb-filter="all"]').click();
const lbAll = await p.locator('.lb-row:not(.is-hidden)').count();
ok('排行榜筛选 3 / 17 / 20', lbOk === 3 && lbDoc === 17 && lbAll === 20, `${lbOk}/${lbDoc}/${lbAll}`);
await p.locator('[data-dr-filter="动效"]').click();
const drMotion = await p.locator('.dr-row:not(.is-hidden)').count();
await p.locator('[data-dr-filter="all"]').click();
const drAll = await p.locator('.dr-row:not(.is-hidden)').count();
ok('设计参考 50 筛选 9 / 50', drMotion === 9 && drAll === 50 && (await p.locator('#designCount').innerText()) === '50', `${drMotion}/${drAll}`);

// 三分支
await p.locator('#branch .branch-tabs button[data-b="t"]').click();
ok('模型超时分支高亮', (await p.locator('#branch .e.t.on').count()) === 5 && (await p.locator('#branch .nd[data-n="local"].on').count()) === 1);
await p.locator('#branch .branch-tabs button[data-b="r"]').click();
ok('人工退回分支高亮', (await p.locator('#branch .e.r.on').count()) === 7 && (await p.locator('#branch .nd[data-n="regen"].on').count()) === 1);
await p.locator('#branch .branch-tabs button[data-b="n"]').click();
await p.locator('#stepBtn').click(); await p.waitForTimeout(950);
const stepEdges = await p.locator('#branch .e.on').count();
ok('逐步播放推进边', stepEdges >= 1 && stepEdges <= 5, String(stepEdges));

// 复制
await p.locator('.repo-card .repo-details summary').first().click();
await p.locator('.copy-btn').first().click(); await p.waitForTimeout(200);
ok('复制指令按钮反馈', (await p.locator('.copy-btn span').first().innerText()) === '已复制');

// 滚动 reveal + 图片加载
await p.addStyleTag({ content: 'html{scroll-behavior:auto!important}' });
const H = await p.evaluate(() => document.documentElement.scrollHeight);
for (let y = 0; y < H; y += 600) { await p.evaluate(v => window.scrollTo(0, v), y); await p.waitForTimeout(45); }
await p.waitForTimeout(1000);
const scrollState = await p.evaluate(() => ({
  hidden: [...document.querySelectorAll('.reveal:not(.is-visible)')].length,
  broken: [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute('src')),
  progress: parseFloat(document.querySelector('#progressBar').style.width) || 0
}));
ok('滚动后所有 reveal 出现', scrollState.hidden === 0, String(scrollState.hidden));
ok('全部图片加载成功', scrollState.broken.length === 0, scrollState.broken.join(','));
ok('阅读进度到 100%', scrollState.progress > 95, String(scrollState.progress));

// axe 四态
await p.evaluate(AXE);
async function axeViolations() {
  return p.evaluate(async () => {
    const r = await window.axe.run(document, { resultTypes: ['violations'] });
    return r.violations.map(v => `${v.id}:${v.impact}:${v.nodes.length}`);
  });
}
let v = await axeViolations();
ok('axe 初始桌面 0 违规', v.length === 0, v.join(', '));
await p.locator('#tab-md').click(); await p.waitForTimeout(120);
v = await axeViolations(); ok('axe Markdown 面板 0 违规', v.length === 0, v.join(', '));
await p.locator('#tab-src').click(); await p.waitForTimeout(120);
v = await axeViolations(); ok('axe 法规面板 0 违规', v.length === 0, v.join(', '));
await p.setViewportSize({ width: 390, height: 844 }); await p.waitForTimeout(500);
v = await axeViolations(); ok('axe 390px 移动端 0 违规', v.length === 0, v.join(', '));

// 响应式溢出
for (const w of [1440, 1024, 768, 390]) {
  await p.setViewportSize({ width: w, height: 900 }); await p.waitForTimeout(220);
  const sw = await p.evaluate(() => document.documentElement.scrollWidth);
  ok(`无横向溢出 @${w}`, sw <= w, 'scrollWidth ' + sw);
}

// 资源体积
const perf = await p.evaluate(() => {
  const res = performance.getEntriesByType('resource').map(r => ({ name: r.name.split('/').pop(), size: r.transferSize || 0 }));
  return { total: res.reduce((a, b) => a + b.size, 0), external: res.filter(r => /^https?:/.test(r.name)) };
});
ok('首屏传输 < 600 KB', perf.total < 600 * 1024, Math.round(perf.total / 1024) + ' KB');
ok('无第三方脚本/CDN 请求', perf.external.length === 0, JSON.stringify(perf.external));

const passed = checks.filter(c => c.pass).length;
for (const c of checks) if (!c.pass) console.log('FAIL', c.name, c.info);
console.log(`T5 ${passed}/${checks.length} passed; ${Math.round(perf.total / 1024)} KB; totals=${JSON.stringify(totals)}`);
fs.writeFileSync(path.join(HERE, 't5_out.json'), JSON.stringify({ checks: checks.length, passed, failures: checks.filter(c => !c.pass), kb: Math.round(perf.total / 1024), totals }, null, 1));
await b.close();
process.exit(passed === checks.length ? 0 : 1);
