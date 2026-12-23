# chart-style

一个给 AI 编程助手（Claude Code、Codex、pi 等支持 `SKILL.md` 的工具）用的作图技能：先定结论再画图，让没有背景的读者只看图就能读懂。统一浅灰面板、衬线标题配无衬线等宽数字，系列名直接标在图上，不用图例。

按要回答的问题分三类：

- **连续**（折线、对数、散点、图加表）：保留数值轴与水平网格线，用基准线、事件竖线、关键点直标和预测区间串起事实。
- **离散**（堆叠柱、瀑布、Mekko、横条、成对横条）：省去数值轴与网格线，直接标合计与分段，用差值箭头、增长箭头、求和括线和差值列表达比较。
- **关系**（流程、分层、职责）：方框与带字箭头配逐列对齐的职责表，不把机制结论硬画成柱状图。

## 目录结构

- `SKILL.md`：先定结论的步骤、通用硬规定、三类图形的选型与标注语法、交付前自检。
- `references/`：9 个纯 SVG/CSS 无依赖标准范例（数据均为虚构），可直接照抄结构。
- `scripts/gen_examples.py`：一键重新生成全部范例：`python3 scripts/gen_examples.py references`。
- `scripts/render.mjs`：渲染 2 倍 PNG 并检查文字重叠、压线、越界、盖点等版面缺陷，有问题时退出码为 1。需要 Node 20.11 以上和 Playwright（`npm i -g playwright`）。

```bash
node scripts/render.mjs references --out previews   # 渲染并检查
node scripts/render.mjs --self-test                 # 检查器自测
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

## 许可

MIT
