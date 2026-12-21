# chart-style

一个给 AI 编程助手（Claude Code、Codex、pi 等支持 `SKILL.md` 的工具）用的作图技能，按 think-cell 咨询图表的写法出图：顶部一句结论标题，柱类不画数值轴、每个值直接标出，用合计、差值箭头、年均增长箭头标注。

- `SKILL.md`：硬规定（版面四段、字体、千分位、配色、预测斜线）、方法（先写结论标题再选图形、固定标注、数要对得上）、自检。
- `references/`：4 个范例，纯 SVG/CSS，无依赖，可直接照抄结构。数据均为虚构。
- `tools/gen_examples.py`：重新生成范例：`python3 tools/gen_examples.py references`。

## 安装

把整个目录放进助手的技能目录，例如：

```bash
git clone https://github.com/sunflowerday/chart-style-skill ~/.claude/skills/chart-style
```

## 范例

| 堆叠柱 | 利润桥 |
|---|---|
| ![堆叠柱](previews/stacked-column.png) | ![利润桥](previews/waterfall.png) |
| **Mekko** | **排序横条** |
| ![Mekko](previews/mekko.png) | ![排序横条](previews/bar.png) |

## 许可

MIT
