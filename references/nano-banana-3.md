# Gemini Nano Banana 3 调用参考

供 [`../SKILL.md`](../SKILL.md) 第 4 家族「实物与空间」按需读取。连续、离散、关系三类图形一律纯 HTML/SVG 直出，不读本文件。

## 一、准入边界与无密钥回退

- **只准用于两类素材**：
  1. **`transparent`（零文字透明抠图）**：硬件剖面、设备拆解、解剖或建筑截面。模型只负责输出无背景透明 RGBA 实物 PNG（`background: "transparent"`），**严禁在图内生成任何文字、数字、箭头或引线**；结论标题、口径行、SVG 细引线圆点、中文与数字标签、底注全部由外层 HTML/SVG 绘制。
  2. **`generate`（地图与自然场景）**：地形图、空间分布底图、生物或物理场景。图内最多保留极短地名或天然标识，不得生成标题栏、图例框、长句或统计表；密集标注与定量对比一律放外层 HTML/SVG 留白区或下部对齐表。
- **严禁重绘图表**：不得把 HTML/SVG 草稿喂给生图模型美化或重绘（禁 `code -> image`）。
- **无密钥回退**：运行环境既无支持透明底的 `gemini-nano-banana-3` 工具、也未配置 `GEMINI_API_KEY` 时，自动退回纯 HTML/SVG 几何剖面示意图，不中断流程。

## 二、调用方式

按当前环境选择第一条可用路径：

1. **宿主内置 `gemini-nano-banana-3` 生图工具**（如支持 `models.generateImages` 的编程助手）：若网关转发后不支持 `background: "transparent"` 而返回纯白底图，提示词中要求「纯平 `#FFFFFF` 白底、零文字、零地面投影」，生成后用检查器自带抠图命令一步转成去白边透明 RGBA PNG：
   ```bash
   node <skill-dir>/scripts/render.mjs --cutout raw.jpg assets/cutout.png --width 800
   ```
2. **本技能自带官方 Interactions API 脚本**（仅依赖 Python 3 标准库与环境变量 `GEMINI_API_KEY`，原生返回 `background: "transparent"` 透明通道）：

```bash
# 1. 零文字透明底实物剖面抠图（推荐默认）
python3 <skill-dir>/scripts/nb3.py transparent \
  --prompt "Clean isometric 3/4 cutaway of a liquid-cooled copper cold-plate module on a processor package, warm copper micro-channel fins (#C37648) in the cut section, cool steel-blue coolant (#4073B3) inside top manifold ports, brushed neutral gray aluminum housing and dark gray PCB base, isolated object only, ZERO text, ZERO letters, ZERO numbers, ZERO labels, crisp silhouette edges, no floor shadow, no white halo." \
  --ratio 3:2 --size 2K \
  --out assets/cutout.png

# 2. 地图或自然场景底图
python3 <skill-dir>/scripts/nb3.py generate \
  --prompt "Flat editorial topographic relief map of ..., light neutral ground, muted slate rivers, terracotta focal corridor (#C37648), minimal 1-word place names only, no title, no legend box, no frame." \
  --ratio 3:2 --size 2K \
  --out assets/map.png
```

若单张图仅需微调局部细节，复用上一轮 stderr 输出的 `interaction_id` 传入 `--previous-id <ID>`，避免整图重抽。

## 三、Interactions API 协议要点（无 Python 时直调 `curl`）

- **地址**：`POST https://generativelanguage.googleapis.com/v1beta/interactions`
- **必填请求头**：`x-goog-api-key: $GEMINI_API_KEY`、`Content-Type: application/json`、`Api-Revision: 2026-05-20`
- **超时**：`2K` + `thinking_level: "high"` 常需 60～150 秒，`curl` 须传 `--max-time 300`。
- **合法 `aspect_ratio`**：`1:1`、`2:3`、`3:2`（默认）、`3:4`、`4:3`、`4:5`、`5:4`、`9:16`、`16:9`、`21:9`、`1:4`、`4:1`、`1:8`、`8:1`（`16:10` 会返回 HTTP 400）。
- **透明通道**：`"background": "transparent"` 必须搭配 `"mime_type": "image/png"`；嵌入 HTML 前可将超大图等比缩至面板显示尺寸的 2 倍（如宽 `800`～`1000` 像素），兼顾 2 倍屏清晰度与仓库体积。

```bash
curl -sS --fail-with-body --max-time 300 -X POST \
  "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Api-Revision: 2026-05-20" \
  -d '{
    "model": "gemini-nano-banana-3",
    "input": [{"type": "text", "text": "Isolated cutaway subject only, zero text, zero numbers, crisp silhouette, no drop shadow."}],
    "response_format": {
      "type": "image",
      "background": "transparent",
      "mime_type": "image/png",
      "aspect_ratio": "3:2",
      "image_size": "2K"
    },
    "generation_config": {"thinking_level": "high"}
  }' -o resp.json

jq -er '[.steps[] | select(.type == "model_output") | .content[] | select(.type == "image")][0].data' \
  resp.json | base64 -d > assets/cutout.png
```
