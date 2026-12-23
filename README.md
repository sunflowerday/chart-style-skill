# chart-style

一个给 AI 编程助手（Claude Code、Codex、pi 等支持 `SKILL.md` 的工具）用的作图技能：先分流（纯文字问答不画图，纯规格对比直接写原生 Markdown/HTML 表格），再定结论后动笔，让没有背景的读者只看图就能读懂。统一 `#FAFAFA` 浅灰面板、衬线标题配无衬线等宽数字，系列名直接标在图上，不用图例。

按要回答的问题分四类：

- **连续**（折线、对数、散点、图加表）：保留数值轴与水平网格线，用基准线、事件竖线、关键点直标和预测区间串起事实。
- **离散**（堆叠柱、瀑布、Mekko、横条、成对横条）：省去数值轴与网格线，直接标合计与分段，用差值箭头、增长箭头、求和括线和差值列表达比较。
- **关系**（流程、分层、职责）：方框与带字箭头配逐列对齐的职责表，不把机制结论硬画成柱状图。
- **实物与空间**（硬件剖面、结构拆解、地图场景）：用 `gemini-nano-banana-3` 生成零文字透明底实物抠图（或地图场景底图），所有标题、细引线锚点与中文/数字标签仍由 HTML/SVG 绘制在留白区；严禁重绘前三类图表，未配生图密钥时退回纯 SVG。

## 目录结构

- `SKILL.md`：画前分流、先定结论的步骤、通用硬规定、四类图形的选型与标注语法、交付前自检。
- `references/`：10 个标准 HTML 范例（数据均为虚构，含 `assets/cutaway-cutout.png` 透明剖面素材）及 `nano-banana-3.md` 生图调用参考。
- `scripts/gen_examples.py`：零 API 依赖一键重新生成全部 10 份范例：`python3 scripts/gen_examples.py references`。
- `scripts/nb3.py`：仅用 Python 3 标准库的 `gemini-nano-banana-3` Interactions API 脚本（`transparent` 透明抠图 / `generate` 场景底图，需 `GEMINI_API_KEY`）。
- `scripts/render.mjs`：渲染 2 倍 PNG 并检查文字重叠、压线、越界、盖点、图片漏载/拉伸、光栅压字、引线指空等版面缺陷（另带 `--cutout` 可将白底生图转为透明 RGBA PNG），有问题时退出码为 1。需要 Node 20.11 以上和 Playwright（`npm i -g playwright`）。

```bash
node scripts/render.mjs references --out previews                # 渲染并检查全部 10 份范例
node scripts/render.mjs --cutout raw.jpg out.png --width 800     # 白底实物图转透明 RGBA 抠图
node scripts/render.mjs --self-test                              # 检查器自测（16 项缺陷 + 2 项合法基准）
```

## 安装

```bash
git clone https://github.com/sunflowerday/chart-style ~/.claude/skills/chart-style
```

## 范例预览

### 一、连续

| 对数多折线 + 事件竖线 + 预测区间带 | 双量散点 + 拟合趋势线 + 同成本量差 |
|---|---|
| ![对数多折线](previews/trend-log.png) | ![散点拟合](previews/scatter-fit.png) |

| 多阶段序列 + 列严格对齐证据表 |
|---|
| ![图加对齐表](previews/chart-table.png) |

### 二、离散

| 免纵轴堆叠柱 + 柱顶合计 + 年均增长箭头 | 免纵轴截断瀑布桥 + 差值箭头 + 求和括线 |
|---|---|
| ![堆叠柱](previews/stacked-column.png) | ![瀑布桥](previews/waterfall.png) |
| **免纵轴 Mekko 双维份额图** | **免纵轴排序横条 + 目标虚线 + 右侧差值列** |
| ![Mekko](previews/mekko.png) | ![排序横条](previews/bar.png) |

| 成对横条 + 右侧差值列 |
|---|
| ![成对横条](previews/paired-bar.png) |

### 三、关系

| 方框与带字箭头 + 逐列对齐职责表 |
|---|
| ![关系图](previews/relation.png) |

### 四、实物与空间

| 零文字透明底实物剖面抠图 + 留白区 SVG 细引线带数直标 |
|---|
| ![硬件剖面](previews/cutaway.png) |

## 许可

MIT
