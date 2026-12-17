# 方向 16 · 智能座舱交互拆解周刊（基于公开资料）

在线页面：https://wulinjun007.github.io/sidebiz-16-cockpit-teardown-weekly/

每周一期：挑一个任务（导航、空调、语音、泊车、OTA），对比两款车的公开手册，画流程、列状态与异常、按五个维度打分，每条结论附原文和访问时间。**作者没有实车体验，所有车辆结论都基于公开资料。**

> 2026-12-18 改版：视觉改为近黑画布 + 圆角卡片的 Apple Slides 式 bento 布局；生成器重新排版并保留全部评分口径；新增「本期速览」「全球路况」「设计参考 50」三节；原有事实、表格、来源与试验记录全部保留。

## 页面里有什么
- **Hero + 本期速览**：开篇图（AI 生成，无品牌）、第 1 期核心数字、五维对比、自绘两车路径 SVG、分享卡、来源账本。
- **拆解评分卡生成器（05）**：3 个系统（Volvo EX30、Polestar 2、虚构的示例车机）× 5 个任务；五个维度是步骤数、视线离路估算、触控目标尺寸、语音容错、异常态；可改估算参数，输出拆解卡、对比图、Markdown（含 mermaid 流程图）和法规路况，可下载 Markdown / JSON。全部在浏览器本地运行。
- **全球路况**：NHTSA 2s/12s、Euro NCAP 2026 实体按键、Vi Bilägare 2026 触屏测试、What Car? 2026 眼动测试、GB 4094—2026、工信部 OTA 通知；附全球参考链接与 6 个车辆/座舱相关开源项目。
- **GitHub 20 个项目（03）**：检索时间 2026-12-17 07:25–07:28（上海时间）；候选 30 个，逐个用 repo: 精确检索和 listCommits 核验；加权得分排行榜、Top 3 实测、三分支流程播放、20 张逐项档案（可展开证据与试跑指令）。
- **设计参考 50**：按 GitHub 星标抓取的设计规范 / 组件库 / 图标字体 / 动效四类共 50 个仓库（2026-12-18 快照），标出本页实际借用的原则与条目。
- **方案档案**：重写需求（01）、四档年薪（02）、第一性原理 7 问（04）、100 倍能力提升分析（06）、20 项风险（07）、20 个思维模型（08）、去 AI 味 5 轮迭代（09）、验证与证据口径（10）。
- 样刊：`samples/issue-01-nav.md`（生成器导出），分享卡 `media/card-nav.svg`，流程图 `media/mermaid-*.svg`，AI 生成示意图 `media/hero-road.*`、`media/desk-flows.*`、`media/cockpit.*`（均已移出 base64，改为独立 WebP/JPG）。

## 数据与来源
- `samples/teardown-data.json`：每一步、每条异常都带原句（英文或中文）和来源键。
- `samples/source-ledger.json`：来源 URL、访问时间、内容哈希，以及每条引文的回查结果。
- `data-design-repos.json` / `data-auto-repos.json`：2026-12-18 通过 GitHub API 抓取的星标、许可证与说明快照（用于「设计参考 50」与「开源雷达」）。
- 全球路况的外部链接与访问时间写在 `build_site.py` 的 `global_html()` 中；What Car? 与 GB 4094 正式稿中未能抓取全文的部分已在卡片上明确标注。
- 第三方页面的全文副本（`sources/`）只留在本地备查，**不放进仓库**；重新抓取后可用 `trials/t3_ledger.py` 复核。

## 重建页面
```bash
python3 build_site.py   # 生成 index.html、media/card-nav.svg、media/favicon.svg
```
- 文案与结构数据在 `_content.py`、`_sections.py`；视觉与布局在 `styles.css`、`app.js`、`build_site.py`。
- `index.html` 是生成产物，直接改 `build_site.py` 后重新运行即可。
- `_gen_site.py` 是改版前的 v1 生成脚本，保留作参考；不要用它覆盖新版 `index.html`。
- `teardown-data.js` 由 `_data.py` 生成（依赖本地的 `sources/`，仓库内已提交现成文件，一般无需重跑）。

## 试验（trials/）
| 脚本 | 做什么 |
|---|---|
| `t5_site_v2.mjs` | 改版回归：15 条记录独立手算、5 任务 × 2 车型、3 车型对比、参数变化与重置、下载、键盘 tab、筛选、分支播放、复制、滚动 reveal、axe 四态（桌面 / Markdown / 法规 / 390px）、响应式溢出、资源体积 |
| `t1_mermaid.mjs` | 生成器输出的 15 段流程图文本用 mermaid 渲染，核对节点数、标签是否超框，另做反向对照 |
| `t2_font.py` + `t2_satori.mjs` | 从系统 TTC 里取出简体字面，satori 排 1080×1440 分享卡，检查右侧溢出 |
| `t3_ledger.py` | 来源账本：curl 抓 HTML → trafilatura 抽正文 → 三层回查引文 |
| `t4_tool.mjs` | v1 生成器检查（历史记录，选择器对应旧版页面） |
| `shot16.mjs` | v1 页面检查和截图（历史记录） |

```
cd trials && npm i && python3 -m venv .venv && .venv/bin/pip install trafilatura fonttools
.venv/bin/python t2_font.py
python3 -m http.server 8916 --bind 127.0.0.1 &   # 在仓库根目录
node t5_site_v2.mjs          # 新版回归：53/53 通过，首屏约 367 KB
node t1_mermaid.mjs && node t2_satori.mjs     # 旧版试验，按需复跑
```

## 页面实现要点
- **零依赖**：无框架、无 CDN、无第三方字体；系统字体栈 + 本地 CSS/JS/SVG/WebP。
- **可访问性**：语义地标、跳转链接、真实 button/radio/checkbox、tablist 方向键、`aria-live`、焦点可见、`prefers-reduced-motion` 降级；axe-core 四态 0 违规。
- **动效**：`cubic-bezier(.22,1,.36,1)`，只动 `transform` / `opacity`；滚动 reveal、数字计数、流程播放、hover 抬升，全部在减少动态偏好下关闭。
- **响应式**：1440 / 1024 / 768 / 390 无横向溢出；流程图与分支图在窄屏可横向滚动并带键盘焦点。
- **设计参考**：近黑画布、28px 圆角 bento 卡片、单一琥珀强调色；借鉴 appleslides.com 的版式与 Radix / shadcn / Tailwind / Motion / Lucide 等设计规范（详见页面「设计参考 50」）。

## 边界
- 不用车标、官方图片和他人截图；示意图为自绘或 AI 生成（无品牌）。
- 视线时长是估算，参数可改；价格、阈值、成功线和止损线都是建议值。
- 没有发帖、上架或联系任何人。
