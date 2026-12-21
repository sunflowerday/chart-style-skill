# chart-style

一个给 AI 编程助手（Claude Code、Codex、pi 等支持 `SKILL.md` 的工具）用的作图技能：统一浅灰面板、衬线标题配无衬线等宽数字、零图例直标与客观结论标题，并按**连续序列**与**离散结构**两类图形家族分治：

- **连续与机制家族（折线 / 对数 / 散点 / 图加对齐表）**：保留细数值轴与水平网格线（跨数量级用对数刻度），用参照基准线、事件日期竖虚线、关键点带数直标、实测/预测分界与浅灰区间带串联事实链。
- **离散与结构家族（堆叠柱 / 瀑布拆解桥 / Mekko / 排序横条）**：吸收 think-cell 语法，省去冗余数值轴与网格线，柱顶加粗标合计、分段居中直标，用差值箭头、年均增长箭头、截断符 `//`、轴下求和括线、预测斜线加 `E` 与右侧差值列定量表达比较。

## 目录结构

- `SKILL.md`：通用硬规定、双图形家族选型与标注语法、零背景读者盲测自检。
- `references/`：7 个纯 SVG/CSS 无依赖标准范例（数据均为虚构），可直接照抄结构。
- `scripts/gen_examples.py`：一键重新生成全部范例：`python3 scripts/gen_examples.py references`。

## 安装

```bash
git clone https://github.com/sunflowerday/chart-style-skill ~/.claude/skills/chart-style
```

## 范例预览

### 一、连续与机制家族

| 对数多折线 + 事件竖线 + 预测区间带 | 双量散点 + 拟合趋势线 + 同成本量差 |
|---|---|
| ![对数多折线](previews/trend-log.png) | ![散点拟合](previews/scatter-fit.png) |

| 多阶段序列 + 列严格对齐证据表 |
|---|
| ![图加对齐表](previews/chart-table.png) |

### 二、离散与结构家族

| 免纵轴堆叠柱 + 柱顶合计 + 年均增长箭头 | 免纵轴截断瀑布桥 + 差值箭头 + 求和括线 |
|---|---|
| ![堆叠柱](previews/stacked-column.png) | ![瀑布桥](previews/waterfall.png) |
| **免纵轴 Mekko 双维份额图** | **免纵轴排序横条 + 目标虚线 + 右侧差值列** |
| ![Mekko](previews/mekko.png) | ![排序横条](previews/bar.png) |

## 许可

MIT
