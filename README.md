# chart-style

一个给 AI 编程助手（Claude Code、Codex、pi 等支持 `SKILL.md` 的工具）用的作图技能：让生成的每张图只看图就能读出结论和带数字的发现。

- `SKILL.md`：硬规定（配色、字体、阿拉伯数字、直标、来源行）、方法（先写一句话结论、讲故事、标注、实测与推测）、自检。
- `references/`：4 个范例，纯 SVG/CSS，无依赖，可直接照抄结构。数据均为虚构。
- `tools/gen_examples.py`：重新生成范例：`python3 tools/gen_examples.py references`。

## 安装

把整个目录放进助手的技能目录，例如：

```bash
git clone https://github.com/sunflowerday/chart-style-skill ~/.claude/skills/chart-style
```

## 范例

| 走势 | 关系 |
|---|---|
| ![走势](previews/trend.png) | ![关系](previews/relation.png) |
| **拆分** | **图加对齐表** |
| ![拆分](previews/waterfall.png) | ![图加对齐表](previews/chart-table.png) |

## 许可

MIT
