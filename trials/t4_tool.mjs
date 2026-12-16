// T4 生成器：评分与手算一致、Markdown / JSON 下载、参数变化、键盘、手机宽度、axe
import { chromium } from 'playwright-core';
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { createRequire } from 'node:module';
const HERE = path.dirname(fileURLToPath(import.meta.url)); const require = createRequire(import.meta.url);
const URL0 = process.env.URLX || 'http://127.0.0.1:8916/index.html';
const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const data = JSON.parse(fs.readFileSync(path.join(HERE, '../samples/teardown-data.json'), 'utf8'));
const checks = []; const ok = (name, pass, info = '') => { checks.push({ name, pass: !!pass, info }); };
// 独立手算（不调用页面代码）
const P = { tap: 1, find: 1.5, type: 1.2, drag: 1.3, physical: 0.5, thr: 12 }, CNT = new Set(['tap', 'find', 'type', 'drag', 'voice', 'physical']);
function hand(key) { const r = data.records[key], task = key.split('.')[1]; let n = 0, g = []; for (const s of r.steps) { if (CNT.has(s.kind)) n++; if (s.kind === 'type') for (let i = 0; i < (s.glances || 5); i++) g.push(P.type); else if (P[s.kind]) g.push(P[s.kind]); }
  const T = Math.round(g.reduce((a, b) => a + b, 0) * 10) / 10; const d = [Math.max(0, 20 - 4 * Math.max(0, n - 1))];
  if (!['park', 'ota'].includes(task)) d.push(Math.round(20 * Math.max(0, Math.min(1, 1 - T / 12)))); if (r.voice !== null) d.push(Math.min(20, 5 * (r.voice || []).length)); d.push(Math.min(20, 4 * (r.exc || []).length));
  return Math.round(d.reduce((a, b) => a + b, 0) / d.length * 5); }
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, acceptDownloads: true });
const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto(URL0); await p.waitForFunction(() => window.TD);
ok('页面无脚本错误', errs.length === 0, errs.join(' | '));
ok('默认渲染 2 张拆解卡', await p.locator('#o-card .tcard').count() === 2);
const all = await p.evaluate(() => Object.keys(TD_DATA.records).map(k => { const [s, t] = k.split('.'); return [k, TD.score(s, t, TD.DEF, '').total]; }));
const mism = all.filter(([k, v]) => hand(k) !== v); ok('15 条记录分数与独立手算一致', all.length === 15 && mism.length === 0, JSON.stringify(mism));
const mdTxt = await p.locator('#o-md').textContent();
const srcs = new Set(); for (const k of ['ex30.nav', 'ps2.nav']) for (const g of ['steps', 'branch', 'voice', 'exc']) for (const x of data.records[k][g] || []) if (x.src) srcs.add(x.src);
const tdSrc = await p.evaluate(() => TD_DATA.sources);
ok('Markdown 含口径声明、mermaid 代码块、全部来源链接和访问时间', mdTxt.includes('基于公开资料') && mdTxt.includes('\u0060\u0060\u0060mermaid') && [...srcs].every(s => mdTxt.includes(tdSrc[s].url)) && (mdTxt.match(/访问 2026-12-17/g) || []).length >= srcs.size, srcs.size + ' 个来源');
ok('资料缺口写进 Markdown', mdTxt.includes('资料缺口'));
const qCount = ['ex30.nav', 'ps2.nav'].reduce((a, k) => a + ['steps', 'branch', 'voice', 'exc'].reduce((s, g) => s + (data.records[k][g] || []).length, 0), 0);
ok('卡片里的原文摘录条数与数据一致', await p.locator('#o-card .quotes li').count() === qCount, qCount + ' 条');
const [d1] = await Promise.all([p.waitForEvent('download'), p.click('#dlMd')]); const f1 = await d1.path(); const mdFile = fs.readFileSync(f1, 'utf8');
ok('下载 Markdown', d1.suggestedFilename() === 'cockpit-teardown-nav.md' && mdFile.startsWith('# 座舱交互拆解周刊'), d1.suggestedFilename() + ' ' + mdFile.length + ' 字符');
fs.writeFileSync(path.join(HERE, '..', 'samples', 'issue-01-nav.md'), mdFile);
const [d2] = await Promise.all([p.waitForEvent('download'), p.click('#dlJson')]); let js = null; try { js = JSON.parse(fs.readFileSync(await d2.path(), 'utf8')); } catch (e) { }
ok('下载 JSON 可解析', js && js.results.length === 2, js ? js.results.map(r => r.system + ':' + r.total).join(' ') : '');
const before = await p.evaluate(() => TD.score('ex30', 'nav', TD.state.P, '').d.glance.v);
await p.fill('#p-type', '2.5'); await p.dispatchEvent('#tdForm', 'input');
const after = await p.evaluate(() => TD.score('ex30', 'nav', TD.state.P, '').d.glance.v);
ok('改输入看屏参数后视线分下降并出现超限提示', after < before && await p.locator('#o-card .warn').count() >= 1, before + ' → ' + after);
await p.fill('#p-type', '1.2'); await p.fill('input[data-mm=ex30]', '9'); await p.dispatchEvent('#tdForm', 'input');
const tg = await p.evaluate(() => { const x = TD.current()[0]; return [x.d.target.v, x.evaluated]; });
ok('填触控尺寸后该维度参与评分', tg[0] === 15 && tg[1] === 5, JSON.stringify(tg));
await p.fill('input[data-mm=ex30]', ''); await p.check('input[name=sys][value=demo]'); await p.dispatchEvent('#tdForm', 'input');
ok('示例车机带「示例」标记', await p.locator('#o-card .tag.demo').count() === 1 && (await p.locator('#o-md').textContent()).includes('（示例）'));
for (const v of ['ex30', 'ps2', 'demo']) await p.uncheck('input[name=sys][value=' + v + ']'); await p.dispatchEvent('#tdForm', 'input');
ok('不选系统时给出提示', (await p.locator('#o-card').textContent()).includes('至少选一个系统'));
for (const v of ['ex30', 'ps2']) await p.check('input[name=sys][value=' + v + ']'); await p.check('input[name=task][value=ota]'); await p.dispatchEvent('#tdForm', 'input');
ok('OTA 任务视线维度为不适用', await p.evaluate(() => TD.current().every(x => x.d.glance.v === null)));
await p.focus('#tab-card'); await p.keyboard.press('ArrowRight');
ok('方向键切换到对比图', await p.locator('#o-cmp').isVisible() && await p.locator('#o-cmp svg').count() === 1);
await p.click('button[data-b=t]'); ok('三分支切换说明文字', (await p.locator('#branchNote').textContent()).includes('模型超时'));
const txt = await p.locator('main').innerText();
ok('「试驾」只出现在否定声明里', (txt.match(/试驾/g) || []).length === (txt.match(/「试驾」/g) || []).length, (txt.match(/试驾/g) || []).length + ' 处');
async function axe(pg, tag) { await pg.addScriptTag({ content: AXE }); const r = await pg.evaluate(async () => (await axe.run(document, { runOnly: ['wcag2a', 'wcag2aa'] })).violations.map(v => v.id + ':' + v.nodes.length)); return r; }
const ax = {};
await p.goto(URL0); await p.waitForFunction(() => window.TD); ax['index-initial'] = await axe(p);
await p.click('#tab-md'); ax['tab-md'] = await axe(p);
const m = await ctx.newPage(); await m.setViewportSize({ width: 390, height: 844 }); await m.goto(URL0); await m.waitForFunction(() => window.TD);
const ov = await m.evaluate(() => document.documentElement.scrollWidth); ok('手机 390 宽无横向溢出', ov <= 390, 'scrollWidth ' + ov); ax['mobile-390'] = await axe(m);
await m.evaluate(() => { const bt = document.createElement('button'); bt.id = 'neg'; document.body.appendChild(bt); }); ax['negative-control'] = await axe(m);
const axeCount = Object.fromEntries(Object.entries(ax).map(([k, v]) => [k, v.length]));
ok('axe：3 个状态 0 违规', axeCount['index-initial'] === 0 && axeCount['tab-md'] === 0 && axeCount['mobile-390'] === 0, JSON.stringify(ax));
ok('axe 反向对照能检出无名按钮', ax['negative-control'].some(x => x.startsWith('button-name')));
const out = { summary: { checks: checks.length, passed: checks.filter(c => c.pass).length, axe: axeCount }, axe_detail: ax, axe_version: JSON.parse(fs.readFileSync(require.resolve('axe-core/package.json'))).version, checks };
fs.writeFileSync(path.join(HERE, 't4_out.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out.summary)); for (const c of checks) if (!c.pass) console.log('FAIL', c.name, c.info);
await b.close();
