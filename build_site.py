# -*- coding: utf-8 -*-
"""Build the Apple-style cockpit teardown weekly site (index.html + media SVGs)."""
import json, html, pathlib, sys, re, math

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from _content import R as RAW_REPOS, EXCLUDED  # noqa: E402
from _sections import S, RISKS, MODELS, EXTRA  # noqa: E402

E = html.escape


def esc(s):
    return html.escape(str(s), quote=True)


def J(p, default=None):
    f = ROOT / p
    if not f.exists():
        return default if default is not None else {}
    return json.loads(f.read_text(encoding="utf-8"))


REPOS = J("samples/ranked-repos.json", [])
T1 = J("trials/t1_out.json", {}).get("summary", {})
T2 = J("trials/t2_out.json", {}).get("summary", {})
T3 = J("trials/t3_out.json", {}).get("summary", {})
T4 = J("trials/t4_out.json", {}).get("summary", {})
ROUNDS = J("iterations/rounds.json", [])
DESIGN = J("data-design-repos.json", [])
AUTO = J("data-auto-repos.json", [])
RAWJ = J("samples/raw-info.json", {})

ICONS = {
    "route": '<circle cx="6" cy="19" r="2"/><circle cx="18" cy="5" r="2"/><path d="M6 17V9a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v6a4 4 0 0 1-4 4H8"/>',
    "eye": '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
    "gauge": '<path d="M4 15a8 8 0 1 1 16 0"/><path d="M12 15l4-5"/><circle cx="12" cy="15" r="1.5"/>',
    "steps": '<path d="M8 6h13M8 12h13M8 18h13"/><circle cx="3.5" cy="6" r="1"/><circle cx="3.5" cy="12" r="1"/><circle cx="3.5" cy="18" r="1"/>',
    "alert": '<path d="M12 3 2.5 20h19L12 3Z"/><path d="M12 9v5M12 17.5v.5"/>',
    "check": '<path d="m5 12 4.5 4.5L19 7"/>',
    "shield": '<path d="M12 3 4.5 6v6c0 4.5 3.2 7.7 7.5 9 4.3-1.3 7.5-4.5 7.5-9V6L12 3Z"/><path d="m9 12 2 2 4-4"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.5 4 5.6 4 9s-1.5 6.5-4 9c-2.5-2.5-4-5.6-4-9s1.5-6.5 4-9Z"/>',
    "code": '<path d="m8 7-5 5 5 5M16 7l5 5-5 5M13.5 4l-3 16"/>',
    "layers": '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5M3 16l9 5 9-5"/>',
    "book": '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2V5Z"/><path d="M4 19a2 2 0 0 0 2 2h13"/>',
    "car": '<path d="M5 11l1.5-4.5A2 2 0 0 1 8.4 5h7.2a2 2 0 0 1 1.9 1.5L19 11"/><rect x="3" y="11" width="18" height="6" rx="2"/><circle cx="7" cy="17" r="1.5"/><circle cx="17" cy="17" r="1.5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "download": '<path d="M12 3v12m0 0 4-4m-4 4-4-4M4 19h16"/>',
    "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/>',
    "play": '<path d="m8 5 11 7-11 7V5Z"/>',
    "external": '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow-up": '<path d="M7 17 17 7M9 7h8v8"/>',
    "type": '<path d="M4 6V4h16v2M12 4v16M9 20h6"/>',
    "target": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/>',
    "voice": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3M8 21h8"/>',
    "wave": '<path d="M3 12h3l2-6 4 12 3-9 2 3h4"/>',
    "grid": '<rect x="4" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.5"/>',
    "quote": '<path d="M9 7H5a2 2 0 0 0-2 2v4h5V7Zm11 0h-4a2 2 0 0 0-2 2v4h5V7Z"/><path d="M5 13c0 3 1 4 4 4M16 13c0 3 1 4 4 4"/>',
    "flag": '<path d="M5 21V4M5 5h12l-2 4 2 4H5"/>',
    "reset": '<path d="M4 4v6h6"/><path d="M5.5 15a8 8 0 1 0 1-8.5L4 10"/>',
    "bolt": '<path d="M13 2 4 14h7l-1 8 9-12h-7l1-8Z"/>',
}


def icon(name, cls="ico"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{ICONS.get(name, "")}</svg>')


def sec_head(no, title, lead, extra=""):
    return (f'<header class="sec-head reveal">'
            f'<span class="sec-no">{esc(no)}</span>'
            f'<div class="sec-head-main"><h2>{title}</h2>'
            f'<p class="sec-lead">{lead}</p>{extra}</div></header>')


def fmt_stars(n):
    return f"{n:,}"


# --------------------------------------------------------------------------
# Hero
# --------------------------------------------------------------------------
def hero_html():
    return f'''
<section id="top" class="hero" aria-labelledby="hero-title">
  <div class="hero-grid">
    <div class="hero-copy">
      <p class="eyebrow"><span class="eyebrow-dot" aria-hidden="true"></span>SIDEBIZ · 16 — COCKPIT TEARDOWN WEEKLY</p>
      <h1 id="hero-title">同一个任务，<br><span class="grad">两台车差几步。</span></h1>
      <p class="lead">每周挑一个座舱任务，对照两款车的公开手册：拆步骤、画流程、列异常、五维评分。每条结论都附原文、链接和访问时间。</p>
      <div class="hchips" aria-label="口径声明">
        <span class="chip chip-amber">基于公开资料</span>
        <span class="chip">无实车体验</span>
        <span class="chip">不写「实测」「试驾」</span>
      </div>
      <div class="cta-row">
        <a class="btn btn-primary" href="#tool">打开拆解生成器 {icon("arrow", "ico ico-sm")}</a>
        <a class="btn btn-ghost" href="#issue">先看第 1 期样刊</a>
      </div>
    </div>
    <div class="hero-visual">
      <figure class="hero-photo reveal">
        <picture>
          <source srcset="media/hero-road.webp" type="image/webp">
          <img src="media/hero-road.jpg" alt="AI 生成示意图：沥青路面上放着一张手绘车机线框图、铅笔和尺子，无品牌" width="1280" height="720" fetchpriority="high" decoding="async">
        </picture>
        <span class="media-tag">示意图 · AI 生成 · 无品牌</span>
        <figcaption class="hero-overlay">
          <div class="ho-top"><span>ISSUE 01 · 导航设目的地</span><span>2026-12-18</span></div>
          <strong>同是 Google 地图，差在第一步</strong>
          <div class="ho-scores">
            <div><i class="car-dot amber"></i><span>Volvo EX30</span><b>20</b><small>/100</small></div>
            <div><i class="car-dot blue"></i><span>Polestar 2</span><b>59</b><small>/100</small></div>
          </div>
        </figcaption>
      </figure>
    </div>
  </div>

  <div class="stat-grid">
    <article class="stat card reveal">
      <div class="stat-top">{icon("quote", "ico")}<span>原文引文</span></div>
      <div class="stat-num"><b data-count="81">81</b><em>条</em></div>
      <p>步骤、分支、语音、异常，每条都存原句、链接和访问时间。</p>
    </article>
    <article class="stat card reveal">
      <div class="stat-top">{icon("shield", "ico")}<span>保存副本回查</span></div>
      <div class="stat-num"><b data-count="81">81</b><em>/ 81 命中</em></div>
      <p>脚本回到保存的原网页逐条核对，发布前再跑一次。</p>
    </article>
    <article class="stat card reveal">
      <div class="stat-top">{icon("eye", "ico")}<span>整页回查</span></div>
      <div class="stat-num"><b>41</b><em>/ 41</em><span class="stat-delta">抽正文只有 36</span></div>
      <p>5 处引用（2 句原文）藏在「Note」提示框和脚注里，被正文抽取丢掉了。</p>
    </article>
    <article class="stat card reveal">
      <div class="stat-top">{icon("code", "ico")}<span>GitHub 项目</span></div>
      <div class="stat-num"><b data-count="20">20</b><em>个入选</em><span class="stat-delta">3 个实测通过</span></div>
      <p>30 个候选逐一核验仓库、许可证与最新 commit，按统一题打分。</p>
    </article>
  </div>
</section>'''


# --------------------------------------------------------------------------
# Issue 01 overview
# --------------------------------------------------------------------------
ISSUE_DIMS = [
    ("步骤数", 4, 16, "4/20", "16/20"),
    ("视线估算", 2, 8, "2/20", "8/20"),
    ("触控目标", None, None, "未评", "未评"),
    ("语音容错", 10, 15, "10/20", "15/20"),
    ("异常态", 0, 8, "0/20", "8/20"),
]


def paths_svg():
    """Self-drawn two-screen flow comparison for Issue 01."""
    ex = [
        ("1", "点按", "底栏「应用库」", "1.0s"),
        ("2", "查找", "打开 Google 地图", "1.5s"),
        ("3", "输入", "输入目的地地址", "6.0s"),
        ("4", "查找", "选推荐路线", "1.5s"),
        ("5", "点按", "点「开始」", "1.0s"),
    ]
    ps = [
        ("1", "查找", "在主页打开地图", "1.5s"),
        ("2", "输入", "输入目的地地址", "6.0s"),
        ("3", "自动", "系统给出路线", "0s"),
        ("4", "自动", "导航直接开始", "0s"),
        ("b", "分支", "想换路线再点选", "1.5s"),
    ]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 352" class="paths-svg" role="img" aria-label="两车导航主路径对比：Volvo EX30 5 步，Polestar 2 2 步加 2 个自动步骤，差在第一步的地图入口">']
    o.append('<rect x="0" y="0" width="620" height="352" rx="20" fill="#0c0c0e"/>')
    # headers
    o.append('<circle cx="30" cy="30" r="5" fill="#ffd60a"/><text x="44" y="35" font-size="15" font-weight="650" fill="#f5f5f7">Volvo EX30</text>')
    o.append('<text x="150" y="35" font-size="12" fill="#8e8e93">5 步 · 估算 11.0s · 总分 20</text>')
    o.append('<circle cx="330" cy="30" r="5" fill="#64d2ff"/><text x="344" y="35" font-size="15" font-weight="650" fill="#f5f5f7">Polestar 2</text>')
    o.append('<text x="450" y="35" font-size="12" fill="#8e8e93">2 步 + 2 自动 · 7.5s · 59</text>')
    o.append('<line x1="310" y1="52" x2="310" y2="332" stroke="#2a2a2e" stroke-dasharray="3 6" stroke-width="1.5"/>')

    colors = {"点按": "#ffd60a", "查找": "#64d2ff", "输入": "#bf5af2", "自动": "#8e8e93", "分支": "#ff9f0a"}

    def draw(items, x0, accent):
        y = 62
        prev_cx = None
        for num, kind, label, sec in items:
            dashed = kind in ("自动", "分支")
            col = accent if kind in ("点按", "查找", "输入") else "#8e8e93"
            if kind == "分支":
                col = "#ff9f0a"
            o.append(f'<rect x="{x0}" y="{y}" width="278" height="42" rx="12" fill="#161618" stroke="{"#3a3a3e" if dashed else "#2c2c30"}" stroke-width="1.4"{" stroke-dasharray=\"5 4\"" if dashed else ""}/>')
            o.append(f'<circle cx="{x0+22}" cy="{y+21}" r="11" fill="{"#2a2a2e" if kind in ("自动", "分支") else col}" fill-opacity="{0.25 if kind in ("自动", "分支") else 1}"/>')
            o.append(f'<text x="{x0+22}" y="{y+25}" font-size="11" font-weight="700" text-anchor="middle" fill="{"#a1a1a6" if kind in ("自动", "分支") else "#0b0b0c"}">{num}</text>')
            o.append(f'<text x="{x0+42}" y="{y+26}" font-size="13" font-weight="600" fill="#f5f5f7">{esc(label)}</text>')
            o.append(f'<text x="{x0+266}" y="{y+26}" font-size="11" text-anchor="end" fill="{col}" font-weight="600">{esc(kind)}</text>')
            # small glance chip
            if sec != "0s":
                o.append(f'<text x="{x0+266}" y="{y+39}" font-size="9.5" text-anchor="end" fill="#8e8e93">{sec}</text>')
            y += 52
        return y

    draw(ex, 16, "#ffd60a")
    draw(ps, 326, "#64d2ff")
    # difference callout
    o.append('<rect x="16" y="318" width="278" height="24" rx="12" fill="#ffd60a" fill-opacity="0.12"/>')
    o.append('<text x="155" y="334" font-size="11" text-anchor="middle" fill="#ffd60a" font-weight="600">多一层「应用库」入口 · 5 次操作</text>')
    o.append('<rect x="326" y="318" width="278" height="24" rx="12" fill="#64d2ff" fill-opacity="0.1"/>')
    o.append('<text x="465" y="334" font-size="11" text-anchor="middle" fill="#64d2ff" font-weight="600">主页直达 + 系统自动 · 2 次操作</text>')
    o.append('</svg>')
    return "".join(o)


def issue_html():
    dim_rows = ""
    for name, a, b, ta, tb in ISSUE_DIMS:
        if a is None:
            a_bar = '<span class="cmp-null">公开资料未写</span>'
            b_bar = '<span class="cmp-null">公开资料未写</span>'
        else:
            a_bar = f'<span class="cmp-track"><i class="amber" style="width:{a / 20 * 100:.0f}%"></i></span><b>{ta}</b>'
            b_bar = f'<span class="cmp-track"><i class="blue" style="width:{b / 20 * 100:.0f}%"></i></span><b>{tb}</b>'
        dim_rows += f'<div class="cmp-row" role="row"><span class="cmp-label" role="rowheader">{name}</span><div class="cmp-cell" role="cell">{a_bar}</div><div class="cmp-cell" role="cell">{b_bar}</div></div>'

    return f'''
<section id="issue" class="sec" data-nav="issue">
  {sec_head("ISSUE 01", "第 1 期 · 导航设目的地", "同一个任务，两台车。一台要先进应用库再找地图，一台把地图放在主页。差在第一步，也差在手册里写了多少异常。")}
  <div class="bento issue-grid">
    <article class="card span-7 reveal">
      <header class="card-head">
        <div><span class="tiny-label">五维拆解 · 总分对比</span><h3>同是 Google 地图，<br>差在第一步</h3></div>
        <div class="duel-totals">
          <div class="duel-total t-amber"><span>Volvo EX30</span><b>20</b><small>/100</small></div>
          <div class="duel-total t-blue"><span>Polestar 2</span><b>59</b><small>/100</small></div>
        </div>
      </header>
      <div class="cmp-table" role="table" aria-label="Volvo EX30 与 Polestar 2 五维评分对比">
        <div class="cmp-head" role="row"><span role="columnheader">维度</span><span role="columnheader"><i class="car-dot amber"></i>EX30</span><span role="columnheader"><i class="car-dot blue"></i>Polestar 2</span></div>
        {dim_rows}
      </div>
      <p class="fine">总分 = 已评维度平均 × 5；两车都只评了 4/5 项。「触控目标尺寸」公开资料没有写，记「未评」，不靠估算补。</p>
    </article>

    <article class="card span-5 reveal">
      <header class="card-head"><div><span class="tiny-label">主路径 · 自绘 SVG</span><h3>第一步的差别</h3></div></header>
      {paths_svg()}
      <div class="mini-facts">
        <div><b>11.0s</b><span>EX30 估算累计看屏</span></div>
        <div><b>7.5s</b><span>Polestar 2 估算累计看屏</span></div>
        <div><b>12s</b><span>NHTSA 累计上限</span></div>
      </div>
    </article>

    <article class="card span-4 reveal">
      <header class="card-head"><div><span class="tiny-label">分享卡 · 1080×1440</span><h3>一期一张卡片</h3></div></header>
      <figure class="share-figure">
        <img src="media/card-nav.svg" alt="第 1 期拆解分享卡：导航设目的地，Volvo EX30 20 分，Polestar 2 59 分" width="1080" height="1440" loading="lazy" decoding="async">
      </figure>
      <p class="fine">封面卡 → 流程图 → 状态与反馈 → 评分与参数 → 来源与声明。<a href="samples/issue-01-nav.md">读样刊 Markdown</a></p>
    </article>

    <article class="card span-4 reveal">
      <header class="card-head"><div><span class="tiny-label">来源账本</span><h3>为什么查整页</h3></div></header>
      <div class="ledger-viz" aria-label="引文回查对比：保存副本 81/81，重新抓取整页 41/41，抽正文 36/41">
        <div class="lv-row"><span>保存副本</span><div class="lv-track"><i class="green" style="width:100%"></i></div><b>81/81</b></div>
        <div class="lv-row"><span>重新抓取 · 整页</span><div class="lv-track"><i class="green" style="width:100%"></i></div><b>41/41</b></div>
        <div class="lv-row"><span>只抽正文</span><div class="lv-track"><i class="amber" style="width:87.8%"></i></div><b>36/41</b></div>
        <div class="lv-row"><span>重新抓到的来源</span><div class="lv-track"><i class="blue" style="width:64.3%"></i></div><b>9/14</b></div>
      </div>
      <p class="callout callout-sm">{icon("alert", "ico ico-sm")}Polestar 的「Note」提示框与脚注被正文抽取丢掉 5 处引用（2 句原文）：信号差会减少功能、需要联网。异常条件常藏在这里。</p>
    </article>

    <article class="card span-4 reveal">
      <header class="card-head"><div><span class="tiny-label">数据口径</span><h3>这一期由什么组成</h3></div></header>
      <dl class="fact-grid">
        <div><dt>15</dt><dd>条记录<br><small>2 车 × 5 任务 + 示例 5 条</small></dd></div>
        <div><dt>17</dt><dd>个来源页面<br><small>手册、支持页、法规原文</small></dd></div>
        <div><dt>4/5</dt><dd>已评维度<br><small>触控尺寸未评</small></dd></div>
        <div><dt>0</dt><dd>实车体验<br><small>所以不写实测 / 试驾</small></dd></div>
      </dl>
      <div class="quote-strip">
        <p lang="en">“Press the app library symbol in the bottom bar and open Google Maps.”</p>
        <span>Volvo EX30 支持页 · 访问 2026-12-17 07:24</span>
      </div>
    </article>
  </div>
</section>'''


# --------------------------------------------------------------------------
# Tool (generator)
# --------------------------------------------------------------------------
def tool_html():
    tasks = [("nav", "导航设目的地", "行驶中或出发前", True), ("climate", "空调调节", "行驶中", False),
             ("voice", "语音唤醒", "行驶中", False), ("park", "泊车影像", "低速 / 倒车", False),
             ("ota", "OTA 通知与安装", "驻车", False)]
    task_html = "".join(
        f'<label class="opt"><input type="radio" name="task" value="{v}"{" checked" if c else ""}>'
        f'<span class="opt-ui" aria-hidden="true"></span><span class="opt-text"><b>{n}</b><small>{ctx}</small></span></label>'
        for v, n, ctx, c in tasks)
    params = [("p-tap", "点按", "1.0", "0.1", "5", "0.1", "秒"),
              ("p-find", "查找后点按", "1.5", "0.1", "5", "0.1", "秒"),
              ("p-type", "输入每次看屏", "1.2", "0.1", "5", "0.1", "秒"),
              ("p-drag", "拖动", "1.3", "0.1", "5", "0.1", "秒"),
              ("p-thr", "触控目标对照", "12", "1", "40", "0.5", "mm")]
    param_html = "".join(
        f'<label class="num"><span>{label}</span><span class="num-in"><input type="number" id="{id_}" value="{val}" min="{mn}" max="{mx}" step="{st}" inputmode="decimal"><em>{unit}</em></span></label>'
        for id_, label, val, mn, mx, st, unit in params)
    mm_html = "".join(
        f'<label class="num"><span>{name}</span><span class="num-in"><input type="number" min="1" max="60" step="0.5" data-mm="{id_}" placeholder="未知" aria-label="{name} 触控目标尺寸（毫米）"><em>mm</em></span></label>'
        for id_, name in [("ex30", "EX30 触控目标"), ("ps2", "Polestar 2 触控目标"), ("demo", "示例车机触控目标")])

    return f'''
<section id="tool" class="sec" data-nav="tool">
  {sec_head("05", "拆解评分卡生成器", "选任务和车型，按步骤数、视线离路估算、触控目标尺寸、语音容错、异常态五个维度打分，生成一期拆解卡、对比图、Markdown 和法规路况。数据来自公开手册，每条都附原文和访问时间；「示例车机」是虚构数据。全部在浏览器本地运行。")}
  <div class="gen">
    <form id="tdForm" class="gen-panel card reveal" onsubmit="return false" aria-label="拆解评分卡参数">
      <label class="field field-issue"><span>期号</span><input type="text" id="issueNo" value="第 1 期（样刊）" maxlength="30"></label>
      <fieldset class="fset">
        <legend><span class="fnum">①</span>任务</legend>
        <div class="opt-list">{task_html}</div>
      </fieldset>
      <fieldset class="fset">
        <legend><span class="fnum">②</span>车型 / 系统</legend>
        <div class="opt-list">
          <label class="opt"><input type="checkbox" name="sys" value="ex30" checked><span class="opt-ui" aria-hidden="true"></span><span class="opt-text"><b>Volvo EX30</b><small>美国站支持文章</small></span><span class="tag pub">基于公开资料</span></label>
          <label class="opt"><input type="checkbox" name="sys" value="ps2" checked><span class="opt-ui" aria-hidden="true"></span><span class="opt-text"><b>Polestar 2</b><small>2025 款在线手册</small></span><span class="tag pub">基于公开资料</span></label>
          <label class="opt"><input type="checkbox" name="sys" value="demo"><span class="opt-ui" aria-hidden="true"></span><span class="opt-text"><b>示例车机</b><small>虚构，只用来演示</small></span><span class="tag demo">示例</span></label>
        </div>
      </fieldset>
      <fieldset class="fset">
        <legend><span class="fnum">③</span>估算参数 <small>建议值，可改</small></legend>
        <div class="num-grid">{param_html}</div>
        <div class="mm-grid">{mm_html}</div>
        <p class="fine">公开资料没有触控尺寸，留空就记「未评」。视线时长对照 NHTSA 指南的单次 2 秒、累计 12 秒。</p>
      </fieldset>
      <button type="button" class="btn-reset" id="resetParams">{icon("reset", "ico ico-sm")}恢复默认参数</button>
    </form>

    <div class="gen-out">
      <div class="gen-summary card" id="tdSum" aria-live="polite"></div>
      <div class="out-tabs" role="tablist" aria-label="生成结果">
        <button role="tab" id="tab-card" aria-controls="o-card" aria-selected="true">拆解卡</button>
        <button role="tab" id="tab-cmp" aria-controls="o-cmp" aria-selected="false" tabindex="-1">对比图</button>
        <button role="tab" id="tab-md" aria-controls="o-md" aria-selected="false" tabindex="-1">Markdown</button>
        <button role="tab" id="tab-src" aria-controls="o-src" aria-selected="false" tabindex="-1">法规路况</button>
      </div>
      <div class="panel card" id="o-card" role="tabpanel" aria-labelledby="tab-card"></div>
      <div class="panel card" id="o-cmp" role="tabpanel" aria-labelledby="tab-cmp" hidden></div>
      <pre class="panel card md" id="o-md" role="tabpanel" aria-labelledby="tab-md" tabindex="0" hidden></pre>
      <div class="panel card" id="o-src" role="tabpanel" aria-labelledby="tab-src" hidden></div>
      <div class="dlbar">
        <button type="button" class="btn btn-primary btn-sm" id="dlMd">{icon("download", "ico ico-sm")}下载 Markdown</button>
        <button type="button" class="btn btn-ghost btn-sm" id="dlJson">下载 JSON</button>
        <span class="fine">评分与参数可复算；数据与来源在 <code>samples/</code>。</span>
      </div>
    </div>
  </div>

  <div class="subhead-row reveal" id="sample">
    <div><span class="tiny-label">样刊输出</span><h3>两张本机生成的图</h3></div>
    <p class="fine">左：按第 1 期评分排出的 1080×1440 分享卡；右：Polestar 2 OTA 的 mermaid 流程图（含 7 种异常）。两张都是仓库里的 SVG，数据基于公开资料。</p>
  </div>
  <div class="samples">
    <figure class="sample-card card reveal">
      <img src="media/card-nav.svg" alt="拆解卡示例：导航设目的地，Volvo EX30 20 分，Polestar 2 59 分，基于公开资料" width="1080" height="1440" loading="lazy">
      <figcaption><b>拆解卡 · 3:4</b><span>satori 同款版式 · 文字全部转路径</span></figcaption>
    </figure>
    <figure class="sample-card card sample-mm reveal">
      <img src="media/mermaid-ps2-ota.svg" alt="Polestar 2 OTA 通知与安装流程图，含 7 种异常" width="1678" height="444" loading="lazy">
      <figcaption><b>mermaid 流程图 · Polestar 2 OTA</b><span>文本可再渲染：Notion / GitHub / Obsidian 都能显示</span></figcaption>
    </figure>
  </div>
</section>'''


# --------------------------------------------------------------------------
# Global signals
# --------------------------------------------------------------------------
def global_html():
    def src_link(label, url):
        return f'<a class="src-link" href="{esc(url)}" target="_blank" rel="noopener">{esc(label)} {icon("arrow-up", "ico ico-xs")}</a>'

    whatcar_bars = [("Renault 4", 12.2, "12.2s"), ("Mercedes GLB", 12.2, "12.2s"), ("Tesla Model Y", 18.3, "18.3s"), ("Volkswagen T-Roc", 19.3, "19.3s")]
    wc_html = "".join(
        f'<div class="mini-bar"><span>{esc(n)}</span><div class="mb-track"><i class="blue" style="width:{v / 22 * 100:.0f}%"></i></div><b>{t}</b></div>'
        for n, v, t in whatcar_bars)
    vb_bars = [("Volvo V70 (2005)", 306, "306m"), ("Volvo XC60 (2026)", 485, "485m"), ("2026 平均", 813, "813m"), ("2022 平均", 756, "756m")]
    vb_html = "".join(
        f'<div class="mini-bar"><span>{esc(n)}</span><div class="mb-track"><i class="{"amber" if "XC60" in n else "green" if "V70" in n else "blue"}" style="width:{v / 850 * 100:.0f}%"></i></div><b>{t}</b></div>'
        for n, v, t in vb_bars)
    ncap_bars = [("Audi Q7", 90, "90%"), ("XPENG X9", 20, "20%"), ("Leapmotor B05", 0, "0%")]
    ncap_html = "".join(
        f'<div class="mini-bar"><span>{esc(n)}</span><div class="mb-track"><i class="{"green" if v >= 80 else "orange" if v >= 20 else "red"}" style="width:{max(v, 2) / 100 * 100:.0f}%"></i></div><b>{t}</b></div>'
        for n, v, t in ncap_bars)

    auto_items = []
    desc_cn = {
        "commaai/openpilot": "开源辅助驾驶系统，含车机界面与车辆交互实现",
        "jaredthecoder/awesome-vehicle-security": "车辆安全与逆向工程资源清单",
        "commaai/opendbc": "车辆 CAN 信号的 Python API",
        "f-io/LIVI": "Rust + Slint 的 CarPlay / Android Auto 车机",
        "GENIVI/CANdevStudio": "CAN 总线仿真与开发工具",
        "COVESA/vehicle_signal_specification": "车辆信号统一命名规范（VSS）",
    }
    for r in AUTO:
        auto_items.append(
            f'<li><a href="{esc(r["url"])}" target="_blank" rel="noopener"><span class="auto-name">{esc(r["full_name"])}</span>'
            f'<span class="auto-meta">{fmt_stars(r["stars"])} ★ · {esc(r["license"])}</span><span class="auto-desc">{esc(desc_cn.get(r["full_name"], r.get("desc", "")))}</span></a></li>')

    return f'''
<section id="global" class="sec" data-nav="global">
  {sec_head("GLOBAL", "全球路况：2026 座舱在吵什么", "法规、评测与实测三条线。把这周和座舱交互相关的全球动态压成 6 张卡，每条附原文与访问时间；没核对到全文的会明确标注。")}
  <div class="bento global-grid">
    <article class="card span-4 signal reveal">
      <div class="signal-top"><span class="signal-region">美国 · 2013-04-26</span><span class="signal-tag">法规指南</span></div>
      <div class="signal-metric"><b>2s</b><em>/</em><b>12s</b></div>
      <h3>NHTSA 视觉-手动分心指南</h3>
      <p>单次视线离路平均不超过 <b>2 秒</b>、累计不超过 <b>12 秒</b>；单次离路超过 2 秒，风险明显上升。它是本页视线估算参数的对照线。</p>
      <blockquote lang="en">“A mean eye glance duration away from the roadway of 2 seconds or less … cumulative time spent glancing away from the roadway of 12 seconds or less.”</blockquote>
      {src_link("Federal Register / GovInfo 原文", "https://www.govinfo.gov/content/pkg/FR-2013-04-26/html/2013-09883.htm")}
    </article>

    <article class="card span-4 signal reveal">
      <div class="signal-top"><span class="signal-region">欧洲 · 2026-10-12</span><span class="signal-tag">评级协议</span></div>
      <div class="signal-metric"><b>5</b><em>项实体输入</em></div>
      <h3>Euro NCAP 2026：实体按键回归</h3>
      <p>2026 协议在 Safe Driving 里加入 HMI 评估：<b>转向灯、雨刮与喷水、危险警示灯、喇叭、eCall</b> 应有直接物理输入。它是评分项，不是强制禁令；空调与媒体不在必选之列。</p>
      <div class="mini-bars" aria-label="2026 部分车型驾驶控制件得分">{ncap_html}</div>
      <blockquote lang="en">“Our latest protocols reward the intelligent use of physical buttons and controls, as this can reduce driver distraction.”<cite>— Dr. Aled Williams, Euro NCAP Programme Director</cite></blockquote>
      {src_link("Euro NCAP 新闻稿", "https://www.euroncap.com/press-media/buttons-are-back-for-basic-functions-euro-ncap-confirms-in-testing/")}
    </article>

    <article class="card span-4 signal reveal">
      <div class="signal-top"><span class="signal-region">瑞典 · 2026-07-09</span><span class="signal-tag">实车测试</span></div>
      <div class="signal-metric"><b>485</b><em>米 · 最好成绩</em></div>
      <h3>Vi Bilägare：触屏测试更慢了</h3>
      <p>110 km/h 封闭机场完成 4 项日常操作。Volvo XC60 以 485 米最好；2026 年平均 <b>813 米</b>，比 2022 年的 756 米多约 2 秒；2005 年的 Volvo V70 为 306 米。</p>
      <div class="mini-bars" aria-label="Vi Bilägare 2026 测试距离">{vb_html}</div>
      <p class="fine">结论：屏幕和按键本身不决定好坏，菜单结构与执行质量才是。</p>
      {src_link("Vi Bilägare 原文", "https://www.vibilagare.se/touchscreens-cars-are-moving-wrong-direction")}
    </article>

    <article class="card span-4 signal reveal">
      <div class="signal-top"><span class="signal-region">英国 · 2026</span><span class="signal-tag">眼动测试</span></div>
      <div class="signal-metric"><b>4</b><em>/ 21 套达标</em></div>
      <h3>What Car?：只有 4 套进 12 秒线</h3>
      <p>Tobii 眼动追踪测 21 套车机，只有 4 套在 NHTSA 12 秒线内。Renault 4 与 Mercedes GLB 以 12.2 秒并列最好；Genesis GV60 换电台 81 秒，VW T-Roc 语音设导航 1.9 秒。</p>
      <div class="mini-bars" aria-label="What Car 部分车型完成时间">{wc_html}</div>
      <p class="fine">官网返回 403，以上数字来自 What Car? 报道的检索摘要与转载，未能抓取全文核对。</p>
      {src_link("What Car? 报道", "https://www.whatcar.com/news/most-distracting-infotainment-systems-revealed")}
    </article>

    <article class="card span-4 signal reveal">
      <div class="signal-top"><span class="signal-region">中国 · 2026-11-30 发布</span><span class="signal-tag">强制性国标</span></div>
      <div class="signal-metric"><b>≥10×10</b><em>mm</em></div>
      <h3>GB 4094—2026：实体操纵件写进国标</h3>
      <p>转向灯、危险警示灯、喇叭、挡位、前雨刮、除霜除雾、eCall 等应有实体操纵件；有效操作尺寸不小于 10 mm × 10 mm，操作时至少有触觉或听觉反馈。2027-07-01 起新申请车型实施，实体操纵件等要求 2028-07-01 起执行。</p>
      <p class="fine">由 2026-02 征求意见稿推进到正式发布；实施日期据工信部 2026-12-15「一图读懂」与检索摘要，正式文本待回查。</p>
      <div class="src-links">
        {src_link("新华社（征求意见稿）", "https://www.news.cn/fortune/20260215/8b727ede9b294fd685e28b8b84f4edaa/c.html")}
        {src_link("工信部一图读懂", "https://www.miit.gov.cn/zwgk/zcjd/art/2026/art_5abaccae3cd7428a87b736c11539e190.html")}
      </div>
    </article>

    <article class="card span-4 signal reveal">
      <div class="signal-top"><span class="signal-region">中国 · 2025-02-25</span><span class="signal-tag">准入与 OTA</span></div>
      <div class="signal-metric"><b>OTA</b><em>备案</em></div>
      <h3>工信部 / 市场监管总局 OTA 通知</h3>
      <p>企业实施 OTA 升级活动，应按要求向工信部、市场监管总局备案；涉及主要技术参数变更的，要先取得变更许可。拆解里看到的 OTA 提示与门槛，都要带上版本口径。</p>
      <blockquote lang="zh">“企业实施OTA升级活动，应当按要求向工业和信息化部、市场监管总局备案。”</blockquote>
      {src_link("工信部通知原文", "https://www.miit.gov.cn/jgsj/zbys/wjfb/art/2025/art_fa604619ed45484386f37422d01f5527.html")}
    </article>
  </div>

  <div class="bento global-sub">
    <article class="card span-7 reveal">
      <header class="card-head"><div><span class="tiny-label">开源雷达 · GitHub</span><h3>车辆与座舱相关的开源项目</h3></div><span class="pill">{len(AUTO)} 个 · 2026-12-18 抓取</span></header>
      <ul class="auto-list">{''.join(auto_items)}</ul>
    </article>
    <article class="card span-5 reveal">
      <header class="card-head"><div><span class="tiny-label">全球参考</span><h3>规范、评测与设计参考</h3></div></header>
      <ul class="ref-list">
        <li><a href="https://developer.apple.com/design/human-interface-guidelines/" target="_blank" rel="noopener">Apple Human Interface Guidelines {icon("arrow-up", "ico ico-xs")}</a><span>设计规范</span></li>
        <li><a href="https://developer.apple.com/carplay/" target="_blank" rel="noopener">Apple CarPlay for Developers {icon("arrow-up", "ico ico-xs")}</a><span>车载 HMI</span></li>
        <li><a href="https://developer.android.com/design/ui/car" target="_blank" rel="noopener">Android for Cars · Design {icon("arrow-up", "ico ico-xs")}</a><span>车载 HMI</span></li>
        <li><a href="https://appleslides.com" target="_blank" rel="noopener">appleslides.com {icon("arrow-up", "ico ico-xs")}</a><span>版式参考</span></li>
        <li><a href="https://www.euroncap.com/" target="_blank" rel="noopener">Euro NCAP {icon("arrow-up", "ico ico-xs")}</a><span>安全评级</span></li>
        <li><a href="https://www.nhtsa.gov/" target="_blank" rel="noopener">NHTSA {icon("arrow-up", "ico ico-xs")}</a><span>分心指南</span></li>
      </ul>
      <p class="fine">访问时间：2026-12-18（上海时间）。外部链接仅作事实与设计参考，不转载其图片或截图。</p>
    </article>
  </div>
</section>'''


# --------------------------------------------------------------------------
# GitHub 20 projects
# --------------------------------------------------------------------------
def branch_svg():
    nodes = [
        ("in", 20, 150, "选任务·车型", "抓公开资料"),
        ("gen", 170, 150, "remote LLM", "翻译与摘要初稿"),
        ("human", 320, 150, "人拆步骤", "写判断"),
        ("chk", 500, 150, "来源账本", "引文整页回查"),
        ("gate", 660, 150, "interrupt", "发布前人审"),
        ("out", 820, 150, "导出", "卡片·MD·对比图"),
        ("local", 170, 40, "模型超时", "只出原文事实表"),
        ("regen", 500, 276, "人工退回", "只重做该条"),
    ]
    edges = [
        ("in", "gen", "n r", "M140 172 L170 172"),
        ("gen", "human", "n r", "M290 172 L320 172"),
        ("human", "chk", "n t r", "M440 172 L500 172"),
        ("chk", "gate", "n t r", "M620 172 L660 172"),
        ("gate", "out", "n t r", "M780 172 L820 172"),
        ("in", "local", "t", "M80 150 C80 96 112 62 170 62"),
        ("local", "human", "t", "M290 62 C348 62 380 96 380 150"),
        ("gate", "regen", "r", "M720 194 C720 250 650 298 620 298"),
        ("regen", "chk", "r", "M560 298 L560 194"),
    ]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 360" class="branch-svg" role="img" aria-label="三分支总图：正常执行、模型超时、人工退回">']
    o.append('<defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" fill="#6e6e73"/></marker><marker id="arrOn" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" fill="#ffd60a"/></marker></defs>')
    o.append('<line x1="20" y1="346" x2="940" y2="346" stroke="#ffd60a" stroke-opacity=".35" stroke-width="2" stroke-dasharray="14 10"/>')
    for a, b, cls, d in edges:
        o.append(f'<path class="e {cls}" data-a="{a}" data-b="{b}" d="{d}" fill="none" stroke="#4a4a4f" stroke-width="2" stroke-linecap="round" marker-end="url(#arr)"/>')
    o.append('<text x="108" y="114" font-size="11" fill="#ff9f0a">超时跳过</text>')
    o.append('<text x="628" y="262" font-size="11" fill="#ff9f0a">退回重做</text>')
    for nid, x, y, l1, l2 in nodes:
        o.append(f'<g class="nd" data-n="{nid}"><rect x="{x}" y="{y}" width="120" height="44" rx="12" fill="#1c1c1f" stroke="#34343a" stroke-width="1.4"/>'
                 f'<text x="{x + 60}" y="{y + 18}" font-size="10.5" text-anchor="middle" fill="#a1a1a6" font-weight="600">{esc(l1)}</text>'
                 f'<text x="{x + 60}" y="{y + 34}" font-size="12.5" text-anchor="middle" fill="#f5f5f7" font-weight="600">{esc(l2)}</text></g>')
    o.append('</svg>')
    return "".join(o)


def repo_stages(where):
    parts = dict(p.split("：", 1) for p in where.split(" / ") if "：" in p)
    out = []
    for h in ["采集", "拆解", "可视化", "发布"]:
        v = parts.get(h, "—").strip()
        on = v != "—" and v != ""
        out.append(f'<span class="stage{" on" if on else ""}"><i>{h}</i><b>{esc(v if on else "—")}</b></span>')
    return "".join(out)


def repo_card(r):
    status_cls = "ok" if r["status"] == "实测通过" else "doc"
    tags = "".join(f'<span class="pill pill-sm">{esc(t)}</span>' for t in r.get("ctrl", []))
    lic_note = f'<p class="fine">许可备注：{esc(r["lic_note"])}</p>' if r.get("lic_note") else ""
    return f'''
<article class="card repo-card reveal" id="r{r["rank"]:02d}" data-status="{status_cls}" data-score="{r["score"]}" data-stars="{r["stars"]}">
  <header class="repo-head">
    <span class="repo-rank">{r["rank"]:02d}</span>
    <div class="repo-title">
      <h4><a href="https://github.com/{esc(r["name"])}" target="_blank" rel="noopener">{esc(r["name"])}</a></h4>
      <p class="repo-meta"><span>★ {fmt_stars(r["stars"])}</span><span>{esc(r["lic"])}</span><span>commit <a href="https://github.com/{esc(r["name"])}/commit/{esc(r["full_sha"])}" target="_blank" rel="noopener">{esc(r["sha"])}</a></span><span>{esc(r["date"])}</span></p>
    </div>
    <div class="repo-score"><b>{r["score"]}</b><small>/100</small><span class="status-dot {status_cls}">{esc(r["status"])}</span></div>
  </header>
  <p class="repo-mech">{esc(r["mech"])}</p>
  <p class="repo-borrow"><span>借给周刊</span>{esc(r["borrow"])}</p>
  <div class="stage-grid" aria-label="在拆解链路里的位置">{repo_stages(r["where"])}</div>
  <div class="repo-tags">{tags}</div>
  <details class="repo-details">
    <summary>证据、许可与试跑指令</summary>
    <div class="repo-detail-body">
      <p><b>证据</b>{esc(r["ev"])}</p>
      <p><b>评分</b>适配 {r["fit"]}/40 · 协同 {r["collab"]}/30 · 追踪 {r["track"]}/20 · 维护 {r["maint"]}/10</p>
      {lic_note}
      <div class="cmd-row"><code>{esc(r["cmd"])}</code><button type="button" class="copy-btn" data-copy="{esc(r["cmd"])}" title="复制试跑指令">{icon("copy", "ico ico-sm")}<span>复制</span></button></div>
    </div>
  </details>
</article>'''


def github_html():
    max_score = max(r["score"] for r in REPOS)
    rows = []
    for r in REPOS:
        st = "ok" if r["status"] == "实测通过" else "doc"
        rows.append(
            f'<a class="lb-row reveal" href="#r{r["rank"]:02d}" data-status="{st}" data-score="{r["score"]}" data-stars="{r["stars"]}">'
            f'<span class="lb-rank">{r["rank"]:02d}</span>'
            f'<span class="lb-name">{esc(r["name"])}</span>'
            f'<span class="lb-bar"><i style="--w:{r["score"] / max_score * 100:.1f}%"></i></span>'
            f'<b class="lb-score">{r["score"]}</b>'
            f'<span class="status-dot {st}" title="{esc(r["status"])}"><i></i></span></a>')
    exclusions = "".join(
        f'<li><b>{esc(k)}</b><span>{esc(v)}</span></li>' for k, v in EXCLUDED.items())

    top_trials = f'''
<div class="trials-grid">
  <article class="card trial-card reveal">
    <div class="trial-top"><span class="trial-idx">01</span><span class="pill pill-ok">实测通过</span></div>
    <h3>mermaid 13.0.0</h3>
    <p class="trial-metric"><b>15/15</b><span>段流程图渲染成功</span></p>
    <p>15 条记录转成 flowchart 文本，在 Chrome 里逐条渲染：节点数一致 15/15，77 个标签超框 0；中位 2 ms / 张（第一张 43 ms）。反向对照报语法错误。</p>
    <code class="trial-cmd">cd trials &amp;&amp; node t1_mermaid.mjs</code>
  </article>
  <article class="card trial-card reveal">
    <div class="trial-top"><span class="trial-idx">02</span><span class="pill pill-ok">实测通过</span></div>
    <h3>trafilatura 2.4.0</h3>
    <p class="trial-metric"><b>81/81</b><span>保存副本命中</span></p>
    <p>14 个来源重新抓取 9 个（Volvo 5 页 403），41/41 条引文找到；只看抽出的正文只有 36 条，Polestar 的「Note」与脚注被丢掉。</p>
    <code class="trial-cmd">cd trials &amp;&amp; .venv/bin/python t3_ledger.py</code>
  </article>
  <article class="card trial-card reveal">
    <div class="trial-top"><span class="trial-idx">03</span><span class="pill pill-ok">实测通过</span></div>
    <h3>satori 0.66.1</h3>
    <p class="trial-metric"><b>5216 → 0</b><span>右边缘溢出像素</span></p>
    <p>1080×1440 卡片首次渲染 33 ms、261 KB，文字全转路径；TTC 字体报错用 fontTools 取出简体字面解决；grid 不报错但也不生效。</p>
    <code class="trial-cmd">cd trials &amp;&amp; .venv/bin/python t2_font.py &amp;&amp; node t2_satori.mjs</code>
  </article>
  <article class="card trial-card reveal">
    <div class="trial-top"><span class="trial-idx">+</span><span class="pill pill-ok">实测通过</span></div>
    <h3>本页生成器 + axe-core</h3>
    <p class="trial-metric"><b>19/19</b><span>项检查通过</span></p>
    <p>3 系统 × 5 任务全打分，分数与手算一致、Markdown 含来源和 mermaid 块、下载、键盘、参数敏感度、手机宽度。axe 违规：0 / 0 / 0，反向对照 1。</p>
    <code class="trial-cmd">cd trials &amp;&amp; node t4_tool.mjs</code>
  </article>
</div>'''

    return f'''
<section id="github" class="sec" data-nav="github">
  {sec_head("03", "GitHub 20 个项目：统一样题与排名", "检索时间 2026-12-17 07:25–07:28（上海时间）。候选 30 个，逐个用 repo: 精确检索和 listCommits 核验；评分 = 业务适配 40 + 协同 30 + 运行追踪恢复 20 + 维护许可 10，Stars 只在同分时排序。")}

  <div class="bento gh-intro">
    <article class="card span-7 reveal">
      <header class="card-head"><div><span class="tiny-label">统一样题</span><h3>把一期拆解做成可复查的卡片</h3></div></header>
      <p class="prose-p">把「某款车 · 某个任务」的公开资料做成一期可复查的拆解卡：抓原文并存副本 → 抽出步骤、状态和异常 → 回查引文 → 画流程图 → 评分并出对比图和分享卡 → 发布，原文改版时能定位到受影响的条目。</p>
      <div class="deliver-grid">
        <div><span>01</span>来源副本 + 访问时间 + 内容哈希</div>
        <div><span>02</span>结构化记录（每条带原句）</div>
        <div><span>03</span>流程图（文本可再渲染）</div>
        <div><span>04</span>评分卡 + 对比图 + 1080×1440 分享卡</div>
        <div><span>05</span>Markdown 成稿</div>
      </div>
    </article>
    <article class="card span-5 reveal">
      <header class="card-head"><div><span class="tiny-label">评分权重</span><h3>为什么是这些项目</h3></div></header>
      <div class="weight-list">
        <div class="weight-row"><span>业务适配</span><div class="lv-track"><i class="amber" style="width:100%"></i></div><b>40</b></div>
        <div class="weight-row"><span>协同（数据能否直接喂给工具）</span><div class="lv-track"><i class="blue" style="width:75%"></i></div><b>30</b></div>
        <div class="weight-row"><span>运行追踪恢复</span><div class="lv-track"><i class="green" style="width:50%"></i></div><b>20</b></div>
        <div class="weight-row"><span>维护许可</span><div class="lv-track"><i class="pink" style="width:25%"></i></div><b>10</b></div>
      </div>
      <div class="mini-facts">
        <div><b>30 → 20</b><span>候选 → 入选</span></div>
        <div><b>3</b><span>实测通过</span></div>
        <div><b>17</b><span>源码或文档可见</span></div>
      </div>
      <p class="fine">通过标准：每条事实都能在原网页或保存副本找到原句；缺口标「待查证」；估算参数公开；中文排版不溢出；不含车标、截图与他人素材。</p>
    </article>
  </div>

  <div class="card leaderboard-card reveal">
    <header class="lb-head">
      <div><span class="tiny-label">加权得分</span><h3>20 个项目排名</h3></div>
      <div class="chip-row" role="group" aria-label="筛选项目">
        <button type="button" class="filter-chip is-on" data-lb-filter="all">全部 20</button>
        <button type="button" class="filter-chip" data-lb-filter="ok">实测通过 3</button>
        <button type="button" class="filter-chip" data-lb-filter="doc">源码或文档可见 17</button>
      </div>
    </header>
    <div class="lb-legend"><span><i class="status-dot ok"><i></i></i>实测通过</span><span><i class="status-dot doc"><i></i></i>源码或文档可见</span><span>条长 = 加权得分 / 100</span></div>
    <div class="lb-list">{''.join(rows)}</div>
  </div>

  <div class="subhead-row reveal">
    <div><span class="tiny-label">Top 3 试跑</span><h3>实测结果（另补测网页工具）</h3></div>
    <p class="fine">「实测通过」只指开源工具在本机跑过，不指车辆。</p>
  </div>
  {top_trials}

  <div class="card branch-card reveal" id="branch">
    <header class="branch-head">
      <div><span class="tiny-label">三分支总图</span><h3>做一期拆解，出问题时怎么回退</h3></div>
      <div class="branch-controls">
        <div class="branch-tabs" role="group" aria-label="分支">
          <button type="button" class="is-on" data-b="n" aria-pressed="true">正常执行</button>
          <button type="button" data-b="t" aria-pressed="false">模型超时</button>
          <button type="button" data-b="r" aria-pressed="false">人工退回</button>
        </div>
        <button type="button" class="btn btn-ghost btn-sm" id="stepBtn">{icon("play", "ico ico-sm")}逐步播放</button>
      </div>
    </header>
    <div class="svgwrap" tabindex="0" role="region" aria-label="三分支总图，可横向滚动">{branch_svg()}</div>
    <p class="branch-note" id="branchNote" aria-live="polite"></p>
  </div>

  <div class="subhead-row reveal">
    <div><span class="tiny-label">逐项档案</span><h3>20 个项目：借什么、怎么试</h3></div>
    <p class="fine">点击任意卡片展开证据与试跑指令。按排名排序。</p>
  </div>
  <div class="repos-grid">{''.join(repo_card(r) for r in REPOS)}</div>

  <details class="excluded card reveal">
    <summary>排除的 10 个候选（及原因）</summary>
    <ul class="excluded-list">{exclusions}</ul>
  </details>
</section>'''


# --------------------------------------------------------------------------
# Design references Top 50
# --------------------------------------------------------------------------
def design_html():
    principles = [
        ("shield", "可访问优先", "Radix Primitives · WAI-ARIA APG · axe-core",
         "切换结果用真实的 <code>role=tablist</code> 与方向键；焦点环、<code>aria-live</code>、可横向滚动区域的 <code>tabindex</code> 都补齐。风格不拿可访问性换。"),
        ("layers", "设计令牌", "Tailwind CSS · shadcn/ui · Style Dictionary",
         "颜色、圆角、间距、缓动统一收进 <code>:root</code> CSS 变量；暗色主题只维护一套语义色，改一处全站生效。"),
        ("type", "排版与数字", "Apple HIG · Inter · IBM Plex",
         "大标题紧字距、正文松行高；分数、步数、耗时用等宽数字（tabular-nums），扫一眼就能纵向比较。"),
        ("wave", "动效克制", "Motion · GSAP · react-spring · auto-animate",
         "只动 <code>transform</code> 与 <code>opacity</code>；统一 <code>cubic-bezier(.22,1,.36,1)</code>；180–700 ms；<code>prefers-reduced-motion</code> 全量降级。"),
        ("grid", "图标一致", "Lucide · Tabler Icons · SF Symbols 风格",
         "24px 网格、1.7px 描边、<code>currentColor</code>、无填充；同一语义只用同一个图标，不混用表情符号。"),
        ("book", "图片与层级", "appleslides.com · Material Design · Carbon",
         "近黑画布、28px 圆角卡片、每格只放一个观点；琥珀色只做数据高亮与主操作，其余保持中性。"),
    ]
    p_cards = "".join(
        f'<article class="card principle reveal"><div class="pr-top">{icon(ic, "ico")}<span class="pill pill-sm">{esc(src)}</span></div>'
        f'<h3>{esc(title)}</h3><p>{body}</p></article>'
        for ic, title, src, body in principles)

    max_stars = max(d["stars"] for d in DESIGN)
    cats = {}
    for d in DESIGN:
        cats[d["category"]] = cats.get(d["category"], 0) + 1
    cat_order = ["设计规范", "组件库", "图标字体", "动效"]
    chips = '<button type="button" class="filter-chip is-on" data-dr-filter="all">全部 ' + str(len(DESIGN)) + '</button>'
    for c in cat_order:
        chips += f'<button type="button" class="filter-chip" data-dr-filter="{esc(c)}">{esc(c)} {cats.get(c, 0)}</button>'
    rows = []
    for d in DESIGN:
        pct = d["stars"] / max_stars * 100
        note = f'<span class="dr-note">{icon("check", "ico ico-xs")}{esc(d["note"])}</span>' if d.get("note") else ""
        rows.append(
            f'<li class="dr-row reveal" data-cat="{esc(d["category"])}">'
            f'<span class="dr-rank">{d["rank"]:02d}</span>'
            f'<div class="dr-main"><a href="{esc(d["url"])}" target="_blank" rel="noopener">{esc(d["name"])}</a>{note}</div>'
            f'<span class="dr-cat cat-{cat_order.index(d["category"])}">{esc(d["category"])}</span>'
            f'<span class="dr-lic">{esc(d["license"])}</span>'
            f'<span class="dr-stars"><span class="dr-track"><i style="--w:{pct:.1f}%"></i></span><b>{fmt_stars(d["stars"])}</b></span>'
            f'</li>')
    return f'''
<section id="design" class="sec" data-nav="design">
  {sec_head("DESIGN 50", "设计参考：GitHub 前 50 规范、组件与动效", "按 GitHub 星标取设计规范、组件库、图标字体、动效四类高星项目共 50 个，并标出本页实际借用的原则。数据来自 GitHub API，2026-12-18 抓取；星标会变，取用当时快照。")}
  <div class="principles-grid">{p_cards}</div>

  <div class="card dr-card reveal">
    <header class="lb-head">
      <div><span class="tiny-label">星标前 50 · 实时抓取快照</span><h3>设计规范 · 组件 · 图标字体 · 动效</h3></div>
      <div class="chip-row" role="group" aria-label="按类别筛选">{chips}</div>
    </header>
    <div class="dr-head" aria-hidden="true"><span>#</span><span>仓库</span><span>类别</span><span>许可</span><span>GitHub 星标</span></div>
    <ol class="dr-list" id="designList">{''.join(rows)}</ol>
    <p class="fine">候选池 59 个：设计规范 / 组件 / 图标字体 / 动效；剔除纯 awesome 列表与车辆 / 自动驾驶项目后按星标取前 50。「本页借用」只标出在设计或实现里直接参考过的条目。数据：GitHub API，<span id="designCount">{len(DESIGN)}</span> 条。</p>
  </div>
</section>'''


# --------------------------------------------------------------------------
# Brief (from _sections.py blocks)
# --------------------------------------------------------------------------
def render_block(b, ctx=""):
    kind = b[0]
    if kind == "table":
        headers, rows = b[1], b[2]
        th = "".join(f'<th scope="col">{esc(h)}</th>' for h in headers)
        trs = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in rows)
        label = (f"{ctx}：" if ctx else "") + "表格，可横向滚动"
        return f'<div class="tw" tabindex="0" role="region" aria-label="{esc(label)}"><table class="tbl"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'
    if kind == "ol":
        return '<ol class="num-list">' + "".join(f"<li>{esc(x)}</li>" for x in b[1]) + "</ol>"
    if kind == "ul":
        return '<ul class="dot-list">' + "".join(f"<li>{esc(x)}</li>" for x in b[1]) + "</ul>"
    if kind == "note":
        return f'<p class="callout">{icon("alert", "ico ico-sm")}<span>{esc(b[1])}</span></p>'
    if kind == "p":
        return f'<p class="prose-p">{esc(b[1])}</p>'
    if kind == "h3":
        return f"<h3>{esc(b[1])}</h3>"
    return ""


def brief_html():
    sec = next(s for s in S if s["id"] == "brief")
    groups = []
    for b in sec["blocks"]:
        if b[0] == "h3":
            groups.append({"h3": b[1], "blocks": []})
        else:
            if not groups:
                groups.append({"h3": "", "blocks": []})
            groups[-1]["blocks"].append(b)
    cards = []
    for g in groups:
        h = g["h3"]
        if h in ("① 顶尖专家会做、但你没要求的事", "② 应该从哪些一手素材入手", "③ 方法与工具", "④ 你我可能都没想到的"):
            span = "span-6"
        elif h in ("栏目模板（每期复制一份）", "还需要你确认或手动提供"):
            span = "span-6"
        else:
            span = "span-12"
        key = " doc-key" if h == "重写后的需求" else ""
        body = "".join(render_block(b, h) for b in g["blocks"])
        cards.append(f'<article class="card doc-card {span}{key} reveal"><h3>{esc(h)}</h3>{body}</article>')

    return f'''
<section id="brief" class="sec" data-nav="brief">
  {sec_head("01", esc(sec["title"]), esc(sec["lead"]))}
  <div class="bento brief-grid">
    <article class="card span-5 media-card reveal">
      <picture>
        <source srcset="media/desk-flows.webp" type="image/webp">
        <img src="media/desk-flows.jpg" alt="AI 生成示意图：桌面上三张手绘流程图草稿、便利贴、荧光笔和尺子，无品牌" width="720" height="540" decoding="async">
      </picture>
      <span class="media-tag">示意图 · AI 生成 · 无品牌</span>
      <div class="media-overlay">
        <span class="tiny-label">每周生产 SOP</span>
        <b>6–8 小时 / 期</b>
        <p>周一选题目 · 周二抓来源 · 周三出卡片 · 周四跑回查 · 周五出分享卡 · 周日看反馈</p>
      </div>
    </article>
    <article class="card span-7 reveal">
      <header class="card-head"><div><span class="tiny-label">方法链路</span><h3>从公开手册到一期可发布的拆解</h3></div></header>
      <ol class="method-steps">
        <li><i>1</i><b>选任务</b><span>导航 / 空调 / 语音 / 泊车 / OTA</span></li>
        <li><i>2</i><b>抓来源</b><span>原文存副本，记录 URL 与访问时间</span></li>
        <li><i>3</i><b>拆步骤</b><span>点按 / 查找 / 输入 / 拖动 / 语音 / 自动</span></li>
        <li><i>4</i><b>列异常</b><span>状态、门槛、失败与恢复</span></li>
        <li><i>5</i><b>估看屏</b><span>参数公开可改，对照 2 秒 / 12 秒</span></li>
        <li><i>6</i><b>评分</b><span>五个维度，未评不补写</span></li>
        <li><i>7</i><b>画流程</b><span>自绘线框，文本可再渲染</span></li>
        <li><i>8</i><b>写判断</b><span>亮点 / 问题 / 建议，标为判断</span></li>
        <li><i>9</i><b>回查</b><span>脚本回到原网页逐条核对</span></li>
        <li><i>10</i><b>出卡片</b><span>卡片 + Markdown + 分享图</span></li>
      </ol>
      <p class="fine">工具：本页评分卡生成器、trafilatura（来源账本）、mermaid（流程图文本）、satori（拆解卡）、changedetection.io（改版提醒，待部署）。AI 只做翻译、摘要与初排；判断、参数和结论由人定。</p>
    </article>
    {''.join(cards)}
  </div>
</section>'''


# --------------------------------------------------------------------------
# Salary
# --------------------------------------------------------------------------
def salary_html():
    sec = next(s for s in S if s["id"] == "salary")
    table = next(b for b in sec["blocks"] if b[0] == "table")
    rows = table[2]
    cards = ""
    for i, row in enumerate(rows):
        cards += f'''
<article class="card tier reveal">
  <div class="tier-top"><span class="tier-no">0{i + 1}</span><span class="tier-range">{esc(row[0])}</span></div>
  <h3>{esc(row[1])}</h3>
  <div class="tier-block"><span>在拆解周刊里怎么用 AI</span><p>{esc(row[2])}</p></div>
  <div class="tier-block tier-guard"><span>人必须守住的</span><p>{esc(row[3])}</p></div>
</article>'''
    others = [b for b in sec["blocks"] if b[0] != "table"]
    other_html = "".join(render_block(b) for b in others)
    return f'''
<section id="salary" class="sec" data-nav="brief">
  {sec_head("02", esc(sec["title"]), esc(sec["lead"]))}
  <div class="tiers">{cards}</div>
  <div class="card reveal salary-foot">{other_html}</div>
</section>'''


# --------------------------------------------------------------------------
# Principles
# --------------------------------------------------------------------------
def principles_html():
    sec = next(s for s in S if s["id"] == "principles")
    table = next(b for b in sec["blocks"] if b[0] == "table")
    qa = "".join(
        f'<div class="qa"><span class="qa-no">{esc(row[0].split(".")[0])}</span>'
        f'<div class="qa-body"><h3>{esc(row[0].split(". ", 1)[-1])}</h3><p>{esc(row[1])}</p></div></div>'
        for row in table[2])
    return f'''
<section id="principles" class="sec" data-nav="brief">
  {sec_head("04", esc(sec["title"]), esc(sec["lead"]).replace("问题：", ""))}
  <div class="bento">
    <figure class="card span-5 media-card principles-photo reveal">
      <picture>
        <source srcset="media/cockpit.webp" type="image/webp">
        <img src="media/cockpit.jpg" alt="AI 生成示意图：虚构无品牌座舱，方向盘、中控屏和实体开关" width="720" height="405" decoding="async">
      </picture>
      <span class="media-tag">示意图 · AI 生成 · 虚构无品牌座舱</span>
      <figcaption class="media-overlay">
        <span class="tiny-label">第一性原理</span>
        <b>为什么有人为「交互拆解」付费？</b>
        <p>汽车媒体评的是整车；这里给的是做方案、面试、评审前能拿来对照的同一任务拆解。</p>
      </figcaption>
    </figure>
    <div class="card span-7 qa-card reveal">
      <div class="qa-list">{qa}</div>
    </div>
  </div>
</section>'''


# --------------------------------------------------------------------------
# Scale
# --------------------------------------------------------------------------
def scale_html():
    sec = next(s for s in S if s["id"] == "scale")
    table = next(b for b in sec["blocks"] if b[0] == "table")
    paras = [b[1] for b in sec["blocks"] if b[0] == "p"]
    rows = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in table[2])
    th = "".join(f'<th scope="col">{esc(h)}</th>' for h in table[1])
    levers = [
        ("layers", "① 来源库复用", "同一本手册拆完 5 个任务，下一期只读增量。"),
        ("eye", "② 改版触发", "changedetection.io 盯住已引用的页面，只在页面变化时重查对应条目。"),
        ("gauge", "③ 评分口径固定", "参数和检查项写死在生成器里，换车型只换数据。"),
    ]
    lever_html = "".join(
        f'<article class="card lever reveal">{icon(ic, "ico")}<h3>{esc(t)}</h3><p>{esc(d)}</p></article>'
        for ic, t, d in levers)
    return f'''
<section id="scale" class="sec" data-nav="brief">
  {sec_head("06", esc(sec["title"]), esc(sec["lead"]))}
  <div class="bento">
    <article class="card span-7 reveal">
      <header class="card-head"><div><span class="tiny-label">真实运行耗时（本机）</span><h3>机器 &lt; 1 分钟，人 1–2 小时</h3></div></header>
      <div class="time-compare">
        <div class="time-row machine"><div class="tr-head"><span>机器环节合计</span><b>&lt; 1 分钟</b></div><div class="lv-track"><i class="green" style="width:4%"></i></div><small>抓来源约 2 分钟（含 403 失败站点）；抽正文每来源 0.01–0.05 秒；流程图中位 2 ms；拆解卡 33 ms</small></div>
        <div class="time-row human"><div class="tr-head"><span>拆步骤、写判断</span><b>1–2 小时</b></div><div class="lv-track"><i class="amber" style="width:100%"></i></div><small>瓶颈：读资料和做判断。三件事都针对这两步。</small></div>
      </div>
      <div class="tw" tabindex="0" role="region" aria-label="运行耗时明细表，可横向滚动"><table class="tbl"><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table></div>
    </article>
    <div class="span-5 lever-col">{lever_html}</div>
  </div>
  <div class="card reveal scale-foot">
    <p class="prose-p"><b>结论：</b>{esc(paras[0].replace("结论：", ""))}</p>
    <p class="prose-p">{esc(paras[1])}</p>
  </div>
</section>'''


# --------------------------------------------------------------------------
# Risks
# --------------------------------------------------------------------------
def risks_html():
    cards = "".join(
        f'<article class="card risk reveal"><span class="risk-no">{i:02d}</span><h3>{esc(r[0])}</h3>'
        f'<p class="risk-do"><span>本方向做法</span>{esc(r[1])}</p>'
        f'<p class="risk-hmi"><span>HMI 主线对照</span>{esc(r[2])}</p></article>'
        for i, r in enumerate(RISKS, 1))
    return f'''
<section id="risks" class="sec" data-nav="risks">
  {sec_head("07", "20 项风险：方向 16 × HMI 主线", "每一项给出本方向的做法，以及在 HMI 主线工作里的对应。风险不是吓阻清单，而是写进 SOP 的检查项。")}
  <div class="risks-grid">{cards}</div>
</section>'''


# --------------------------------------------------------------------------
# Models
# --------------------------------------------------------------------------
def models_html():
    link_map = {"04": "#principles", "01": "#brief", "03": "#github", "05": "#tool", "06": "#scale", "07": "#risks", "t3": "#verify"}
    cards = ""
    for i, (name, landing, where) in enumerate(MODELS, 1):
        key = where.replace("见 ", "").split(" ")[0].split("②")[0].split("④")[0]
        href = link_map.get(key, "#brief")
        cards += (f'<a class="card model reveal" href="{href}"><span class="model-no">{i:02d}</span>'
                  f'<h3>{esc(name)}</h3><p>{esc(landing)}</p><span class="model-link">{esc(where)} {icon("arrow", "ico ico-xs")}</span></a>')
    extra = "".join(f'<div class="extra-chip"><b>{esc(n)}</b><span>{esc(d)}</span></div>' for n, d in EXTRA)
    return f'''
<section id="models" class="sec" data-nav="models">
  {sec_head("08", "20 个思维模型核对", "逐项对照网站内容；原清单缺少证据和版本方面的模型，补充 6 个。")}
  <div class="models-grid">{cards}</div>
  <div class="card extra-card reveal"><header class="card-head"><div><span class="tiny-label">补充模型</span><h3>证据与版本</h3></div></header><div class="extra-grid">{extra}</div></div>
</section>'''


# --------------------------------------------------------------------------
# Rounds
# --------------------------------------------------------------------------
def rounds_html():
    items = ""
    for r in ROUNDS:
        items += f'''
<article class="card round reveal">
  <div class="round-rail"><span class="round-no">R{r["r"]}</span></div>
  <div class="round-body">
    <h3>{esc(r["title"])}</h3>
    <p><b>发现</b>{esc(r["found"])}</p>
    <p><b>改动</b>{esc(r["change"])}</p>
    <p><b>检查</b><code>{esc(r["check"])}</code></p>
    <p class="round-result">{icon("check", "ico ico-sm")}<span>{esc(r["result"])}</span></p>
  </div>
</article>'''
    return f'''
<section id="rounds" class="sec" data-nav="rounds">
  {sec_head("09", "去 AI 味：5 轮迭代记录", "每轮写发现、改动和检查结果。空话和套话在这里被一条条换掉；原始记录见 <a href='iterations/ROUND_LOG.md'>iterations/ROUND_LOG.md</a>。")}
  <div class="rounds-list">{items}</div>
</section>'''


# --------------------------------------------------------------------------
# Verify
# --------------------------------------------------------------------------
VERIFY_ROWS = [
    ("GitHub 20 个项目", "repo: 精确检索 + listCommits，2026-12-17 07:25:21–07:28:03（上海时间）", "samples/raw-info.json、verified-repos.json"),
    ("拆解数据", "15 条记录（2 款车 × 5 任务 + 示例 5 条），17 个来源页面", "samples/teardown-data.json"),
    ("引文回查（t3）", "81 条引文：保存副本 81/81；重新抓到的 9/14 个来源里 41/41", "trials/t3_out.json、samples/source-ledger.json"),
    ("流程图（t1）", "mermaid 渲染 15/15，节点数一致 15/15，77 个标签超框 0", "trials/t1_out.json"),
    ("拆解卡（t2）", "右边缘溢出像素 5216 → 0；TTC 直接使用：报错", "trials/t2_out.json"),
    ("生成器（t4）", "19/19 项通过；axe：index-initial 0、tab-md 0、mobile-390 0、negative-control 1", "trials/t4_out.json"),
    ("改版回归（t5）", "5 个任务 × 2 车型、3 车型对比、参数敏感度、下载、键盘、筛选、分支播放、复制；axe-core 违规 0（桌面 / Markdown / 法规 / 390px）；无横向溢出（1440 / 1024 / 768 / 390）", "trials/t5_site_v2.mjs"),
    ("页面体积（v2）", "首屏传输约 370 KB；WebP + 系统字体，无外部 CDN 请求", "index.html、styles.css、app.js、trials/t5_out.json"),
]
VERIFY_NOTES = [
    "所有拆解都基于公开资料（车企在线手册和支持页、Federal Register、工信部、新华社、Euro NCAP），作者没有实车体验，页面里没有「实测」「试驾」的车辆结论。",
    "「实测通过」只指开源工具在本机跑过（t1–t4），不指车辆。",
    "视线离路时长是估算：点按 1.0 秒、查找后点按 1.5 秒、输入文字每次看屏 1.2 秒（默认看 5 次）、拖动 1.3 秒；这些是作者设定的参数，可在生成器里改。",
    "评分对象是公开资料里能看到的交互；手册没写的异常记 0 分并注明，不等于车上没有。",
    "Tesla 手册页 webFetch 超时、curl 返回 403，本期没有收录；Volvo 支持页 curl 返回 403，只能用 07:23–07:24 保存的副本回查。",
    "价格、阈值、成功线和止损线都是建议值；薪资区间是推断。",
    "3 张场景图为 AI 生成，无品牌、无车标；流程图和线框都是自绘。",
    "没有发帖、上架、私信或联系任何人；没有打开小红书。",
    "2026-12-18 改版：改为近黑画布与圆角卡片；新增「本期速览」「全球路况」「设计参考 50」；原有事实、表格、来源与试验记录全部保留。",
]


def verify_html():
    rows = "".join(
        f'<tr><td><b>{esc(a)}</b></td><td>{esc(b)}</td><td><code>{esc(c)}</code></td><td><span class="pill pill-ok">已核</span></td></tr>'
        for a, b, c in VERIFY_ROWS)
    notes = "".join(f"<li>{esc(n)}</li>" for n in VERIFY_NOTES)
    return f'''
<section id="verify" class="sec" data-nav="verify">
  {sec_head("10", "验证与证据口径", "本页所有数字的出处和检查方式。可以照着文件复跑，也欢迎指出对不上的地方。")}
  <div class="card verify-card reveal">
    <div class="tw" tabindex="0" role="region" aria-label="验证结果表，可横向滚动">
      <table class="tbl verify-table">
        <thead><tr><th scope="col">检查</th><th scope="col">结果</th><th scope="col">文件</th><th scope="col">状态</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </div>
  </div>
  <div class="card reveal verify-notes">
    <header class="card-head"><div><span class="tiny-label">证据口径</span><h3>写清楚，再下结论</h3></div></header>
    <ul class="dot-list">{notes}</ul>
  </div>
</section>'''


# --------------------------------------------------------------------------
# Share card SVG (1080x1440) + favicon
# --------------------------------------------------------------------------
def svg_txt(x, y, s, size=24, fill="#f5f5f7", weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{esc(s)}</text>')


def text_w(s, size):
    w = 0
    for ch in s:
        w += size * (0.56 if ord(ch) < 128 else 1.0)
    return w


def build_card_svg():
    W, H = 1080, 1440
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="-apple-system,BlinkMacSystemFont,\'PingFang SC\',\'Helvetica Neue\',\'Noto Sans SC\',Arial,sans-serif" role="img" aria-label="第 1 期拆解卡：导航设目的地，Volvo EX30 20 分，Polestar 2 59 分">']
    o.append('<title>座舱交互拆解周刊 · 第 1 期 · 导航设目的地</title>')
    o.append(f'<rect width="{W}" height="{H}" fill="#050506"/>')
    o.append('<rect x="32" y="32" width="1016" height="1376" rx="40" fill="#0e0e10" stroke="#26262a" stroke-width="2"/>')
    # header
    o.append('<rect x="72" y="72" width="196" height="42" rx="21" fill="#ffd60a"/>')
    o.append(svg_txt(170, 101, "SIDEBIZ · 16", 20, "#141200", 700, "middle", 'letter-spacing="2"'))
    o.append(svg_txt(288, 101, "COCKPIT TEARDOWN WEEKLY", 20, "#a1a1a6", 500, "start", 'letter-spacing="2"'))
    o.append(svg_txt(1008, 101, "第 1 期 · 2026-12-18", 20, "#a1a1a6", 500, "end"))
    # title
    o.append(svg_txt(72, 228, "同是 Google 地图，", 68, "#f5f5f7", 700, "start", 'letter-spacing="-1.5"'))
    o.append(svg_txt(72, 314, "差在第一步。", 68, "#f5f5f7", 700, "start", 'letter-spacing="-1.5"'))
    o.append(svg_txt(72, 372, "Volvo EX30 vs Polestar 2 · 导航设目的地 · 基于公开资料 · 无实车体验", 22, "#a1a1a6", 400))
    # score cards
    cars = [
        (72, "#ffd60a", "Volvo EX30", "美国站支持文章 · Google 车载", "20", "评 4/5 项 · 主路径 5 次操作 · 估算累计 11 秒"),
        (552, "#64d2ff", "Polestar 2", "美国站 2025 款在线手册 · Google 车载", "59", "评 4/5 项 · 主路径 2 次操作 · 估算累计 7.5 秒"),
    ]
    for x, col, name, ver, score, meta in cars:
        o.append(f'<rect x="{x}" y="424" width="456" height="236" rx="28" fill="#17171a" stroke="#2a2a2e" stroke-width="1.5"/>')
        o.append(f'<circle cx="{x + 34}" cy="466" r="6" fill="{col}"/>')
        o.append(svg_txt(x + 50, 474, name, 28, "#f5f5f7", 650))
        o.append(svg_txt(x + 408, 472, "基于公开资料", 16, col, 600, "end"))
        o.append(svg_txt(x + 30, 512, ver, 17, "#8e8e93", 400))
        o.append(svg_txt(x + 30, 600, score, 82, col, 700, "start", 'letter-spacing="-2"'))
        o.append(svg_txt(x + 132 if len(score) == 2 else x + 176, 600, "/100", 26, "#8e8e93", 500))
        o.append(svg_txt(x + 30, 632, meta, 17, "#a1a1a6", 400))
    # dimensions chart
    o.append(svg_txt(72, 730, "五维对比", 26, "#f5f5f7", 650))
    o.append(f'<circle cx="252" cy="722" r="5" fill="#ffd60a"/>')
    o.append(svg_txt(262, 728, "EX30", 16, "#a1a1a6", 500))
    o.append(f'<circle cx="334" cy="722" r="5" fill="#64d2ff"/>')
    o.append(svg_txt(344, 728, "Polestar 2", 16, "#a1a1a6", 500))
    o.append(svg_txt(1008, 728, "每项满分 20", 16, "#6e6e73", 400, "end"))
    dims = [("步骤数", 4, 16, "4", "16"), ("视线估算", 2, 8, "2", "8"), ("触控目标", None, None, "未评", "未评"),
            ("语音容错", 10, 15, "10", "15"), ("异常态", 0, 8, "0", "8")]
    y = 772
    tr_x, tr_w = 280, 600
    for name, a, b, ta, tb in dims:
        o.append(svg_txt(72, y + 24, name, 21, "#d1d1d6", 500))
        o.append(f'<rect x="{tr_x}" y="{y + 4}" width="{tr_w}" height="14" rx="7" fill="#1f1f23"/>')
        o.append(f'<rect x="{tr_x}" y="{y + 26}" width="{tr_w}" height="14" rx="7" fill="#1f1f23"/>')
        if a is None:
            o.append(svg_txt(tr_x + 12, y + 19, "公开资料未写", 12, "#6e6e73", 400))
            o.append(svg_txt(tr_x + 12, y + 41, "公开资料未写", 12, "#6e6e73", 400))
        else:
            o.append(f'<rect x="{tr_x}" y="{y + 4}" width="{max(a / 20 * tr_w, 6) if a else 6:.0f}" height="14" rx="7" fill="#ffd60a"/>')
            o.append(f'<rect x="{tr_x}" y="{y + 26}" width="{max(b / 20 * tr_w, 6) if b else 6:.0f}" height="14" rx="7" fill="#64d2ff"/>')
        o.append(svg_txt(904, y + 18, ta, 18, "#ffd60a", 600))
        o.append(svg_txt(960, y + 40, tb, 18, "#64d2ff", 600))
        y += 74
    # flow strip
    o.append('<line x1="72" y1="1152" x2="1008" y2="1152" stroke="#26262a" stroke-width="1.5"/>')
    o.append(svg_txt(72, 1196, "主路径 · 差在第一步", 26, "#f5f5f7", 650))
    # pills
    rows = [
        (1236, "#ffd60a", "EX30", ["应用库", "地图", "输入地址", "选路线", "开始"]),
        (1304, "#64d2ff", "PS2", ["主页地图", "输入地址", "自动出路线", "自动开始"]),
    ]
    for y0, col, lab, steps in rows:
        o.append(svg_txt(72, y0 + 28, lab, 18, col, 700))
        x = 148
        for i, st in enumerate(steps):
            size = 19
            w = text_w(st, size) + 30
            auto = st.startswith("自动")
            fill = "#1f1f23" if auto else col
            ink = "#8e8e93" if auto else "#0b0b0c"
            stroke = ' stroke="#3a3a3e" stroke-width="1.2"' if auto else ""
            o.append(f'<rect x="{x:.0f}" y="{y0}" width="{w:.0f}" height="40" rx="20" fill="{fill}"{stroke}/>')
            o.append(svg_txt(x + w / 2, y0 + 27, st, size, ink, 650, "middle"))
            x += w + 8
            if i < len(steps) - 1:
                o.append(svg_txt(x + 2, y0 + 26, "→", 16, "#6e6e73", 500))
                x += 20
    # footer
    o.append('<line x1="72" y1="1354" x2="1008" y2="1354" stroke="#26262a" stroke-width="1.5"/>')
    o.append(svg_txt(72, 1390, "每条结论附原文、链接与访问时间 · 不用车标与官方截图", 18, "#8e8e93", 400))
    o.append(svg_txt(1008, 1390, "wulinjun007.github.io/sidebiz-16-cockpit-teardown-weekly", 16, "#6e6e73", 400, "end"))
    o.append('</svg>')
    return "\n".join(o)


FAVICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#0e0e10"/><rect x="8" y="8" width="48" height="48" rx="12" fill="#17171a" stroke="#2a2a2e"/><path d="M12 49h40" stroke="#ffd60a" stroke-width="3" stroke-dasharray="7 5"/><text x="32" y="40" font-family="-apple-system,PingFang SC,Helvetica,Arial,sans-serif" font-size="26" font-weight="800" text-anchor="middle" fill="#f5f5f7">16</text></svg>'''


# --------------------------------------------------------------------------
# Assemble
# --------------------------------------------------------------------------
def page():
    nav = [("issue", "本期"), ("tool", "生成器"), ("global", "全球路况"), ("github", "GitHub 20"),
           ("design", "设计 50"), ("brief", "方案"), ("risks", "风险"), ("models", "模型"),
           ("rounds", "迭代"), ("verify", "验证")]
    nav_html = "".join(f'<a href="#{i}" data-nav-link="{i}">{esc(t)}</a>' for i, t in nav)
    jsonld = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": "16 · 智能座舱交互拆解周刊",
        "url": "https://wulinjun007.github.io/sidebiz-16-cockpit-teardown-weekly/",
        "description": "每周一个座舱任务，对照两款车的公开手册：流程图、状态与异常、五维评分卡，每条结论附原文和访问时间。",
        "inLanguage": "zh-CN",
        "dateModified": "2026-12-18",
    }
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>16 · 智能座舱交互拆解周刊 — 同一个任务，两台车差几步</title>
<meta name="description" content="每周一个座舱任务，对照两款车的公开手册：流程图、状态与异常、五维评分卡与来源账本。每条结论附原文、链接和访问时间；基于公开资料，无实车体验。">
<meta name="theme-color" content="#050506">
<meta property="og:type" content="website">
<meta property="og:title" content="16 · 智能座舱交互拆解周刊">
<meta property="og:description" content="同一个任务，两台车差几步。每周一份基于公开手册的座舱交互拆解，附原文、来源与可复算的评分卡。">
<meta property="og:url" content="https://wulinjun007.github.io/sidebiz-16-cockpit-teardown-weekly/">
<meta property="og:image" content="https://wulinjun007.github.io/sidebiz-16-cockpit-teardown-weekly/media/og-cover.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="media/favicon.svg" type="image/svg+xml">
<link rel="preload" as="image" href="media/hero-road.webp" type="image/webp">
<link rel="stylesheet" href="styles.css">
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">跳到正文</a>
<header class="site-header" id="siteHeader">
  <div class="nav">
    <a class="brand" href="#top">
      <span class="brand-mark" aria-hidden="true">16</span>
      <span class="brand-text"><b>座舱拆解周刊</b><small>SIDEBIZ · 16</small></span>
    </a>
    <nav class="nav-links" aria-label="页面目录">{nav_html}</nav>
    <a class="nav-ext" href="https://github.com/wulinjun007/sidebiz-16-cockpit-teardown-weekly" target="_blank" rel="noopener" aria-label="GitHub 仓库">{icon("code", "ico ico-sm")}<span>GitHub</span></a>
    <div class="progress" aria-hidden="true"><i id="progressBar"></i></div>
  </div>
</header>
<main id="main">
{hero_html()}
{issue_html()}
{tool_html()}
{global_html()}
{github_html()}
{design_html()}
{brief_html()}
{salary_html()}
{principles_html()}
{scale_html()}
{risks_html()}
{models_html()}
{rounds_html()}
{verify_html()}
</main>
<footer class="site-footer">
  <div class="foot-grid">
    <div class="foot-brand">
      <span class="brand-mark" aria-hidden="true">16</span>
      <div><b>智能座舱交互拆解周刊</b><p>所有车辆结论基于公开资料，作者没有实车体验。示意图由 AI 生成（无品牌），流程图与线框为自绘；不用车标、官方图片或他人截图。</p></div>
    </div>
    <div class="foot-links">
      <div><span class="tiny-label">文件</span>
        <a href="samples/issue-01-nav.md">第 1 期样刊 Markdown</a>
        <a href="samples/teardown-data.json">拆解数据 JSON</a>
        <a href="samples/source-ledger.json">来源账本</a>
        <a href="iterations/ROUND_LOG.md">5 轮迭代记录</a>
      </div>
      <div><span class="tiny-label">链接</span>
        <a href="https://github.com/wulinjun007/sidebiz-16-cockpit-teardown-weekly" target="_blank" rel="noopener">GitHub 仓库</a>
        <a href="#tool">拆解评分卡生成器</a>
        <a href="#global">全球路况</a>
        <a href="#design">设计参考 50</a>
      </div>
    </div>
  </div>
  <div class="foot-base"><span>更新于 2026-12-18 · 上海时间</span><span>非官方 · 不提供购车建议 · 只做公开资料拆解</span></div>
</footer>
<script src="teardown-data.js"></script>
<script src="branch-note.js"></script>
<script src="app.js"></script>
</body>
</html>'''


def main():
    html_out = page()
    (ROOT / "index.html").write_text(html_out, encoding="utf-8")
    (ROOT / "media").mkdir(exist_ok=True)
    (ROOT / "media" / "card-nav.svg").write_text(build_card_svg(), encoding="utf-8")
    (ROOT / "media" / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    print("index.html", len(html_out), "bytes; card-nav.svg", len(build_card_svg()), "bytes")


if __name__ == "__main__":
    main()
