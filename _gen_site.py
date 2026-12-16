# -*- coding: utf-8 -*-
import json, html, base64, sys, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from _content import R as RAW_REPOS, EXCLUDED
from _sections import S, RISKS, MODELS, EXTRA
import _data
E = html.escape
C = dict(asph="#2b2c2e", asph2="#1f2022", lane="#f4f2ec", yel="#f2c230", ink="#1d1e20", muted="#5b5c5f", rule="#c9c6be", ok="#2f6b3a", lim="#b4441b", sign="#1f5c3d")
MONO = "JetBrains Mono,DejaVu Sans Mono,Consolas,ui-monospace,monospace"
SANS = "PingFang SC,Noto Sans SC,Noto Sans CJK SC,Microsoft YaHei,sans-serif"
def J(p):
    f = ROOT/p
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
RAWJ = J("samples/raw-info.json"); RAWI = {x["name"]: x for x in RAWJ["candidates"]}
T1 = J("trials/t1_out.json"); T2 = J("trials/t2_out.json"); T3 = J("trials/t3_out.json"); T4 = J("trials/t4_out.json")
T1S, T2S, T3S, T4S = T1.get("summary", {}), T2.get("summary", {}), T3.get("summary", {}), T4.get("summary", {})
ROUNDS = J("iterations/rounds.json") or []
DATA = _data.build()

repos = []
for r in RAW_REPOS:
    name, fit, collab, track, maint, status, mech, borrow, where, ev, cmd, ctrl, lic_note = r
    ri = RAWI[name]
    repos.append(dict(name=name, sha=ri["sha"][:7], full_sha=ri["sha"], date=ri["commit_date"][:10], stars=ri["stars"], lic=ri["license"] or "见仓库说明", lic_note=lic_note,
                      fit=fit, collab=collab, track=track, maint=maint, score=fit+collab+track+maint, status=status, mech=mech, borrow=borrow, where=where, ev=ev, cmd=cmd, ctrl=ctrl, archived=bool(ri.get("archived"))))
repos.sort(key=lambda x: (-x["score"], -x["stars"]))
for i, r in enumerate(repos, 1): r["rank"] = i
(ROOT/"samples"/"ranked-repos.json").write_text(json.dumps(repos, ensure_ascii=False, indent=1), encoding="utf-8")

def wrap(t, n):
    toks = re.findall(r'[A-Za-z0-9_.\-/+:()=×]+ ?|.', t)
    out, cur, w = [], "", 0.0
    for tk in toks:
        tw = sum(0.56 if ord(c) < 128 else 1 for c in tk)
        if w + tw > n and cur: out.append(cur.rstrip()); cur, w = "", 0.0
        cur += tk; w += tw
    if cur: out.append(cur.rstrip())
    return out

def repo_svg(r):
    lanes = [x.split("：", 1)[-1] for x in r["where"].split(" / ")]
    heads = ["采集", "拆解", "可视化", "发布"]
    st_col = C["ok"] if r["status"] == "实测通过" else (C["lim"] if r["status"] == "实测受限" else C["muted"])
    g = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 300" role="img" aria-label="{E(r["name"])} 在拆解周刊中的位置" font-family="{SANS}">',
         f'<rect width="720" height="300" fill="{C["lane"]}"/>', f'<rect x="0" y="0" width="720" height="48" fill="{C["asph"]}"/>',
         f'<line x1="0" y1="44" x2="720" y2="44" stroke="{C["yel"]}" stroke-width="4" stroke-dasharray="22 14"/>',
         f'<rect x="14" y="10" width="44" height="26" rx="4" fill="{C["lane"]}"/><text x="36" y="28" fill="{C["ink"]}" font-size="14" font-weight="700" text-anchor="middle" font-family="{MONO}">{r["rank"]:02d}</text>',
         f'<text x="70" y="29" fill="{C["lane"]}" font-size="15" font-weight="700" font-family="{MONO}">{E(r["name"])}</text>',
         f'<text x="706" y="29" fill="#cfccc4" font-size="12" text-anchor="end" font-family="{MONO}">{r["sha"]} · {r["date"]}</text>']
    for k in range(4):
        x = 18 + k * 176
        g.append(f'<rect x="{x}" y="66" width="156" height="104" fill="#fff" stroke="{C["ink"]}" stroke-width="1.5" rx="6"/>')
        g.append(f'<rect x="{x}" y="66" width="156" height="22" fill="{C["sign"]}" rx="6"/><rect x="{x}" y="80" width="156" height="8" fill="{C["sign"]}"/>')
        g.append(f'<text x="{x+10}" y="82" fill="#fff" font-size="12" font-weight="700">{k+1} {heads[k]}</text>')
        for j, ln in enumerate(wrap(lanes[k] if k < len(lanes) else "—", 11)[:4]):
            g.append(f'<text x="{x+10}" y="{108+j*17}" fill="{C["ink"]}" font-size="12">{E(ln)}</text>')
        if k < 3: g.append(f'<path d="M{x+159} 118 l12 0 m-5 -5 l5 5 l-5 5" stroke="{C["ink"]}" fill="none" stroke-width="1.6"/>')
    cx = 18
    for c in r["ctrl"]:
        w = 14 + sum(7.4 if ord(ch) < 128 else 12 for ch in c)
        g.append(f'<rect x="{cx}" y="184" width="{w:.0f}" height="22" fill="{C["yel"]}" rx="2"/>')
        g.append(f'<text x="{cx+7}" y="199" fill="{C["ink"]}" font-size="12" font-family="{MONO}">{E(c)}</text>')
        cx += w + 8
    bx = 18
    for lab, v, mx in [("适配", r["fit"], 40), ("协同", r["collab"], 30), ("追踪", r["track"], 20), ("维护", r["maint"], 10)]:
        g.append(f'<text x="{bx}" y="232" fill="{C["muted"]}" font-size="11">{lab} {v}/{mx}</text>')
        g.append(f'<rect x="{bx}" y="240" width="120" height="8" fill="#dedbd3"/><rect x="{bx}" y="240" width="{120*v/mx:.0f}" height="8" fill="{C["asph"]}"/>')
        bx += 140
    g.append(f'<text x="590" y="250" fill="{C["ink"]}" font-size="26" font-weight="700" font-family="{MONO}">{r["score"]}</text>')
    g.append(f'<rect x="560" y="262" width="142" height="26" fill="{st_col}" rx="13"/>')
    g.append(f'<text x="631" y="280" fill="#fff" font-size="13" font-weight="700" text-anchor="middle">{E(r["status"])}</text>')
    g.append(f'<text x="18" y="282" fill="{C["muted"]}" font-size="11">★{r["stars"]:,} · {E(r["lic"])}</text>')
    g.append('</svg>')
    return "\n".join(g)
for r in repos: (ROOT/"diagrams"/f"repo-{r['rank']:02d}.svg").write_text(repo_svg(r), encoding="utf-8")

NODES = {"in":(20,150,"选任务·车型|抓公开资料"),"gen":(170,150,"remote LLM|翻译与摘要初稿"),"human":(320,150,"人拆步骤|写判断"),
         "chk":(500,150,"来源账本|引文整页回查"),"gate":(660,150,"interrupt|发布前人审"),"out":(820,150,"导出|卡片·MD·对比图"),
         "local":(170,40,"fallback|只出原文事实表"),"regen":(500,270,"只重做|被退回的条目")}
EDGES = [("in","gen","n r"),("gen","human","n r"),("human","chk","n t r"),("chk","gate","n t r"),("gate","out","n t r"),
         ("in","local","t"),("local","human","t"),("gate","regen","r"),("regen","chk","r")]
NOTE = {"n":"正常执行：抓到原文 → 模型给翻译和摘要初稿 → 人拆步骤、写判断 → 脚本整页回查引文 → 人审后导出卡片和 Markdown。",
        "t":"模型超时：跳过翻译摘要，直接用原文生成事实表（步骤和异常的英文原句），人照原文写中文；发布不受影响，只是慢一点。",
        "r":"人工退回：审稿发现某条引文对不上或判断越界，只重做那一条，再跑一次回查，其他条目保留。"}
def branch_svg():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 340" role="img" aria-label="正常执行 / 模型超时 / 人工退回 三分支总图" class="branch-svg" font-family="{SANS}">',
         f'<rect width="960" height="340" fill="{C["asph"]}"/>', f'<line x1="0" y1="330" x2="960" y2="330" stroke="{C["yel"]}" stroke-width="3" stroke-dasharray="22 14"/>']
    for a, b, cls in EDGES:
        x1, y1, _ = NODES[a]; x2, y2, _ = NODES[b]
        if a == "local": X1, Y1, X2, Y2 = x1+120, y1+20, x2+60, y2
        elif a == "in" and b == "local": X1, Y1, X2, Y2 = x1+60, y1, x2, y2+20
        elif a == "gate" and b == "regen": X1, Y1, X2, Y2 = x1+60, y1+40, x2+120, y2+20
        elif a == "regen": X1, Y1, X2, Y2 = x1+60, y1, x2+60, y2+40
        else: X1, Y1, X2, Y2 = x1+120, y1+20, x2, y2+20
        o.append(f'<line class="e {cls}" data-a="{a}" data-b="{b}" x1="{X1}" y1="{Y1}" x2="{X2}" y2="{Y2}" stroke="#6a6b6e" stroke-width="2"/>')
    for k, (x, y, t) in NODES.items():
        o.append(f'<g class="nd" data-n="{k}"><rect x="{x}" y="{y}" width="120" height="40" fill="{C["lane"]}" stroke="{C["lane"]}" stroke-width="1.6" rx="4"/>')
        for j, ln in enumerate(t.split("|")[:2]):
            o.append(f'<text x="{x+60}" y="{y+17+j*15}" font-size="{11 if j == 0 else 12}" text-anchor="middle" fill="{C["ink"]}" font-weight="{700 if j == 0 else 400}">{E(ln)}</text>')
        o.append('</g>')
    o.append('</svg>')
    return "".join(o)
(ROOT/"diagrams"/"branch-flows.svg").write_text(branch_svg(), encoding="utf-8")

def score_chart():
    h = 26 * len(repos) + 30
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {h}" role="img" aria-label="20 个项目加权得分" font-family="{SANS}"><rect width="760" height="{h}" fill="{C["lane"]}"/>']
    for i, r in enumerate(repos):
        y = 14 + i * 26
        col = C["ok"] if r["status"] == "实测通过" else C["asph"]
        o.append(f'<text x="250" y="{y+13}" font-size="12" text-anchor="end" fill="{C["ink"]}" font-family="{MONO}">{E(r["name"])}</text>')
        o.append(f'<rect x="260" y="{y}" width="{r["score"]*4.4:.0f}" height="16" fill="{col}"/><text x="{266+r["score"]*4.4:.0f}" y="{y+13}" font-size="12" fill="{C["ink"]}" font-family="{MONO}">{r["score"]}</text>')
    o.append('</svg>'); return "".join(o)

for k, f in [("hero", "assets/hero-sm.jpg"), ("desk", "assets/desk-sm.jpg"), ("cockpit", "assets/cockpit-sm.jpg")]:
    b = base64.b64encode((ROOT/f).read_bytes()).decode()
    (ROOT/f"assets-data-{k}.js").write_text(f'window.IMG=window.IMG||{{}};window.IMG["{k}"]="data:image/jpeg;base64,{b}";\n')
(ROOT/"branch-note.js").write_text("window.BRANCH_NOTE=" + json.dumps(NOTE, ensure_ascii=False) + ";\n")

def blocks(bs):
    o = []
    for b in bs:
        t = b[0]
        if t == "h3": o.append(f"<h3>{E(b[1])}</h3>")
        elif t == "p": o.append(f"<p>{E(b[1])}</p>")
        elif t == "note": o.append(f'<p class="note">{E(b[1])}</p>')
        elif t in ("ul", "ol"): o.append(f"<{t}>" + "".join(f"<li>{E(x)}</li>" for x in b[1]) + f"</{t}>")
        elif t == "table": o.append('<div class="tw"><table class="ledger"><thead><tr>' + "".join(f"<th>{E(h)}</th>" for h in b[1]) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{E(c)}</td>" for c in row) + "</tr>" for row in b[2]) + "</tbody></table></div>")
    return "".join(o)
def H(s): return f'<header class="sh"><span class="no">{s["no"]}</span><div><h2>{E(s["title"])}</h2><p class="lead">{E(s["lead"])}</p></div></header>'
def stcls(s): return {"实测通过": "ok", "实测受限": "lim"}.get(s, "doc")
def pg(inner, sid): return f'<section class="pg" id="{sid}">{inner}</section>'

UNIFIED = dict(task="把「某款车 · 某个任务」的公开资料做成一期可复查的拆解卡：抓原文并存副本 → 抽出步骤、状态和异常 → 回查引文 → 画流程图 → 评分并出对比图和分享卡 → 发布，原文改版时能定位到受影响的条目。",
    deliver=["来源副本 + 访问时间 + 内容哈希", "结构化记录（步骤 / 分支 / 语音 / 异常，每条带原句）", "流程图（文本可再渲染）", "评分卡 + 对比图 + 1080×1440 分享卡", "Markdown 成稿"],
    passc=["每条事实都能在原网页或保存副本里找到原句", "缺资料的地方标「待查证」，不补写", "估算参数公开、可改", "中文排版不溢出、不缺字", "不含车标、截图和他人素材"])

def verify_html():
    rows = [
        ["GitHub 20 个项目", f"repo: 精确检索 + listCommits，{RAWJ.get('queried_from','')}–{RAWJ.get('queried_to','')[11:]}（上海时间）", "samples/raw-info.json、verified-repos.json"],
        ["拆解数据", f"{len(DATA['records'])} 条记录（2 款车 × 5 任务 + 示例 5 条），{len(DATA['sources'])} 个来源页面", "samples/teardown-data.json"],
        ["引文回查（t3）", f"{T3S.get('quotes',0)} 条引文：保存副本 {T3S.get('in_saved',0)}/{T3S.get('quotes',0)}；重新抓到的 {T3S.get('fresh_ok',0)}/{T3S.get('sources',0)} 个来源里 {T3S.get('in_any_fresh',0)}/{T3S.get('fresh_checked',0)}", "trials/t3_out.json、samples/source-ledger.json"],
        ["流程图（t1）", f"mermaid 渲染 {T1S.get('rendered',0)}/{T1S.get('records',0)}，节点数一致 {T1S.get('nodesMatch',0)}/{T1S.get('records',0)}，{T1S.get('labelsChecked',0)} 个标签超框 {T1S.get('clipped',0)}", "trials/t1_out.json"],
        ["拆解卡（t2）", f"右边缘溢出像素 {T2S.get('edgePxV1','-')} → {T2S.get('edgePxV2','-')}；TTC 直接使用：{'可以' if T2S.get('ttcAccepted') else '报错'}", "trials/t2_out.json"],
        ["生成器（t4）", f"{T4S.get('passed','-')}/{T4S.get('checks','-')} 项通过；axe：" + "、".join(f"{k} {v}" for k, v in (T4S.get('axe') or {}).items()), "trials/t4_out.json"],
    ]
    return ('<div class="tw"><table class="ledger"><thead><tr><th>检查</th><th>结果</th><th>文件</th></tr></thead><tbody>' + "".join("<tr>" + "".join(f"<td>{E(c)}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>" +
        "<h3>证据口径</h3><ul>" + "".join(f"<li>{E(x)}</li>" for x in [
            "所有拆解都基于公开资料（车企在线手册和支持页、Federal Register、工信部、新华社、Euro NCAP），作者没有实车体验，页面里没有「实测」「试驾」的车辆结论。",
            "「实测通过」只指开源工具在本机跑过（t1–t4），不指车辆。",
            "视线离路时长是估算：点按 1.0 秒、查找后点按 1.5 秒、输入文字每次看屏 1.2 秒（默认看 5 次）、拖动 1.3 秒；这些是作者设定的参数，可在生成器里改。",
            "评分对象是公开资料里能看到的交互；手册没写的异常记 0 分并注明，不等于车上没有。",
            "Tesla 手册页 webFetch 超时、curl 返回 403，本期没有收录；Volvo 支持页 curl 返回 403，只能用 07:23–07:24 保存的副本回查。",
            "价格、阈值、成功线和止损线都是建议值；薪资区间是推断。",
            "3 张场景图为 AI 生成，无品牌、无车标；流程图和线框都是自绘。",
            "没有发帖、上架、私信或联系任何人；没有打开小红书。"]) + "</ul>")

def page():
    sec = {s["id"]: s for s in S}
    rows = "".join(f'<tr class="{"hot" if r["rank"]<=3 else ""}"><td class="n">{r["rank"]:02d}</td><td><a href="#r{r["rank"]:02d}">{E(r["name"])}</a><br><span class="small">★{r["stars"]:,} · {E(r["lic"])}</span></td><td class="mono">{r["sha"]}<br><span class="small">{r["date"]}</span></td><td class="mono"><b>{r["score"]}</b></td><td><span class="st st-{stcls(r["status"])}">{E(r["status"])}</span></td><td>{E(r["mech"])}</td></tr>' for r in repos)
    cards = "".join(f'<article class="card" id="r{r["rank"]:02d}"><img src="diagrams/repo-{r["rank"]:02d}.svg" alt="{E(r["name"])} 在拆解周刊中的位置：{E(r["where"])}" width="720" height="300" loading="lazy"><dl><dt>仓库</dt><dd><a href="https://github.com/{r["name"]}">github.com/{E(r["name"])}</a> · <a href="https://github.com/{r["name"]}/commit/{r["full_sha"]}">commit {r["sha"]}</a></dd><dt>核心机制</dt><dd>{E(r["mech"])}</dd><dt>能借给周刊什么</dt><dd>{E(r["borrow"])}</dd><dt>证据</dt><dd>{E(r["ev"])}</dd>' + (f'<dt>许可</dt><dd>{E(r["lic_note"])}</dd>' if r["lic_note"] else '') + f'<dt>试跑指令</dt><dd><code>{E(r["cmd"])}</code></dd></dl></article>' for r in repos)
    gh = sec["github"]
    gh_html = H(gh) + f'''
<div class="unified"><h3>统一样题</h3><p>{E(UNIFIED["task"])}</p>
<div class="two"><div><h4>交付物</h4><ul>{"".join(f"<li>{E(x)}</li>" for x in UNIFIED["deliver"])}</ul></div>
<div><h4>通过标准</h4><ol>{"".join(f"<li>{E(x)}</li>" for x in UNIFIED["passc"])}</ol></div></div>
<ul class="small"><li>查询方式：按流程图与状态（mermaid / xstate / drawio / excalidraw / tldraw）、来源采集与存档（trafilatura / markitdown / ArchiveBox / changedetection.io / Zotero）、卡片与图表（satori / echarts / vega-lite）、车辆领域（COVESA VSS）、发布（quartz / mkdocs-material / vitepress / astro）、自有素材处理（whisper.cpp / PySceneDetect）列候选，用 repo: 精确核验 Stars、许可证和归档状态，再用 listCommits 取最新 commit。</li><li>候选 30 个，实纳 20 个。排除 10 个：<ul>{"".join(f"<li>{E(k)}：{E(v)}</li>" for k, v in EXCLUDED.items())}</ul></li><li>评分：业务适配 40 + 协同 30 + 运行追踪恢复 20 + 维护许可 10；Stars 只在同分时排序。「协同」指拆解数据能不能直接喂给这个工具；「追踪恢复」指能不能重跑、能不能定位到具体条目；许可证限制扣在「维护许可」。</li></ul></div>
<h3>加权得分</h3><div class="chart">{score_chart()}</div>
<h3>排名总表</h3>
<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>项目</th><th>commit</th><th>得分</th><th>状态</th><th>核心机制</th></tr></thead><tbody>{rows}</tbody></table></div>
<h3>三分支总图：做一期拆解</h3>
<div class="branch" id="branch"><div class="tabs" role="tablist" aria-label="分支">
<button class="on" data-b="n" role="tab" aria-selected="true">正常执行</button><button data-b="t" role="tab" aria-selected="false">模型超时</button><button data-b="r" role="tab" aria-selected="false">人工退回</button></div>
<div class="tabs"><button class="step" id="stepBtn" type="button">逐步播放 ▸</button></div>
<div class="svgwrap">{branch_svg()}</div>
<p id="branchNote" class="note" aria-live="polite"></p></div>
<h3>Top 3 试跑结果（另补测网页工具）</h3>
<div class="tw"><table class="ledger"><thead><tr><th class="n">#</th><th>项目</th><th>做了什么</th><th>结果</th></tr></thead><tbody>
<tr><td class="n">01</td><td>mermaid-js/mermaid {E(T1.get("mermaid",""))}</td><td>页面的 TD.mermaid() 把 15 条拆解记录转成 flowchart 文本，在 Chrome 里逐条 render，统计节点数和标签是否超框；再喂一段没清洗括号和引号的文本做反向对照</td><td><span class="st st-ok">实测通过</span> 渲染 {T1S.get("rendered")}/{T1S.get("records")}，节点数与数据一致 {T1S.get("nodesMatch")}/{T1S.get("records")}，{T1S.get("labelsChecked")} 个标签超框 {T1S.get("clipped")}；中位 {T1S.get("msMedian")} ms / 张（第一张 {T1S.get("msMax")} ms）。反向对照报语法错误，说明标签里的方括号和引号必须清洗。</td></tr>
<tr><td class="n">02</td><td>adbar/trafilatura {E(T3.get("trafilatura","2.4.0"))}</td><td>来源账本：14 个来源重新 curl 抓 HTML，trafilatura 抽正文并算哈希，逐条核对 {T3S.get("quotes")} 条引文；没抽到的再查 baseline 和整页文本</td><td><span class="st st-ok">实测通过</span> 保存副本 {T3S.get("in_saved")}/{T3S.get("quotes")}；重新抓到 {T3S.get("fresh_ok")}/{T3S.get("sources")} 个来源（Volvo 5 页 curl 返回 403），其中 {T3S.get("in_any_fresh")}/{T3S.get("fresh_checked")} 条找到。只看抽出的正文只有 {T3S.get("in_fresh")} 条：Polestar 页面的「Note」提示框和脚注被丢掉了。trafilatura.fetch_url 在本机返回空，改用 curl 抓取。</td></tr>
<tr><td class="n">03</td><td>vercel/satori {E(T2.get("satori",""))}</td><td>用页面算出的评分排一张 1080×1440 拆解卡；测 TTC 字体、不支持的 CSS、右边缘溢出</td><td><span class="st st-ok">实测通过</span> 首次 {T2S.get("firstRenderMs")} ms、{T2S.get("svgKB")} KB，文字全部转成路径。直接用系统的 NotoSansCJK .ttc 报「Unsupported OpenType signature ttcf」，用 fontTools 取出简体字面后通过；第一版右侧溢出（边缘非底色像素 {T2S.get("edgePxV1")}），改 border-box 后为 {T2S.get("edgePxV2")}。display:grid 不报错，但不等于支持。</td></tr>
<tr><td class="n">+</td><td>本页评分卡生成器 + axe-core</td><td>3 个系统 × 5 个任务全部打分，检查分数与手算一致、Markdown 含来源和 mermaid 代码块、下载、键盘切换、改参数后分数变化、手机宽度</td><td><span class="st st-ok">实测通过</span> {T4S.get("passed","-")}/{T4S.get("checks","-")}；axe 违规：{"、".join(f"{k} {v}" for k, v in (T4S.get("axe") or {}).items())}（反向对照的那条说明检测有效）。</td></tr>
</tbody></table></div>
<p class="note">最值得移植的一项机制：<b>引文整页回查</b>。每条事实存原句、链接和访问时间，发布前用脚本回到原网页找这句话；抽正文的工具会把提示框和脚注当噪声去掉，异常条件又常写在这些地方，所以要查整页。座舱 HMI 的需求评审、竞品分析也能这样做：结论后面跟原句，改版时脚本告诉你哪条要重看。</p>
<h3>逐项图解与试跑指令</h3><div class="cards">{cards}</div>
'''
    risks_html = H(dict(no="07", title="20 项风险：方向 16 × HMI 主线", lead="每一项给出本方向的做法，以及在 HMI 主线工作里的对应。")) + '<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>风险</th><th>本方向做法</th><th>HMI 主线对照</th></tr></thead><tbody>' + "".join(f'<tr><td class="n">{i+1:02d}</td><td><b>{E(a)}</b></td><td>{E(b)}</td><td>{E(c)}</td></tr>' for i, (a, b, c) in enumerate(RISKS)) + '</tbody></table></div>'
    models_html = H(dict(no="08", title="20 个思维模型核对", lead="逐项对照网站内容；原清单缺少证据和版本方面的模型，补充 6 个。")) + '<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>模型</th><th>在方向 16 的落点</th><th>在哪里看</th></tr></thead><tbody>' + "".join(f'<tr><td class="n">{i+1:02d}</td><td><b>{E(a)}</b></td><td>{E(b)}</td><td>{E(c)}</td></tr>' for i, (a, b, c) in enumerate(MODELS)) + '</tbody></table></div><h3>补充模型</h3><ul>' + "".join(f"<li><b>{E(a)}</b>：{E(b)}</li>" for a, b in EXTRA) + '</ul>'
    rounds_html = H(dict(no="09", title="去 AI 味：5 轮迭代记录", lead="每轮写发现、改动和检查结果。原始记录见 iterations/ROUND_LOG.md。")) + '<ol class="rounds">' + "".join(f'<li><b>R{x["r"]} · {E(x["title"])}</b><p>发现：{E(x["found"])}</p><p>改动：{E(x["change"])}</p><p class="mono small">检查：{E(x["check"])} → {E(x["result"])}</p></li>' for x in ROUNDS) + '</ol>'
    tasks = "".join(f'<label class="opt"><input type="radio" name="task" value="{t["id"]}"{" checked" if i == 0 else ""}> {E(t["name"])} <span class="small">（{E(t["ctx"])}）</span></label>' for i, t in enumerate(DATA["tasks"]))
    syss = "".join(f'<label class="opt"><input type="checkbox" name="sys" value="{s["id"]}"{" checked" if s["id"] != "demo" else ""}> {E(s["name"])} <span class="tag {"demo" if s["basis"] == "示例" else "pub"}">{E(s["basis"])}</span></label>' for s in DATA["systems"])
    mms = "".join(f'<label class="num">{E(s["name"])} 触控目标 <input type="number" min="1" max="60" step="0.5" data-mm="{s["id"]}" placeholder="未知" aria-label="{E(s["name"])} 触控目标尺寸（毫米）"> mm</label>' for s in DATA["systems"])
    tool_html = f'''<header class="sh"><span class="no">05</span><div><h2>拆解评分卡生成器</h2><p class="lead">选任务和车型，按步骤数、视线离路估算、触控目标尺寸、语音容错、异常态五个维度打分，生成一期拆解卡、对比图和可下载的 Markdown（含 mermaid 流程图）。数据来自公开手册，每条都附原文和访问时间；「示例车机」是虚构数据。全部在浏览器本地运行。</p></div></header>
<div class="gen">
<form id="tdForm" onsubmit="return false">
<label class="num wide">期号 <input type="text" id="issue" value="第 1 期（样刊）" maxlength="30"></label>
<fieldset><legend>① 任务</legend>{tasks}</fieldset>
<fieldset><legend>② 车型 / 系统</legend>{syss}</fieldset>
<fieldset><legend>③ 估算参数（建议值，可改）</legend>
<label class="num">点按 <input type="number" id="p-tap" value="1.0" min="0.1" max="5" step="0.1"> 秒</label>
<label class="num">查找后点按 <input type="number" id="p-find" value="1.5" min="0.1" max="5" step="0.1"> 秒</label>
<label class="num">输入每次看屏 <input type="number" id="p-type" value="1.2" min="0.1" max="5" step="0.1"> 秒</label>
<label class="num">拖动 <input type="number" id="p-drag" value="1.3" min="0.1" max="5" step="0.1"> 秒</label>
<label class="num">触控目标对照 <input type="number" id="p-thr" value="12" min="1" max="40" step="0.5"> mm</label>
{mms}
<p class="small">公开资料没有触控尺寸，留空就记「未评」。视线时长对照 NHTSA 指南的单次 2 秒、累计 12 秒。</p></fieldset>
</form>
<div class="gen-out">
<p class="mono small" id="tdSum" aria-live="polite"></p>
<div class="out-tabs" role="tablist" aria-label="生成结果">
<button role="tab" id="tab-card" aria-controls="o-card" aria-selected="true">拆解卡</button><button role="tab" id="tab-cmp" aria-controls="o-cmp" aria-selected="false" tabindex="-1">对比图</button><button role="tab" id="tab-md" aria-controls="o-md" aria-selected="false" tabindex="-1">Markdown</button><button role="tab" id="tab-src" aria-controls="o-src" aria-selected="false" tabindex="-1">法规路况</button></div>
<div class="panel" id="o-card" role="tabpanel" aria-labelledby="tab-card"></div>
<div class="panel" id="o-cmp" role="tabpanel" aria-labelledby="tab-cmp" hidden></div>
<pre class="panel md" id="o-md" role="tabpanel" aria-labelledby="tab-md" tabindex="0" hidden></pre>
<div class="panel" id="o-src" role="tabpanel" aria-labelledby="tab-src" hidden></div>
<div class="dlbar"><button type="button" class="btn" id="dlMd">下载 Markdown</button><button type="button" class="btn ghost" id="dlJson">下载 JSON</button></div>
</div></div>
<h3 id="sample">样刊输出（示例）</h3>
<p class="small">左：satori 用上面的评分排出的 1080×1440 分享卡（trials/t2_satori.mjs）；右：mermaid 渲染的 Polestar 2 OTA 流程（trials/t1_mermaid.mjs）。两张都是本机生成的 SVG，数据基于公开资料。</p>
<div class="samples"><figure><img src="media/card-nav.svg" alt="拆解卡示例：导航设目的地，Volvo EX30 20 分，Polestar 2 59 分，基于公开资料" width="1080" height="1440" loading="lazy"><figcaption>拆解卡 · 3:4</figcaption></figure>
<figure class="mm"><img src="media/mermaid-ps2-ota.svg" alt="Polestar 2 OTA 通知与安装流程图，含 7 种异常" loading="lazy"><figcaption>mermaid 流程图 · Polestar 2 OTA</figcaption></figure></div>'''
    toc = "".join(f'<a href="#{a}">{b}</a>' for a, b in [("tool","05 生成器"),("sample","样刊"),("brief","01 需求"),("salary","02 年薪"),("github","03 GitHub"),("principles","04 七问"),("scale","06 百倍"),("risks","07 风险"),("models","08 模型"),("rounds","09 迭代"),("verify","10 验证")])
    n_pass = sum(1 for r in repos if r["status"] == "实测通过")
    hero = f'''<section id="top" class="hero"><div class="hero-txt"><p class="kicker"><span>SIDEBIZ · 16</span>COCKPIT TEARDOWN WEEKLY</p>
<h1>同一个任务，<br><span class="nw">两台车差<span class="hl">几步</span></span></h1>
<p>一份每周一期的座舱交互拆解：每期挑一个任务（导航、空调、语音、泊车、OTA），对比两款车的公开手册，画流程、列异常、按五个维度打分，每条结论附原文和访问时间。<b>基于公开资料，作者没有实车体验</b>，所以这里没有「实测」「试驾」。</p>
<ul class="facts"><li><b>{T3S.get("quotes",0)}</b><span>条原文引用<br>脚本回查 {T3S.get("in_saved",0)}/{T3S.get("quotes",0)}（t3）</span></li><li><b>{T3S.get("quotes",0)-T3S.get("in_fresh",0)-(T3S.get("quotes",0)-T3S.get("fresh_checked",0))}</b><span>处引用（2 句原文）<br>被正文抽取丢掉</span></li><li><b>20</b><span>个 GitHub 项目<br>{n_pass} 个本机实测</span></li></ul>
<nav class="toc" aria-label="目录">{toc}</nav></div>
<figure class="hero-img"><img data-img="hero" alt="AI 生成示意图：沥青路面上放着一张手绘车机线框图" width="1280" height="720"><figcaption>示意图（AI 生成，无品牌）</figcaption></figure></section>'''
    body = [hero, pg(tool_html, "tool"),
            pg(H(sec["brief"]) + blocks(sec["brief"]["blocks"]) + '<figure class="inline"><img data-img="desk" alt="AI 生成示意图：桌上的流程图打印稿和黄色荧光笔" width="720" height="540"><figcaption>示意图（AI 生成）</figcaption></figure>', "brief"),
            pg(H(sec["salary"]) + blocks(sec["salary"]["blocks"]), "salary"),
            pg(gh_html, "github"),
            pg(H(sec["principles"]) + blocks(sec["principles"]["blocks"]) + '<figure class="inline"><img data-img="cockpit" alt="AI 生成示意图：无品牌的座舱，中控屏下方有一排实体开关和一个旋钮" width="720" height="405"><figcaption>示意图（AI 生成，虚构无品牌座舱）：实体开关 + 触屏</figcaption></figure>', "principles"),
            pg(H(sec["scale"]) + blocks(sec["scale"]["blocks"]), "scale"),
            pg(risks_html, "risks"), pg(models_html, "models"), pg(rounds_html, "rounds"),
            pg(H(dict(no="10", title="验证与证据口径", lead="本页所有数字的出处和检查方式。")) + verify_html(), "verify")]
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>16 · 智能座舱交互拆解周刊</title>
<meta name="description" content="基于公开资料的座舱交互拆解周刊：同一任务对比两款车的步骤、状态与异常，五维评分卡、流程图、来源账本；20 个 GitHub 项目核验。">
<link rel="icon" href="data:,"><link rel="stylesheet" href="styles.css"></head><body>
<a class="skip" href="#tool">跳到生成器</a>
<main>
{"".join(body)}
</main>
<footer><span>方向 16 · 2026-12-17 · 基于公开资料 · 证据口径见 #verify</span><a href="#top">回到顶部 ↑</a></footer>
<script src="teardown-data.js"></script><script src="branch-note.js"></script><script src="assets-data-hero.js"></script><script src="assets-data-desk.js"></script><script src="assets-data-cockpit.js"></script><script src="app.js"></script></body></html>'''
def a11y(h):
    h = h.replace('<div class="tw">', '<div class="tw" tabindex="0" role="region" aria-label="表格，可横向滚动">')
    h = h.replace('<div class="svgwrap">', '<div class="svgwrap" tabindex="0" role="region" aria-label="三分支图，可横向滚动">')
    h = h.replace('<figure class="mm">', '<figure class="mm" tabindex="0" role="region" aria-label="流程图，可横向滚动">')
    return h
(ROOT/"index.html").write_text(a11y(page()), encoding="utf-8")

md = ["# 方向 16｜智能座舱实车交互深度拆解周刊 — 完整报告", "", "在线：https://wulinjun007.github.io/sidebiz-16-cockpit-teardown-weekly/", "", "> 基于公开资料，作者没有实车体验。「实测通过」只指开源工具在本机跑过。", ""]
def md_blocks(bs):
    o = []
    for b in bs:
        t = b[0]
        if t == "h3": o += ["", "### " + b[1]]
        elif t in ("p", "note"): o += ["", b[1]]
        elif t == "ul": o += [""] + [f"- {x}" for x in b[1]]
        elif t == "ol": o += [""] + [f"{i+1}. {x}" for i, x in enumerate(b[1])]
        elif t == "table": o += ["", "| " + " | ".join(b[1]) + " |", "|" + "---|" * len(b[1])] + ["| " + " | ".join(str(c).replace("|", "/") for c in row) + " |" for row in b[2]]
    return o
for s in S:
    md += ["", f"## {s['no']} {s['title']}", s["lead"]] + md_blocks(s["blocks"])
    if s["id"] == "github":
        md += ["", "### 统一样题", UNIFIED["task"], "", "**交付物**"] + [f"- {x}" for x in UNIFIED["deliver"]] + ["", "**通过标准**"] + [f"{i+1}. {x}" for i, x in enumerate(UNIFIED["passc"])]
        md += ["", "候选 30 个，排除：" + "；".join(f"{k}（{v}）" for k, v in EXCLUDED.items()) + "。实纳 20 个。", ""]
        md += ["| # | 项目 | commit | 日期 | ★ | 许可 | 适配/协同/追踪/维护 | 总分 | 状态 |", "|---|---|---|---|---|---|---|---|---|"]
        md += [f"| {r['rank']} | {r['name']} | {r['sha']} | {r['date']} | {r['stars']:,} | {r['lic']} | {r['fit']}/{r['collab']}/{r['track']}/{r['maint']} | {r['score']} | {r['status']} |" for r in repos]
        md += ["", "### Top 3 试跑", f"- mermaid {T1.get('mermaid','')}：渲染 {T1S.get('rendered')}/{T1S.get('records')}，节点一致 {T1S.get('nodesMatch')}/{T1S.get('records')}，标签超框 {T1S.get('clipped')}/{T1S.get('labelsChecked')}，反向对照报错（标签需清洗）。",
               f"- trafilatura：{T3S.get('quotes')} 条引文，保存副本 {T3S.get('in_saved')}/{T3S.get('quotes')}；重新抓到 {T3S.get('fresh_ok')}/{T3S.get('sources')} 个来源，{T3S.get('in_any_fresh')}/{T3S.get('fresh_checked')} 找到；只看抽正文 {T3S.get('in_fresh')} 条（提示框和脚注被丢）。fetch_url 本机返回空，改用 curl。",
               f"- satori {T2.get('satori','')}：首次 {T2S.get('firstRenderMs')} ms，{T2S.get('svgKB')} KB；TTC 报错需先拆字面；右边缘溢出像素 {T2S.get('edgePxV1')} → {T2S.get('edgePxV2')}。",
               f"- 生成器：{T4S.get('passed','-')}/{T4S.get('checks','-')}；axe {T4S.get('axe')}。", "", "最值得移植：引文整页回查。", ""]
md += ["", "## 05 拆解评分卡生成器", "见在线页面；数据 samples/teardown-data.json，来源 sources/。", "", "## 07 风险", "", "| # | 风险 | 做法 | HMI 对照 |", "|---|---|---|---|"] + [f"| {i+1} | {a} | {b} | {c} |" for i, (a, b, c) in enumerate(RISKS)]
md += ["", "## 08 思维模型", ""] + [f"{i+1}. **{a}**：{b}（{c}）" for i, (a, b, c) in enumerate(MODELS)] + [""] + [f"- 补充 · **{a}**：{b}" for a, b in EXTRA]
md += ["", "## 09 去 AI 味", ""] + [f"- R{x['r']} {x['title']}：{x['found']} → {x['change']}（{x['result']}）" for x in ROUNDS]
md += ["", "## 10 验证", "", "见页面 #verify；所有时间为上海时间。"]
(ROOT/"report.md").write_text("\n".join(md), encoding="utf-8")
print("built", len(repos), len(DATA["records"]), len((ROOT/"index.html").read_text()), "rounds", len(ROUNDS))
