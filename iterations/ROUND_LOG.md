# 方向 16 · 去 AI 味 5 轮迭代记录

整理时间：2026-12-17 07:48（上海时间）。每轮都有可复跑的检查。

## R1 · 引文回查：正文抽取丢掉了异常

- 发现：t3 第一版用 trafilatura.fetch_url 重新抓 14 个来源，全部返回空（0/14）；改用 curl 抓 HTML 后，抽出的正文里只找到 36/41 条引文。漏掉的 5 处都来自 Polestar 页面的「Note」提示框和脚注：「Poor connection may restrict the number of functions available.」「Requires Internet connection.」，两句都是异常条件。另有 Volvo 5 个页面 curl 返回 403。
- 改动：抓取改为 curl -L；核对分三层：抽出的正文 → trafilatura.baseline → 去标签后的整页文本，任何一层找到都算；Volvo 页面只能用 07:23–07:24 保存的副本回查，页面上写明。页面把「引文整页回查」列为最值得移植的机制。
- 检查：`.venv/bin/python trials/t3_ledger.py`
- 结果：重新抓到的来源 0/14 → 9/14；可回查引文 36/41 → 41/41；保存副本 81/81

## R2 · 拆解卡：字体和右侧溢出

- 发现：t2 第一次把系统的 NotoSansCJK-Regular.ttc 直接交给 satori，报「Unsupported OpenType signature ttcf」。换成 OTF 后能出图，但截图里标题的「Google」和第二列分数被裁掉：外层 padding 没有让子元素变窄，内容向右多出约 48 px。标题第三行只剩「一步」两个字。
- 改动：用 fontTools 从 TTC 里取出 Noto Sans CJK SC 存成 OTF；外层和两列都设 box-sizing: border-box，列宽 480；标题缩成「导航设目的地：同是 Google 地图，差在第一步」。加了自动检查：右侧 40 px 边里非底色像素的数量。
- 检查：`node trials/t2_satori.mjs + 截图目检`
- 结果：右边缘非底色像素 5216 → 0；标题 3 行 → 2 行

## R3 · 生成器在手机上撑破页面

- 发现：t4 第一次 17/19：390 px 宽时页面 scrollWidth 是 983，表单和输出列被流程图撑宽（grid 子项默认 min-width:auto）；axe 报 scrollable-region-focusable 4 处，可横向滚动的表格、三分支图和 mermaid 图用键盘进不去。
- 改动：grid 子项统一 min-width:0；可滚动区域加 tabindex=0、role=region 和说明文字。
- 检查：`node trials/t4_tool.mjs`
- 结果：17/19 → 19/19；手机宽度 scrollWidth 983 → ≤ 390；axe 手机状态 1 → 0

## R4 · 流程图第 5 步藏在滚动条后面

- 发现：桌面截图 02-tool：Volvo EX30 导航有 5 步，单行 896 px，放进约 560 px 的卡片里只露出 4 步，最关键的「点开始」要横向滚动才看得到；手机上 SVG 被缩小，步骤文字只有约 6 px；评分表的「步骤数」被挤成一字一行。
- 改动：流程图改为蛇形排列：桌面每行 3 步，640 px 以下每行 2 步，跨过断点时重画；评分表前两列不换行。
- 检查：`node trials/shot16.mjs，查看 02-tool.png 和 08-mobile-card.png`
- 结果：桌面不滚动可见 5/5 步；手机每行 2 步，文字可读

## R5 · 文案与口径

- 发现：套话扫描找到 6 处对比 / 强调句式：「而不是」2 处、「正好是」「恰好」「本身也是」「不靠……靠」。首屏写「5 条异常信息被正文抽取丢掉」，实际是 5 处引用、2 句原文，说多了。另外检查「试驾」是否只出现在否定声明里。
- 改动：6 处改成直接陈述；首屏改为「5 处引用（2 句原文）被正文抽取丢掉」；t4 加一条检查：「试驾」出现次数必须等于「「试驾」」的次数。
- 检查：`node trials/shot16.mjs（套话扫描）+ node trials/t4_tool.mjs`
- 结果：对比句式 6 → 0；首屏数字与 t3 一致；「试驾」只在否定声明里出现
