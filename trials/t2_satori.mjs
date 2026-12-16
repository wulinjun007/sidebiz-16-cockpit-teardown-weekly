// T2 satori：把评分结果排成 1080×1440 的拆解卡（小红书 3:4），中文字体、换行、不支持的 CSS
import satori from 'satori';
import { chromium } from 'playwright-core';
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const BASE = process.env.URLX || 'http://127.0.0.1:8916/';
const out = { steps: [] };
const h = (type, style, children) => ({ type, props: { style, children } });
// 1) 直接喂 TTC
try { await satori(h('div', { display: 'flex' }, '测试'), { width: 100, height: 100, fonts: [{ name: 'N', data: fs.readFileSync('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'), weight: 400 }] }); out.ttc = 'ok'; }
catch (e) { out.ttc = String(e).slice(0, 140); }
const fonts = [{ name: 'Noto', data: fs.readFileSync(path.join(HERE, 'fonts/NotoSansCJKsc-Regular.otf')), weight: 400 }, { name: 'Noto', data: fs.readFileSync(path.join(HERE, 'fonts/NotoSansCJKsc-Bold.otf')), weight: 700 }];
// 2) 不支持的 CSS
try { await satori(h('div', { display: 'grid' }, 'x'), { width: 100, height: 100, fonts }); out.grid = 'ok'; } catch (e) { out.grid = String(e).slice(0, 140); }
// 3) 取页面里的真实评分
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const p = await b.newPage();
await p.goto(BASE + 'trials/t1_harness.html'); await p.waitForFunction(() => window.TD);
const sc = await p.evaluate(() => ['ex30', 'ps2'].map(s => { const x = TD.score(s, 'nav', TD.DEF, ''); return { sys: s, name: TD_DATA.systems.find(y => y.id === s).name, total: x.total, ev: x.evaluated, n: x.n, T: x.T, mx: x.mx, dims: Object.fromEntries(Object.entries(x.d).map(([k, v]) => [k, v.v])), steps: x.rec.steps.map(st => st.a), gap: x.rec.gap || '' }; }));
const Y = '#f2c230', W = '#f4f2ec', A = '#2b2c2e';
const dimName = { steps: '步骤数', glance: '视线估算', target: '触控目标', voice: '语音容错', exc: '异常态' };
const col = (s, BB) => h('div', { display: 'flex', flexDirection: 'column', width: BB ? 480 : 470, boxSizing: BB ? 'border-box' : undefined, background: '#3a3b3e', padding: 28, borderTop: '8px solid ' + Y }, [
  h('div', { fontSize: 38, fontWeight: 700, color: W }, s.name),
  h('div', { display: 'flex', alignItems: 'flex-end', marginTop: 10 }, [h('div', { fontSize: 120, fontWeight: 700, color: Y, lineHeight: 1 }, String(s.total)), h('div', { fontSize: 28, color: W, marginLeft: 10, marginBottom: 14 }, '/100 · 评 ' + s.ev + '/5 项')]),
  ...Object.entries(s.dims).map(([k, v]) => h('div', { display: 'flex', justifyContent: 'space-between', fontSize: 28, color: W, marginTop: 12, paddingBottom: 8, borderBottom: '2px dashed #6a6b6e' }, [h('span', {}, dimName[k]), h('span', { color: v === null ? '#b9b6ae' : W }, v === null ? '未评' : v + '/20')])),
  h('div', { fontSize: 26, color: W, marginTop: 22, lineHeight: 1.45 }, '主路径 ' + s.n + ' 次操作 · 估算看屏 ' + s.T + ' 秒'),
  ...s.steps.map((t, i) => h('div', { fontSize: 24, color: '#d8d5cd', marginTop: 6 }, (i + 1) + '. ' + t)),
]);
const mk = BB => h('div', { display: 'flex', flexDirection: 'column', width: 1080, height: 1440, background: A, padding: 48, fontFamily: 'Noto', boxSizing: BB ? 'border-box' : undefined }, [
  h('div', { display: 'flex', justifyContent: 'space-between', alignItems: 'center' }, [h('div', { fontSize: 30, color: A, background: Y, padding: '6px 16px', fontWeight: 700 }, '座舱拆解周刊 · 第 1 期（样刊）'), h('div', { fontSize: 26, color: W, border: '2px solid ' + W, padding: '4px 12px' }, '基于公开资料 · 未实车')]),
  h('div', { fontSize: 76, fontWeight: 700, color: W, marginTop: 34, lineHeight: 1.2 }, '导航设目的地：同是 Google 地图，差在第一步'),
  h('div', { display: 'flex', height: 0, borderTop: '6px dashed ' + Y, marginTop: 30, marginBottom: 30 }, ''),
  h('div', { display: 'flex', justifyContent: 'space-between' }, sc.map(x => col(x, BB))),
  h('div', { fontSize: 22, color: '#d8d5cd', marginTop: 'auto', lineHeight: 1.5 }, '来源：Volvo EX30 美国站支持页、Polestar 2（2025）在线手册，访问于 2026-12-17（上海时间）。视线时长为估算值（点按 1.0 秒、查找 1.5 秒、输入每次 1.2 秒），对照 NHTSA 2 秒 / 12 秒；没写到的不等于车上没有。'),
]);
const shots = {};
async function renderCheck(tag, BB) {
  const card = mk(BB);
  let t0 = performance.now(); const svg = await satori(card, { width: 1080, height: 1440, fonts }); const ms1 = Math.round(performance.now() - t0);
  t0 = performance.now(); await satori(card, { width: 1080, height: 1440, fonts }); const ms2 = Math.round(performance.now() - t0);
  await p.setViewportSize({ width: 1080, height: 1440 });
  await p.setContent('<html><body style="margin:0;background:#000"><img id="c" src="data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64') + '"></body></html>');
  await p.waitForTimeout(300);
  const file = path.join(HERE, '..', 'screenshots', 't2-card-nav-' + tag + '.png'); await p.screenshot({ path: file });
  // 右侧 40 px 安全边里出现非底色像素 = 内容溢出到边缘
  const edge = await p.evaluate(() => new Promise(res => { const im = document.getElementById('c'); const c = document.createElement('canvas'); c.width = 1080; c.height = 1440; const g = c.getContext('2d'); g.drawImage(im, 0, 0); const d = g.getImageData(1040, 0, 40, 1440).data; let n = 0; for (let i = 0; i < d.length; i += 4) { if (Math.abs(d[i] - 43) + Math.abs(d[i + 1] - 44) + Math.abs(d[i + 2] - 46) > 60) n++; } res(n); }));
  return { svg, ms1, ms2, edgePx: edge };
}
const v1 = await renderCheck('v1', false), v2 = await renderCheck('v2', true);
fs.writeFileSync(path.join(HERE, '..', 'media', 'card-nav.svg'), v2.svg);
const svg = v2.svg, ms1 = v2.ms1, ms2 = v2.ms2;
// 溢出检查：用同样的结构，在浏览器里按 HTML 排版，看每列内容高度是否超出卡片
const textNodes = (svg.match(/<path/g) || []).length;
out.summary = { edgePxV1: v1.edgePx, edgePxV2: v2.edgePx, ttcAccepted: out.ttc === 'ok', gridAccepted: out.grid === 'ok', firstRenderMs: ms1, warmRenderMs: ms2, svgKB: Math.round(svg.length / 1024), pathCount: textNodes, hasTextElements: /<text/.test(svg), scores: sc.map(s => s.name + ' ' + s.total) };
fs.writeFileSync(path.join(HERE, 't2_out.json'), JSON.stringify({ satori: JSON.parse(fs.readFileSync(path.join(HERE, 'node_modules/satori/package.json'))).version, ...out }, null, 1));
console.log(JSON.stringify(out));
await b.close();
