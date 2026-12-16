# 方向 16 · 智能座舱交互拆解周刊（基于公开资料）

在线页面：https://wulinjun007.github.io/sidebiz-16-cockpit-teardown-weekly/

每周一期：挑一个任务（导航、空调、语音、泊车、OTA），对比两款车的公开手册，画流程、列状态与异常、按五个维度打分，每条结论附原文和访问时间。**作者没有实车体验，所有车辆结论都基于公开资料。** 和方向 05（汽车 HMI 知识库）的分工见页面 01 节。

## 页面里有什么
- **拆解评分卡生成器**：3 个系统（Volvo EX30、Polestar 2、虚构的示例车机）× 5 个任务；五个维度是步骤数、视线离路估算、触控目标尺寸、语音容错、异常态；可改估算参数，输出拆解卡、对比图和 Markdown（含 mermaid 流程图），可下载 Markdown / JSON。
- 样刊：`samples/issue-01-nav.md`（生成器导出），分享卡 `media/card-nav.svg`（satori），流程图 `media/mermaid-*.svg`。
- 20 个 GitHub 项目评分（都用 listCommits 核验过）、Top 3 实测、第一性原理 7 问、年薪四档、百倍分析、20 条风险、20 多个思维模型、5 轮去 AI 味记录（`iterations/ROUND_LOG.md`）。

## 数据与来源
- `samples/teardown-data.json`：每一步、每条异常都带原句（英文或中文）和来源键。
- `samples/source-ledger.json`：来源 URL、访问时间、内容哈希，以及每条引文的回查结果。
- 第三方页面的全文副本（`sources/`）只留在本地备查，**不放进仓库**；重新抓取后可用 `trials/t3_ledger.py` 复核。

## 试验（trials/）
| 脚本 | 做什么 |
|---|---|
| `t1_mermaid.mjs` | 生成器输出的 15 段流程图文本用 mermaid 渲染，核对节点数、标签是否超框，另做反向对照 |
| `t2_font.py` + `t2_satori.mjs` | 从系统 TTC 里取出简体字面，satori 排 1080×1440 分享卡，检查右侧溢出 |
| `t3_ledger.py` | 来源账本：curl 抓 HTML → trafilatura 抽正文 → 三层回查引文 |
| `t4_tool.mjs` | 生成器：分数与独立手算一致、下载、参数、键盘、手机宽度、axe |
| `shot16.mjs` | 页面检查和截图 |

```
cd trials && npm i && python3 -m venv .venv && .venv/bin/pip install trafilatura fonttools
.venv/bin/python t2_font.py
python3 -m http.server 8916 --bind 127.0.0.1 &   # 在仓库根目录
node t1_mermaid.mjs && node t2_satori.mjs && node t4_tool.mjs && node shot16.mjs
```

## 边界
- 不用车标、官方图片和他人截图；示意图为自绘或 AI 生成（无品牌）。
- 视线时长是估算，参数可改；价格、阈值、成功线和止损线都是建议值。
- 没有发帖、上架或联系任何人。
