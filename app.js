/* 方向 16 · 拆解评分卡生成器（全部本地运行） */
(function(){
'use strict';
var DATA = window.TD_DATA; if(!DATA) return;
var $ = function(s, r){ return (r||document).querySelector(s); };
var $$ = function(s, r){ return Array.prototype.slice.call((r||document).querySelectorAll(s)); };
function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
var KIND = {tap:'点按', find:'查找后点按', type:'输入文字', drag:'拖动', voice:'语音', auto:'系统自动', wait:'等待', physical:'实体键'};
var COUNTED = {tap:1, find:1, type:1, drag:1, voice:1, physical:1};
var DEF = {tap:1.0, find:1.5, type:1.2, drag:1.3, physical:0.5, thr:12};
var DIMS = [['steps','步骤数'],['glance','视线离路估算'],['target','触控目标尺寸'],['voice','语音容错'],['exc','异常态说明']];
var NO_GLANCE = {park:'泊车影像本身就要看屏，不按离路计', ota:'驻车时进行，不按离路计'};
var FENCE = '\u0060\u0060\u0060';

function rec(sys, task){ return DATA.records[sys+'.'+task]; }
function glances(step, P){
  if(step.kind==='type'){ var n = step.glances||5, a=[]; for(var i=0;i<n;i++) a.push(P.type); return a; }
  var v = P[step.kind]; return v ? [v] : [];
}
function score(sys, task, P, mm){
  var r = rec(sys, task); if(!r) return null;
  var steps = r.steps||[], n = 0, gl = [];
  steps.forEach(function(s){ if(COUNTED[s.kind]) n++; gl = gl.concat(glances(s, P)); });
  var T = Math.round(gl.reduce(function(a,b){return a+b;},0)*10)/10, mx = gl.length?Math.max.apply(null, gl):0;
  var d = {};
  d.steps = {v: Math.max(0, 20-4*Math.max(0, n-1)), why: '主路径 '+n+' 次操作（系统自动和等待不计）'};
  if(NO_GLANCE[task]) d.glance = {v:null, why: NO_GLANCE[task]};
  else d.glance = {v: Math.round(20*Math.max(0, Math.min(1, 1-T/12))), why: '估算累计 '+T+' 秒，单次最长 '+mx+' 秒（参照 NHTSA 2 秒 / 12 秒）', T:T, mx:mx, over: T>12 || mx>2};
  if(mm===''||mm==null||isNaN(+mm)) d.target = {v:null, why:'公开资料没有尺寸，填入实测或官方数据后才评'};
  else d.target = {v: Math.round(Math.min(20, 20*(+mm)/P.thr)), why: (+mm)+' mm，对照 '+P.thr+' mm（建议值）'};
  if(r.voice===null) d.voice = {v:null, why:'这个任务不靠语音'};
  else d.voice = {v: Math.min(20, 5*(r.voice||[]).length), why: '资料里写明 '+(r.voice||[]).length+' 项（每项 5 分）'};
  d.exc = {v: Math.min(20, 4*(r.exc||[]).length), why: '资料里写明 '+(r.exc||[]).length+' 种异常或恢复（每种 4 分）'};
  var ev = DIMS.filter(function(k){ return d[k[0]].v!==null; });
  var total = ev.length ? Math.round(ev.reduce(function(a,k){ return a+d[k[0]].v; },0)/ev.length*5) : 0;
  return {sys:sys, task:task, n:n, T:T, mx:mx, d:d, total:total, evaluated:ev.length, rec:r};
}
function sysById(id){ return DATA.systems.filter(function(s){return s.id===id;})[0]; }
function taskById(id){ return DATA.tasks.filter(function(s){return s.id===id;})[0]; }
function src(k){ return k ? DATA.sources[k] : null; }

/* —— 流程图（自绘 SVG） —— */
function flowSvg(sc, P){
  /* 每行最多 3 步，超出换行（蛇形），分支另起一行虚线框 */
  var r = sc.rec, steps = r.steps||[], br = r.branch||[], W = 156, G = 30, x0 = 16, RH = 112, COLS = (window.innerWidth && window.innerWidth < 640) ? 2 : 3;
  var rows = Math.ceil(steps.length/COLS), brRows = Math.ceil(br.length/COLS);
  var w = x0*2 + COLS*W + (COLS-1)*G, h = 22 + rows*RH + (br.length ? 26 + brRows*RH : 0) + 6, o = [];
  o.push('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+esc(sysById(sc.sys).name+' · '+taskById(sc.task).name+' 交互流程，'+steps.length+' 步'+(br.length?'，'+br.length+' 个分支':''))+'" class="flow">');
  o.push('<rect width="'+w+'" height="'+h+'" fill="#2b2c2e"/><line x1="0" y1="'+(h-4)+'" x2="'+w+'" y2="'+(h-4)+'" stroke="#f2c230" stroke-width="3" stroke-dasharray="18 12"/>');
  function pos(i, y0){ var row = Math.floor(i/COLS), col = i%COLS; if(row%2===1) col = COLS-1-col; return [x0 + col*(W+G), y0 + row*RH]; }
  function box(s, x, y, dashed, i){
    var g = glances(s, P).reduce(function(a,b){return a+b;},0), lines = wrapTxt(s.a, 10);
    var dark = (s.kind==='auto'||s.kind==='wait'), ink = dark ? '#f4f2ec' : '#1d1e20';
    o.push('<g class="fs k-'+s.kind+'"><rect x="'+x+'" y="'+y+'" width="'+W+'" height="80" rx="4" fill="'+(dark?'#3a3b3e':'#f4f2ec')+'" stroke="'+(dashed?'#f2c230':'#f4f2ec')+'" stroke-width="2"'+(dashed?' stroke-dasharray="6 4"':'')+'/>');
    o.push('<text x="'+(x+8)+'" y="'+(y+17)+'" font-size="11" fill="'+(dark?'#f2c230':'#6b5a00')+'" font-weight="700">'+(i!=null?(i+1)+' · ':'')+esc(KIND[s.kind]||s.kind)+(g?' · ≈'+(Math.round(g*10)/10)+'s':'')+'</text>');
    lines.slice(0,3).forEach(function(l, j){ o.push('<text x="'+(x+8)+'" y="'+(y+38+j*16)+'" font-size="13" fill="'+ink+'">'+esc(l)+'</text>'); });
    if(!s.q && s.src) o.push('<text x="'+(x+W-8)+'" y="'+(y+17)+'" font-size="11" text-anchor="end" fill="#ff8a5c">待查证</text>');
    o.push('</g>');
  }
  function arrows(list, y0, col){
    for(var i=0;i<list.length-1;i++){
      var a = pos(i, y0), b = pos(i+1, y0);
      if(a[1]===b[1]){ var dir = b[0]>a[0]?1:-1, x1 = dir>0? a[0]+W+3 : a[0]-3, x2 = dir>0? b[0]-3 : b[0]+W+3;
        o.push('<path d="M'+x1+' '+(a[1]+40)+' L'+x2+' '+(b[1]+40)+' m'+(-6*dir)+' -5 l'+(6*dir)+' 5 l'+(-6*dir)+' 5" stroke="'+col+'" fill="none" stroke-width="2"/>'); }
      else o.push('<path d="M'+(a[0]+W/2)+' '+(a[1]+83)+' L'+(b[0]+W/2)+' '+(b[1]-3)+' m-5 -6 l5 6 l5 -6" stroke="'+col+'" fill="none" stroke-width="2"/>');
    }
  }
  steps.forEach(function(s, i){ var q = pos(i, 22); box(s, q[0], q[1], false, i); }); arrows(steps, 22, '#f4f2ec');
  if(br.length){
    var by = 22 + rows*RH + 26;
    o.push('<text x="'+x0+'" y="'+(by-8)+'" font-size="12" fill="#f2c230">分支 / 可选操作</text>');
    br.forEach(function(s, i){ var q = pos(i, by); box(s, q[0], q[1], true, null); }); arrows(br, by, '#f2c230');
  }
  o.push('</svg>'); return o.join('');
}
function wrapTxt(t, n){ var out=[], cur='', w=0; String(t).split('').forEach(function(c){ var cw = c.charCodeAt(0)<128?0.55:1; if(w+cw>n && cur){ out.push(cur); cur=''; w=0; } cur+=c; w+=cw; }); if(cur) out.push(cur); return out; }

/* —— Mermaid 文本（贴进 Notion / GitHub / Obsidian 可渲染） —— */
function clean(t){ return String(t).replace(/["\[\]{}()<>|#;]/g, ' '); }
function mermaid(sc){
  var r = sc.rec, L = ['flowchart LR'];
  function lab(s){ return (KIND[s.kind]||s.kind)+'：'+clean(s.a); }
  (r.steps||[]).forEach(function(s, i){ var sh = (s.kind==='auto'||s.kind==='wait') ? ['([', '])'] : ['[', ']']; L.push('  S'+i+sh[0]+'"'+lab(s)+'"'+sh[1]); if(i) L.push('  S'+(i-1)+' --> S'+i); });
  (r.branch||[]).forEach(function(s, i){ L.push('  B'+i+'["'+lab(s)+'"]'); L.push((i? '  B'+(i-1) : '  S0')+' -.-> B'+i); });
  (r.exc||[]).forEach(function(e, i){ L.push('  E'+i+'{{"异常：'+clean(e.t)+'"}}'); L.push('  S'+Math.max(0,(r.steps||[]).length-1)+' -.- E'+i); });
  return L.join('\n');
}

/* —— 对比图 —— */
function compareSvg(list){
  var W = 640, rowH = 22*list.length+14, H = 40 + DIMS.length*rowH + 10, cols = ['#f2c230','#f4f2ec','#7fb3a6'], o=[];
  o.push('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="多车型分维度对比" class="cmp">');
  o.push('<rect width="'+W+'" height="'+H+'" fill="#2b2c2e"/>');
  list.forEach(function(sc, j){ o.push('<rect x="'+(150+j*160)+'" y="12" width="14" height="10" fill="'+cols[j]+'"/><text x="'+(170+j*160)+'" y="21" font-size="12" fill="#f4f2ec">'+esc(sysById(sc.sys).name)+'</text>'); });
  DIMS.forEach(function(dm, i){
    var y = 40 + i*rowH;
    o.push('<text x="12" y="'+(y+14)+'" font-size="13" fill="#f4f2ec">'+dm[1]+'</text>');
    list.forEach(function(sc, j){
      var v = sc.d[dm[0]].v, yy = y + j*22;
      o.push('<rect x="150" y="'+yy+'" width="400" height="16" fill="#3a3b3e"/>');
      if(v===null) o.push('<text x="158" y="'+(yy+12)+'" font-size="11" fill="#c9c6be">未评 · '+esc(sc.d[dm[0]].why.slice(0,22))+'</text>');
      else { o.push('<rect x="150" y="'+yy+'" width="'+(400*v/20)+'" height="16" fill="'+cols[j]+'"/>'); o.push('<text x="560" y="'+(yy+12)+'" font-size="12" fill="#f4f2ec">'+v+'/20</text>'); }
    });
    o.push('<line x1="150" y1="'+(y+rowH-6)+'" x2="550" y2="'+(y+rowH-6)+'" stroke="#f2c230" stroke-dasharray="8 6" stroke-width="1"/>');
  });
  o.push('</svg>'); return o.join('');
}

/* —— 状态 —— */
var S = {issue:'第 1 期（样刊）', task:'nav', sys:['ex30','ps2'], P: Object.assign({}, DEF), mm:{}};
function current(){ return S.sys.map(function(id){ return score(id, S.task, S.P, S.mm[id]); }).filter(Boolean); }

function card(sc){
  var s = sysById(sc.sys), t = taskById(sc.task), r = sc.rec;
  var rows = DIMS.map(function(dm){ var x = sc.d[dm[0]]; return '<tr><td>'+dm[1]+'</td><td class="mono">'+(x.v===null?'未评':x.v+'/20')+'</td><td>'+esc(x.why)+'</td></tr>'; }).join('');
  var qs = []; function addQ(lbl, arr){ (arr||[]).forEach(function(x){ var so = src(x.src); qs.push('<li><b>'+esc(lbl)+'</b> '+esc(x.a||x.t)+(x.q?'<br><q lang="en">'+esc(x.q)+'</q>':' <em>（原文未写，待查证）</em>')+(so?' <a href="'+esc(so.url)+'" rel="noopener">来源</a> <span class="small">访问 '+esc(so.access)+'</span>':'')+'</li>'); }); }
  addQ('步骤', r.steps); addQ('分支', r.branch); addQ('语音', r.voice); addQ('异常', r.exc);
  var badge = s.basis==='示例' ? '<span class="tag demo">示例</span>' : '<span class="tag pub">基于公开资料</span>';
  var warn = sc.d.glance.over ? '<p class="warn">估算累计 '+sc.T+' 秒 / 单次 '+sc.mx+' 秒，超过 NHTSA 指南的 12 秒或 2 秒（估算值，非实测）。</p>' : '';
  return '<article class="tcard"><header><h4>'+esc(s.name)+' · '+esc(t.name)+'</h4>'+badge+'<span class="total mono">'+sc.total+'<small>/100 · 评 '+sc.evaluated+'/5 项</small></span></header>'+
    '<p class="small">'+esc(s.ver)+'</p><div class="fw" tabindex="0" role="group" aria-label="流程图，可横向滚动">'+flowSvg(sc, S.P)+'</div>'+warn+(r.gap?'<p class="gap">资料缺口：'+esc(r.gap)+'</p>':'')+
    '<table class="mini"><thead><tr><th>维度</th><th>分</th><th>依据</th></tr></thead><tbody>'+rows+'</tbody></table>'+
    '<dl class="judg"><dt>亮点（判断）</dt><dd>'+esc(r.hl)+'</dd><dt>问题（判断）</dt><dd>'+esc(r.issue)+'</dd><dt>改进建议</dt><dd>'+esc(r.fix)+'</dd></dl>'+
    '<details><summary>原文摘录与来源（'+qs.length+' 条）</summary><ul class="quotes">'+qs.join('')+'</ul></details></article>';
}
function md(list){
  var t = taskById(S.task), L = [];
  L.push('# 座舱交互拆解周刊 · '+S.issue+' · '+t.name, '');
  L.push('> 基于公开资料（用户手册、官方支持页、法规与评测机构公告），作者未实车体验；没写到的项目不等于车上没有。评分对象是「公开资料里能看到的交互」。', '');
  L.push('| 车型 / 系统 | 版本口径 | 总分 | 评了几项 | 步骤 | 视线估算 | 触控目标 | 语音容错 | 异常态 |', '|---|---|---|---|---|---|---|---|---|');
  list.forEach(function(sc){ var s=sysById(sc.sys); L.push('| '+s.name+(s.basis==='示例'?'（示例）':'')+' | '+s.ver+' | '+sc.total+' | '+sc.evaluated+'/5 | '+DIMS.map(function(d){ var v=sc.d[d[0]].v; return v===null?'未评':v; }).join(' | ')+' |'); });
  L.push('');
  list.forEach(function(sc){
    var s = sysById(sc.sys), r = sc.rec;
    L.push('## '+s.name+' · '+t.name, '', '- 场景：'+t.ctx, '- 版本：'+s.ver, '- 口径：'+s.basis, '');
    L.push('### 交互流程', '', FENCE+'mermaid', mermaid(sc), FENCE, '');
    (r.steps||[]).forEach(function(x, i){ var so=src(x.src); L.push((i+1)+'. **'+(KIND[x.kind]||x.kind)+'**：'+x.a+(x.q?' — “'+x.q+'”':'（原文未写，待查证）')+(so?' [来源]('+so.url+')':'')); });
    if(r.branch) { L.push('', '分支：'); r.branch.forEach(function(x){ L.push('- '+x.a+(x.q?' — “'+x.q+'”':'')); }); }
    L.push('', '### 状态与反馈（异常态）', ''); if(!(r.exc||[]).length) L.push('- 所引页面没有写。'); (r.exc||[]).forEach(function(x){ L.push('- '+x.t+(x.q?' — “'+x.q+'”':'')); });
    L.push('', '### 评分', ''); DIMS.forEach(function(d){ var x=sc.d[d[0]]; L.push('- '+d[1]+'：'+(x.v===null?'未评':x.v+'/20')+'（'+x.why+'）'); });
    L.push('- 总分：'+sc.total+'/100（评了 '+sc.evaluated+'/5 项，按已评项平均）', '');
    if(r.gap) L.push('> 资料缺口：'+r.gap, '');
    L.push('### 亮点（判断）', r.hl, '', '### 问题（判断）', r.issue, '', '### 改进建议', r.fix, '');
  });
  L.push('## 来源（访问时间为上海时间）', '');
  var seen = {}; list.forEach(function(sc){ ['steps','branch','voice','exc'].forEach(function(g){ (sc.rec[g]||[]).forEach(function(x){ if(x.src && !seen[x.src]){ seen[x.src]=1; var so=src(x.src); L.push('- '+so.title+'：'+so.url+'（访问 '+so.access+'）'); } }); }); });
  L.push('', '## 参数（建议值）', '', '视线估算：点按 '+S.P.tap+' 秒、查找后点按 '+S.P.find+' 秒、输入文字每次看屏 '+S.P.type+' 秒、拖动 '+S.P.drag+' 秒、实体键 '+S.P.physical+' 秒；语音和系统自动不计。触控目标对照 '+S.P.thr+' mm。这些是作者设定的估算参数，不是实测。');
  return L.join('\n');
}
function json(list){ return JSON.stringify({issue:S.issue, task:S.task, params:S.P, targetMm:S.mm, basis:'基于公开资料；示例项已标注', results:list.map(function(sc){ return {system:sc.sys, total:sc.total, evaluated:sc.evaluated, dims:Object.keys(sc.d).reduce(function(a,k){ a[k]=sc.d[k].v; return a; },{}), steps:sc.n, glanceSec:sc.T, maxGlanceSec:sc.mx}; })}, null, 1); }

function render(){
  var list = current(), t = taskById(S.task);
  $('#tdSum').textContent = S.issue+' · '+t.name+' · '+list.length+' 个系统 · '+list.map(function(sc){ return sysById(sc.sys).name+' '+sc.total; }).join(' / ');
  $('#o-card').innerHTML = list.length ? list.map(card).join('') : '<p>至少选一个系统。</p>';
  $('#o-cmp').innerHTML = list.length ? compareSvg(list)+'<p class="small">未评的维度不进总分；总分 = 已评维度平均 × 5。</p>' : '';
  $('#o-md').textContent = md(list);
  $('#o-src').innerHTML = '<ul class="quotes">'+DATA.regs.map(function(g){ var so=src(g.src); return '<li><b>'+esc(g.name)+'</b>：'+esc(g.zh)+'<br><q>'+esc(g.q)+'</q> <a href="'+esc(so.url)+'" rel="noopener">来源</a> <span class="small">访问 '+esc(so.access)+'</span></li>'; }).join('')+'</ul>';
}
function dl(name, text, type){ var b = new Blob([text], {type:type}); var a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = name; document.body.appendChild(a); a.click(); setTimeout(function(){ URL.revokeObjectURL(a.href); a.remove(); }, 500); }
function bind(){
  var f = $('#tdForm'); if(!f) return;
  f.addEventListener('input', function(){
    S.task = (f.querySelector('input[name=task]:checked')||{}).value || 'nav';
    S.sys = $$('input[name=sys]:checked', f).map(function(x){ return x.value; });
    S.issue = $('#issue').value || '第 1 期';
    ['tap','find','type','drag','thr'].forEach(function(k){ var v = parseFloat($('#p-'+k).value); if(!isNaN(v) && v>0) S.P[k] = v; });
    $$('input[data-mm]', f).forEach(function(x){ S.mm[x.dataset.mm] = x.value.trim(); });
    render();
  });
  $('#dlMd').addEventListener('click', function(){ dl('cockpit-teardown-'+S.task+'.md', md(current()), 'text/markdown;charset=utf-8'); });
  $('#dlJson').addEventListener('click', function(){ dl('cockpit-teardown-'+S.task+'.json', json(current()), 'application/json'); });
  var tabs = $$('.out-tabs [role=tab]');
  function sel(i){ tabs.forEach(function(b, j){ b.setAttribute('aria-selected', i===j?'true':'false'); b.tabIndex = i===j?0:-1; $('#'+b.getAttribute('aria-controls')).hidden = i!==j; }); }
  tabs.forEach(function(b, i){
    b.addEventListener('click', function(){ sel(i); });
    b.addEventListener('keydown', function(e){ if(e.key==='ArrowRight'||e.key==='ArrowLeft'){ e.preventDefault(); var j = (i + (e.key==='ArrowRight'?1:-1) + tabs.length) % tabs.length; sel(j); tabs[j].focus(); } });
  });
  render();
}
$$('img[data-img]').forEach(function(im){ var d = (window.IMG||{})[im.dataset.img]; if(d) im.src = d; });
(function(){
  var root = $('#branch'); if(!root) return;
  var NOTE = window.BRANCH_NOTE || {};
  var btns = $$('.tabs button[data-b]', root), cur = 'n', timer = null;
  function show(b){ cur = b; btns.forEach(function(x){ var on = x.dataset.b===b; x.classList.toggle('on', on); x.setAttribute('aria-selected', on?'true':'false'); });
    $$('.e', root).forEach(function(e){ e.classList.toggle('on', e.classList.contains(b)); });
    $$('.nd', root).forEach(function(n){ var k = n.dataset.n, on = $$('.e.'+b, root).some(function(e){ return e.dataset.a===k || e.dataset.b===k; }); n.classList.toggle('on', on); });
    $('#branchNote').textContent = NOTE[b] || ''; }
  btns.forEach(function(x){ x.addEventListener('click', function(){ show(x.dataset.b); }); });
  var sb = $('#stepBtn'); if(sb) sb.addEventListener('click', function(){
    var es = $$('.e.'+cur, root), i = 0; clearInterval(timer); $$('.e', root).forEach(function(e){ e.classList.remove('on'); });
    timer = setInterval(function(){ if(i>=es.length){ clearInterval(timer); return; } es[i++].classList.add('on'); }, 450); });
  show('n');
})();
var lastCols = window.innerWidth < 640; window.addEventListener('resize', function(){ var c = window.innerWidth < 640; if(c !== lastCols){ lastCols = c; render(); } });
window.TD = {score:score, mermaid:mermaid, md:md, json:json, current:current, state:S, render:render, flowSvg:flowSvg, DEF:DEF};
bind();
})();
