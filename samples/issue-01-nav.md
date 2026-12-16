# 座舱交互拆解周刊 · 第 1 期（样刊） · 导航设目的地

> 基于公开资料（用户手册、官方支持页、法规与评测机构公告），作者未实车体验；没写到的项目不等于车上没有。评分对象是「公开资料里能看到的交互」。

| 车型 / 系统 | 版本口径 | 总分 | 评了几项 | 步骤 | 视线估算 | 触控目标 | 语音容错 | 异常态 |
|---|---|---|---|---|---|---|---|---|
| Volvo EX30 | 美国站在线支持文章（2024-01 至 2026-05 更新），Google 车载系统 | 20 | 4/5 | 4 | 2 | 未评 | 10 | 0 |
| Polestar 2 | 美国站 2025 款在线手册，Google 车载系统 | 59 | 4/5 | 16 | 8 | 未评 | 15 | 8 |

## Volvo EX30 · 导航设目的地

- 场景：行驶中或出发前
- 版本：美国站在线支持文章（2024-01 至 2026-05 更新），Google 车载系统
- 口径：基于公开资料

### 交互流程

```mermaid
flowchart LR
  S0["点按：点底栏「应用库」图标"]
  S1["查找后点按：在应用库里找到并打开 Google 地图"]
  S0 --> S1
  S2["输入文字：在搜索框输入地址"]
  S1 --> S2
  S3["查找后点按：在推荐和备选路线里选一条"]
  S2 --> S3
  S4["点按：点「开始」"]
  S3 --> S4
```

1. **点按**：点底栏「应用库」图标 — “Press the app library symbol in the bottom bar and open Google Maps.” [来源](https://www.volvocars.com/us/support/car/ex30/article/7cf00c40ce8d4ea2c0a8b04a1e1bd3e2-3827d43fc070c05bc0a8b09725e46443-8664b2fa77a7e089c0a8296870d1a409/)
2. **查找后点按**：在应用库里找到并打开 Google 地图 — “Press the app library symbol in the bottom bar and open Google Maps.” [来源](https://www.volvocars.com/us/support/car/ex30/article/7cf00c40ce8d4ea2c0a8b04a1e1bd3e2-3827d43fc070c05bc0a8b09725e46443-8664b2fa77a7e089c0a8296870d1a409/)
3. **输入文字**：在搜索框输入地址 — “Enter an address or destination in the search field.” [来源](https://www.volvocars.com/us/support/car/ex30/article/7cf00c40ce8d4ea2c0a8b04a1e1bd3e2-3827d43fc070c05bc0a8b09725e46443-8664b2fa77a7e089c0a8296870d1a409/)
4. **查找后点按**：在推荐和备选路线里选一条 — “Select your preferred route.” [来源](https://www.volvocars.com/us/support/car/ex30/article/7cf00c40ce8d4ea2c0a8b04a1e1bd3e2-3827d43fc070c05bc0a8b09725e46443-8664b2fa77a7e089c0a8296870d1a409/)
5. **点按**：点「开始」 — “Select start.” [来源](https://www.volvocars.com/us/support/car/ex30/article/7cf00c40ce8d4ea2c0a8b04a1e1bd3e2-3827d43fc070c05bc0a8b09725e46443-8664b2fa77a7e089c0a8296870d1a409/)

### 状态与反馈（异常态）

- 所引页面没有写。

### 评分

- 步骤数：4/20（主路径 5 次操作（系统自动和等待不计））
- 视线离路估算：2/20（估算累计 11 秒，单次最长 1.5 秒（参照 NHTSA 2 秒 / 12 秒））
- 触控目标尺寸：未评（公开资料没有尺寸，填入实测或官方数据后才评）
- 语音容错：10/20（资料里写明 2 项（每项 5 分））
- 异常态说明：0/20（资料里写明 0 种异常或恢复（每种 4 分））
- 总分：20/100（评了 4/5 项，按已评项平均）

### 亮点（判断）
语音和方向盘物理键都能替代整条触控路径。

### 问题（判断）
触控路径要先进应用库再找地图，比把地图放在首页多一步（判断）。

### 改进建议
把最近目的地放进上下文栏，行驶中优先给语音入口（建议）。

## Polestar 2 · 导航设目的地

- 场景：行驶中或出发前
- 版本：美国站 2025 款在线手册，Google 车载系统
- 口径：基于公开资料

### 交互流程

```mermaid
flowchart LR
  S0["查找后点按：在主页或应用视图打开地图"]
  S1["输入文字：在搜索框输入地址"]
  S0 --> S1
  S2(["系统自动：系统给出路线（蓝色），备选为灰色"])
  S1 --> S2
  S3(["系统自动：仪表和语音导航开始"])
  S2 --> S3
  B0["查找后点按：想换路线：点路线总览图标再选"]
  S0 -.-> B0
  E0{{"异常：写明信号差时语音可用功能变少"}}
  S3 -.- E0
  E1{{"异常：提醒第三方地图的功能可能变化"}}
  S3 -.- E1
```

1. **查找后点按**：在主页或应用视图打开地图 — “Open Maps in Home view or App view” [来源](https://www.polestar.com/us/manual/polestar-2/2025/article/49636e6a248563c6c0a801511acaab51/)
2. **输入文字**：在搜索框输入地址 — “Enter an address or location in the search field.” [来源](https://www.polestar.com/us/manual/polestar-2/2025/article/49636e6a248563c6c0a801511acaab51/)
3. **系统自动**：系统给出路线（蓝色），备选为灰色 — “A route is suggested and shown in blue on the map.” [来源](https://www.polestar.com/us/manual/polestar-2/2025/article/49636e6a248563c6c0a801511acaab51/)
4. **系统自动**：仪表和语音导航开始 — “Instructions in the instrument panel and voice guidance” [来源](https://www.polestar.com/us/manual/polestar-2/2025/article/49636e6a248563c6c0a801511acaab51/)

分支：
- 想换路线：点路线总览图标再选 — “tap the icon for route overview and select an alternative route”

### 状态与反馈（异常态）

- 写明信号差时语音可用功能变少 — “Poor connection may restrict the number of functions available.”
- 提醒第三方地图的功能可能变化 — “Availability, design and functionality may change or vary.”

### 评分

- 步骤数：16/20（主路径 2 次操作（系统自动和等待不计））
- 视线离路估算：8/20（估算累计 7.5 秒，单次最长 1.5 秒（参照 NHTSA 2 秒 / 12 秒））
- 触控目标尺寸：未评（公开资料没有尺寸，填入实测或官方数据后才评）
- 语音容错：15/20（资料里写明 3 项（每项 5 分））
- 异常态说明：8/20（资料里写明 2 种异常或恢复（每种 4 分））
- 总分：59/100（评了 4/5 项，按已评项平均）

> 资料缺口：手册没写是否需要点「开始」，第 4 步按原文记为自动开始，待查证。

### 亮点（判断）
Home 视图就有地图，触控路径比进应用库短。

### 问题（判断）
是否需要确认开始，公开资料没写清（资料缺口）。

### 改进建议
周刊里把这一步标为待查证，补到店或官方视频再确认（建议）。

## 来源（访问时间为上海时间）

- Volvo EX30 支持页：Finding and selecting a navigation destination：https://www.volvocars.com/us/support/car/ex30/article/7cf00c40ce8d4ea2c0a8b04a1e1bd3e2-3827d43fc070c05bc0a8b09725e46443-8664b2fa77a7e089c0a8296870d1a409/（访问 2026-12-17 07:24（上海时间））
- Volvo EX30 支持页：Using voice control：https://www.volvocars.com/us/support/car/ex30/article/c1772633d3b95aacc0a8cc37250ab5bd-d30d299be1971d06c0a8cc537088051d-8664b2fa77a7e089c0a8296870d1a409/（访问 2026-12-17 07:24（上海时间））
- Polestar 2（2025）手册：Getting directions with Google Maps：https://www.polestar.com/us/manual/polestar-2/2025/article/49636e6a248563c6c0a801511acaab51/（访问 2026-12-17 07:24（上海时间））
- Polestar 2（2025）手册：Voice control with Google Gemini：https://www.polestar.com/us/manual/polestar-2/2025/article/6d163814fe944a42c0a801514b8487a7（访问 2026-12-17 07:24（上海时间））

## 参数（建议值）

视线估算：点按 1 秒、查找后点按 1.5 秒、输入文字每次看屏 1.2 秒、拖动 1.3 秒、实体键 0.5 秒；语音和系统自动不计。触控目标对照 12 mm。这些是作者设定的估算参数，不是实测。