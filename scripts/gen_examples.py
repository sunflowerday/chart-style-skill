"""Regenerate every reference chart in references/*.html from neutral fictional data.

Usage:
    python3 scripts/gen_examples.py references
"""
from __future__ import annotations

import math
from pathlib import Path
import shutil
import sys

ACC = "#C37648"
BLUE = "#4073B3"
DARK = "#4A4A4A"
MID = "#9A9A9A"
LIGHT = "#BDBDBD"
PALE = "#D2D2D2"
GRID = "#E3E3E3"
BAND = "#E6E6E6"
PANEL = "#FAFAFA"

SERIF = '"Palatino", "Palatino Linotype", "TeX Gyre Pagella", "Songti SC", "Source Han Serif SC", "Noto Serif CJK SC", serif'
SANS = '"Helvetica Neue", Arial, "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif'


def esc(text: object) -> str:
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fmt_int(val: int) -> str:
    sign = "−" if val < 0 else ""
    return f"{sign}{abs(val):,}"


def T(
    x: float,
    y: float,
    text: object,
    size: float = 12,
    fill: str = "#222",
    anchor: str = "start",
    bold: bool = False,
) -> str:
    wt = "700" if bold else "400"
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
        f'text-anchor="{anchor}" font-weight="{wt}">{esc(text)}</text>'
    )


def L(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    stroke: str = "#888",
    width: float = 1.0,
    dash: str | None = None,
) -> str:
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{width}"{d}/>'
    )


def R(
    x: float,
    y: float,
    w: float,
    h: float,
    fill: str,
    rx: float = 0,
    extra: str = "",
) -> str:
    r = f' rx="{rx}"' if rx else ""
    ext = f" {extra}" if extra else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{r}{ext}/>'


def svg_wrap(w: int, h: int, parts: list[str]) -> str:
    body = "".join(parts)
    return (
        f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'xmlns="http://www.w3.org/2000/svg" '
        f"style='font-family:{SANS};font-variant-numeric:tabular-nums;display:block'>"
        f"{body}</svg>"
    )


def page(title: str, scope: str, body_html: str, note: str, width: int = 800) -> str:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>{esc(title)}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: #FFFFFF;
    padding: 20px;
    font-variant-numeric: tabular-nums;
    -webkit-font-smoothing: antialiased;
  }}
  .panel {{
    width: {width}px;
    background: {PANEL};
    padding: 24px 26px 18px 26px;
  }}
  h1 {{
    font-family: {SERIF};
    font-size: 19px;
    font-weight: 700;
    color: #1A1A1A;
    line-height: 1.32;
    margin-bottom: 4px;
  }}
  .scope {{
    font-family: {SERIF};
    font-size: 12.5px;
    color: #666666;
    line-height: 1.35;
    margin-bottom: 12px;
  }}
  .note {{
    font-family: {SERIF};
    font-size: 11px;
    color: #777777;
    line-height: 1.45;
    margin-top: 10px;
  }}
  table.aligned {{
    width: 100%;
    border-collapse: collapse;
    font-family: {SANS};
    font-size: 11.5px;
    color: #333333;
    margin-top: 6px;
  }}
  table.aligned th, table.aligned td {{
    padding: 6px 8px;
    text-align: left;
    vertical-align: top;
    border-bottom: 1px solid #E3E3E3;
    line-height: 1.38;
  }}
  table.aligned th {{
    font-weight: 700;
    border-top: 1.2px solid #888888;
    border-bottom: 1px solid #BBBBBB;
  }}
  table.aligned td.row-hd, table.aligned th.row-hd {{
    color: #666666;
    font-weight: 600;
    padding-left: 2px;
  }}
</style>
</head>
<body>
  <figure class="panel">
    <h1>{esc(title)}</h1>
    <div class="scope">{esc(scope)}</div>
    {body_html}
    <div class="note">{esc(note)}</div>
  </figure>
</body>
</html>
"""


def gen_trend_log() -> str:
    W, H = 748, 360
    x0, x1 = 48, 542
    y0, y1 = 22, 314
    vmin, vmax = 0.72, 36.0

    def X(i: float) -> float:
        return x0 + (x1 - x0) * i / 15.0

    def Y(v: float) -> float:
        return y1 - (y1 - y0) * (math.log10(v) - math.log10(vmin)) / (math.log10(vmax) - math.log10(vmin))

    g: list[str] = []
    for tv, lbl in [(1, "1×"), (2, "2×"), (5, "5×"), (10, "10×"), (20, "20×")]:
        yy = Y(tv)
        is_base = tv == 1
        g.append(L(x0, yy, x1, yy, "#888" if is_base else GRID, 1.15 if is_base else 1.0, "4,3" if is_base else None))
        g.append(T(x0 - 8, yy + 4, lbl, 11.5, "#555", "end"))
    g.append(T(x1 - 4, Y(1) + 15, "2024Q1 基线 1.0×", 11, "#666", "end"))

    own_meas = [1.0, 1.15, 1.32, 1.50, 1.75, 2.35, 3.20, 4.45, 6.10, 8.30, 11.2]
    own_proj = [11.2, 13.0, 15.5, 18.2, 21.0, 24.2]
    band_hi = [11.2, 13.8, 17.2, 21.2, 25.8, 31.0]
    band_lo = [11.2, 12.1, 13.7, 15.3, 16.8, 18.4]
    peer_meas = [1.0, 1.08, 1.18, 1.30, 1.45, 1.65, 1.88, 2.18, 2.52, 2.92, 3.4]
    peer_proj = [3.4, 3.8, 4.25, 4.72, 5.24, 5.8]
    legacy = [1.0, 1.03, 1.06, 1.10, 1.13, 1.16, 1.19, 1.22, 1.25, 1.28, 1.3]

    pts_band = [f"{X(10 + k):.1f},{Y(band_hi[k]):.1f}" for k in range(6)] + [
        f"{X(10 + k):.1f},{Y(band_lo[k]):.1f}" for k in reversed(range(6))
    ]
    g.append(f'<polygon points="{" ".join(pts_band)}" fill="{BAND}" opacity="0.88"/>')

    xe = X(4)
    g.append(L(xe, y0 + 4, xe, y1, "#AAA", 1.0, "3,3"))
    g.append(T(xe + 6, y0 + 15, "2025Q1 上线连续批处理 v2", 11, ACC, "start", True))
    g.append(T(xe + 6, y0 + 30, "年化增速由 1.75× 升至 3.45×", 11, "#666", "start"))

    xt = X(10)
    g.append(L(xt, y0 + 4, xt, y1, "#777", 1.1, "4,3"))
    g.append(T(xt - 5, y0 + 15, "实测", 11, "#666", "end"))
    g.append(T(xt + 5, y0 + 15, "预测", 11, "#666", "start"))

    def poly(vals: list[float], start_idx: int, col: str, w: float, dash: str | None = None) -> str:
        pts = " ".join(f"{X(start_idx + k):.1f},{Y(v):.1f}" for k, v in enumerate(vals))
        d = f' stroke-dasharray="{dash}"' if dash else ""
        return f'<polyline fill="none" stroke="{col}" stroke-width="{w}"{d} points="{pts}"/>'

    g.append(poly(legacy, 0, MID, 1.5))
    g.append(poly(peer_meas, 0, BLUE, 1.8))
    g.append(poly(peer_proj, 10, BLUE, 1.6, "5,4"))
    g.append(poly(own_meas, 0, ACC, 2.4))
    g.append(poly(own_proj, 10, ACC, 2.0, "5,4"))

    for idx, val, col, hollow in [
        (4, 1.75, ACC, False),
        (10, 11.2, ACC, False),
        (15, 24.2, ACC, True),
        (10, 3.4, BLUE, False),
        (15, 5.8, BLUE, True),
        (10, 1.3, MID, False),
    ]:
        cx, cy = X(idx), Y(val)
        fill = PANEL if hollow else col
        g.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.4" fill="{fill}" stroke="{col}" stroke-width="1.8"/>')

    g.append(T(X(4) - 8, Y(1.75) - 14, "1.75×", 11, ACC, "end", True))
    g.append(T(X(10) - 8, Y(11.2) - 8, "11.2×", 11.5, ACC, "end", True))
    g.append(T(X(10) - 8, Y(3.4) - 8, "3.4×", 11, BLUE, "end"))

    g.append(T(x1 + 8, Y(24.2) - 3, "自研引擎 24.2× (2027Q4E)", 12, ACC, "start", True))
    g.append(T(x1 + 8, Y(24.2) + 13, "情景区间 18.4×–31.0×", 11, "#666", "start"))
    g.append(T(x1 + 8, Y(5.8) + 4, "开源基准 5.8× (全程年均 1.6×)", 11.5, BLUE, "start"))
    g.append(T(X(10) + 8, Y(1.3) + 4, "静态批处理 1.3× (2026Q3)", 11, "#777", "start"))

    g.append(L(x0, y1, x1, y1, "#888", 1.0))
    for idx, lbl in [(0, "2024Q1"), (4, "2025Q1"), (8, "2026Q1"), (10, "2026Q3"), (15, "2027Q4E")]:
        xx = X(idx)
        g.append(L(xx, y1, xx, y1 + 4, "#888", 1.0))
        g.append(T(xx, y1 + 18, lbl, 11.5, "#444", "middle"))

    return page(
        "自研推理吞吐 10 个季度升至 11.2 倍，连续批处理上线后年化倍数升至 3.45×",
        "单卡有效吞吐倍数，2024Q1 通用引擎 = 1.0×，对数刻度",
        svg_wrap(W, H, g),
        "注：实线与实心点为实测（截至 2026Q3）；折线延伸虚线与空心点为 2027Q4E 预测，浅灰带为自研引擎 20–80 分位情景区间。来源：示例数据（虚构）。",
    )


def gen_scatter_fit() -> str:
    W, H = 748, 368
    x0, x1 = 62, 680
    y0, y1 = 20, 312
    xmin, xmax = 0.4, 3.2
    ymin, ymax = 0.0, 480.0

    def X(v: float) -> float:
        return x0 + (x1 - x0) * (v - xmin) / (xmax - xmin)

    def Y(v: float) -> float:
        return y1 - (y1 - y0) * (v - ymin) / (ymax - ymin)

    # Fit line for conventional row/doc engines: y = 60 * x + 12 (at x=1.8 -> 120 QPS)
    fit = lambda x: 60.0 * x + 12.0

    g: list[str] = []
    for yv in [0, 120, 240, 360, 480]:
        yy = Y(yv)
        g.append(L(x0, yy, x1, yy, "#888" if yv == 0 else GRID, 1.0))
        g.append(T(x0 - 8, yy + 4, str(yv), 11.5, "#555", "end"))

    for xv in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]:
        xx = X(xv)
        g.append(L(xx, y1, xx, y1 + 4, "#888", 1.0))
        g.append(T(xx, y1 + 18, f"{xv:.1f}", 11.5, "#444", "middle"))

    # Axis titles (scatter is the unique chart form requiring both axis titles)
    g.append(T((x0 + x1) / 2, y1 + 42, "单百万次写入成本（元）", 12, "#444", "middle", True))
    g.append(
        f'<text x="15" y="{(y0 + y1) / 2:.1f}" font-size="12" fill="#444" '
        f'text-anchor="middle" font-weight="700" transform="rotate(-90 15 {(y0 + y1) / 2:.1f})">'
        "高并发查询吞吐（QPS）</text>"
    )

    # Fitted trend dashed line across x=0.55..3.05
    g.append(L(X(0.55), Y(fit(0.55)), X(3.05), Y(fit(3.05)), "#777", 1.4, "5,4"))
    g.append(T(X(3.05), Y(fit(3.05)) - 18, "传统行存与文档拟合线（每 +1 元 +60 QPS）", 11, "#666", "end"))

    peers = [
        (0.62, 46), (0.78, 65), (0.92, 61), (1.05, 82), (1.18, 76),
        (1.34, 98), (1.48, 94), (1.62, 115), (1.76, 110), (1.95, 134),
        (2.12, 132), (2.28, 155), (2.45, 152), (2.62, 176), (2.88, 180),
    ]
    for px, py in peers:
        g.append(f'<circle cx="{X(px):.1f}" cy="{Y(py):.1f}" r="4.0" fill="{PANEL}" stroke="#9A9A9A" stroke-width="1.5"/>')
    g.append(T(X(2.55), Y(92), "15 款传统行存与文档引擎", 11, "#777", "middle"))

    # Named peer: in-memory cache engine (2.7, 310)
    g.append(f'<circle cx="{X(2.70):.1f}" cy="{Y(310):.1f}" r="4.8" fill="{BLUE}"/>')
    g.append(T(X(2.70), Y(310) - 11, "内存缓存引擎（2.7 元，310 QPS）", 11.5, BLUE, "middle", True))

    # Focal outlier: hybrid columnar engine (1.8, 420) vs fit(1.8) = 120
    xf, yf_actual, yf_fit = X(1.80), Y(420), Y(120)
    g.append(L(xf, yf_fit - 3, xf, yf_actual + 7, ACC, 1.3, "3,3"))
    g.append(f'<circle cx="{xf:.1f}" cy="{yf_fit:.1f}" r="3.2" fill="#777"/>')
    g.append(f'<circle cx="{xf:.1f}" cy="{yf_actual:.1f}" r="5.4" fill="{ACC}"/>')

    g.append(T(xf + 10, yf_actual + 4, "混合列存引擎：420 QPS（1.8 元）", 12, ACC, "start", True))
    ymid = (yf_actual + yf_fit) / 2
    g.append(T(xf - 10, ymid - 4, "同为 1.8 元成本：较拟合值 120 QPS", 11.5, "#444", "end"))
    g.append(T(xf - 10, ymid + 13, "高出 +300 QPS（达 3.5 倍）", 11.5, ACC, "end", True))

    return page(
        "混合列存引擎在 1.8 元成本下达 420 QPS，为同成本拟合值的 3.5 倍",
        "17 款生产存储引擎实测基准（2026Q3，单节点 16 核同负载）",
        svg_wrap(W, H, g),
        "注：虚线为 15 款传统行存与文档引擎的最小二乘拟合（y = 60x + 12，x = 1.8 时拟合值为 120 QPS）。来源：示例数据（虚构）。",
    )


def gen_chart_table() -> str:
    W, H = 748, 250
    # Left label column = 128px, 3 equal 5-month stage columns = 200px each -> x0=128, x1=728
    x0, x1 = 128, 728
    y0, y1 = 18, 212
    ymax = 60.0

    months = [
        "25.07", "08", "09", "10", "11",
        "25.12", "26.01", "02", "03", "04",
        "26.05", "06", "07", "08", "09",
    ]
    vals = [42, 55, 46, 51, 46, 25, 16, 23, 14, 12, 6, 4, 3, 4, 3]
    col_w = (x1 - x0) / 3.0  # 200px per 5-month phase

    def X(i: int) -> float:
        phase = i // 5
        idx_in = i % 5
        px0 = x0 + phase * col_w
        return px0 + col_w * (idx_in + 0.5) / 5.0

    def Y(v: float) -> float:
        return y1 - (y1 - y0) * (v / ymax)

    g: list[str] = []
    for yv in [0, 20, 40, 60]:
        yy = Y(yv)
        g.append(L(x0, yy, x1, yy, "#888" if yv == 0 else GRID, 1.0))
        g.append(T(x0 - 10, yy + 4, f"{yv} 分", 11.5, "#555", "end"))

    # SLA ceiling reference line: 21.6 min/month (99.95%)
    ysla = Y(21.6)
    g.append(L(x0, ysla, x1, ysla, "#777", 1.1, "4,3"))
    g.append(T(x1 - 4, ysla - 6, "99.95% SLA 上限：21.6 分钟/月", 11, "#555", "end"))

    # Stage dividers aligned exactly with HTML table column boundaries (x0+200, x0+400)
    for b_idx, lbl in [(1, "2025.12 接入自动探活"), (2, "2026.05 上线双活网关")]:
        xb = x0 + b_idx * col_w
        g.append(L(xb, y0, xb, y1 + 26, "#999", 1.1, "3,3"))
        g.append(T(xb + 6, y0 + 13, lbl, 11, BLUE if b_idx == 1 else ACC, "start", True))

    # Segment mean lines per phase: 48, 18, 4
    phase_specs = [
        (0, 5, 48, DARK, "阶段均值 48 分钟", 34, 0),
        (5, 10, 18, BLUE, "阶段均值 18 分钟", 28, 0),
        (10, 15, 4, ACC, "阶段均值 4 分钟（较首阶段 −92%）", -34, 10),
    ]
    for s_i, e_i, mean_v, col, mlbl, dy, dx in phase_specs:
        px_a = x0 + (s_i // 5) * col_w + 8
        px_b = x0 + (e_i // 5) * col_w - 8
        g.append(L(px_a, Y(mean_v), px_b, Y(mean_v), col, 1.2, "2,2"))
        g.append(T((px_a + px_b) / 2 + dx, Y(mean_v) + dy, mlbl, 11, col, "middle", True))

    # Continuous polyline colored by phase
    for s_i, e_i, col in [(0, 5, MID), (4, 10, BLUE), (9, 15, ACC)]:
        pts = " ".join(f"{X(i):.1f},{Y(vals[i]):.1f}" for i in range(s_i, e_i))
        g.append(f'<polyline fill="none" stroke="{col}" stroke-width="2.2" points="{pts}"/>')

    for i, v in enumerate(vals):
        col = MID if i < 5 else (BLUE if i < 10 else ACC)
        g.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="3.2" fill="{col}"/>')
        if i in (1, 7, 14):
            g.append(T(X(i), Y(v) - 8, str(v), 11, "#333" if i < 10 else ACC, "middle", i >= 10))
        elif i in (5, 10):
            g.append(T(X(i) + 7, Y(v) - 5, str(v), 11, BLUE if i == 5 else ACC, "start", True))
        if i in (0, 2, 4, 5, 7, 9, 10, 12, 14):
            g.append(T(X(i), y1 + 17, months[i], 10.8, "#555", "middle"))

    table_html = f"""
    <table class="aligned" style="width:728px;table-layout:fixed">
      <colgroup>
        <col style="width:128px">
        <col style="width:200px">
        <col style="width:200px">
        <col style="width:200px">
      </colgroup>
      <thead>
        <tr>
          <th class="row-hd">阶段对比维度</th>
          <th style="color:{DARK}">单区主备（25.07–11）</th>
          <th style="color:{BLUE}">半自动切流（25.12–26.04）</th>
          <th style="color:{ACC}">双活自动切流（26.05–09）</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td class="row-hd">故障切流方式</td>
          <td>人工确认后修改主备 DNS</td>
          <td>探活告警触发脚本切流</td>
          <td>双活网关自动摘除故障节点</td>
        </tr>
        <tr>
          <td class="row-hd">单次恢复耗时</td>
          <td>中位数 14 分钟</td>
          <td>中位数 3.5 分钟</td>
          <td><strong style="color:{ACC}">中位数 25 秒</strong></td>
        </tr>
        <tr>
          <td class="row-hd">超 SLA 月数</td>
          <td>5 个月均超上限</td>
          <td>2 个月超上限（25、23 分）</td>
          <td><strong style="color:{ACC}">0 个月（连续 5 个月达标）</strong></td>
        </tr>
      </tbody>
    </table>
    """

    return page(
        "双活网关上线后月均中断由 48 分钟降至 4 分钟，恢复耗时缩至 25 秒",
        "核心支付网关月度不可用时长，分钟，2025 年 7 月至 2026 年 9 月",
        svg_wrap(W, H, g) + table_html,
        "注：99.95% 月度可用率对应单月不可用上限 21.6 分钟；下表三列与上图三个 5 个月阶段严格对齐。来源：示例数据（虚构）。",
    )


def gen_stacked_column() -> str:
    W, H = 748, 345
    x0, x1 = 26, 566
    y0, y1 = 62, 298
    years = ["2022", "2023", "2024", "2025", "2026E"]
    # Bottom to top: East, South+North, Overseas (focal)
    east = [38, 44, 51, 58, 66]
    south_north = [22, 25, 27, 30, 33]
    overseas = [6, 9, 14, 21, 30]
    totals = [east[i] + south_north[i] + overseas[i] for i in range(5)]  # 66, 78, 92, 109, 129
    vmax = 140.0

    def Y(v: float) -> float:
        return y1 - (y1 - y0) * (v / vmax)

    gap = (x1 - x0) / len(years)
    bw = gap * 0.56

    g: list[str] = [
        '<defs>'
        f'<pattern id="h-acc" width="7" height="7" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">'
        f'<rect width="7" height="7" fill="{ACC}"/><line x1="0" y1="0" x2="0" y2="7" stroke="#FFF" stroke-width="1.5" stroke-opacity="0.48"/></pattern>'
        f'<pattern id="h-light" width="7" height="7" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">'
        f'<rect width="7" height="7" fill="{LIGHT}"/><line x1="0" y1="0" x2="0" y2="7" stroke="#FFF" stroke-width="1.5" stroke-opacity="0.55"/></pattern>'
        f'<pattern id="h-mid" width="7" height="7" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">'
        f'<rect width="7" height="7" fill="{MID}"/><line x1="0" y1="0" x2="0" y2="7" stroke="#FFF" stroke-width="1.5" stroke-opacity="0.5"/></pattern>'
        '</defs>'
    ]

    centers: list[float] = []
    last_mids: list[float] = []
    for i, yr in enumerate(years):
        cx = x0 + gap * (i + 0.5)
        centers.append(cx)
        bx = cx - bw / 2
        is_est = yr.endswith("E")
        segs = [
            (east[i], "url(#h-mid)" if is_est else MID, "#FFF", MID),
            (south_north[i], "url(#h-light)" if is_est else LIGHT, "#222", LIGHT),
            (overseas[i], "url(#h-acc)" if is_est else ACC, "#FFF", ACC),
        ]
        cur = 0.0
        for s_idx, (val, fill, txt_col, base_col) in enumerate(segs):
            yt = Y(cur + val)
            yb = Y(cur)
            bh = yb - yt
            g.append(R(bx, yt, bw, bh, fill, 0, 'stroke="#FAFAFA" stroke-width="1"'))
            ymid = (yt + yb) / 2
            if i == len(years) - 1:
                last_mids.append(ymid)
            if bh >= 17:
                if is_est:
                    g.append(R(cx - 13, ymid - 8, 26, 16, base_col, 3))
                g.append(T(cx, ymid + 4, str(val), 12, txt_col, "middle", s_idx == 2))
            else:
                # Thin segment: short leader line to the left
                g.append(L(bx - 10, ymid, bx - 2, ymid, ACC, 1.0))
                g.append(T(bx - 13, ymid + 4, str(val), 11.5, ACC, "end", True))
            cur += val

        g.append(T(cx, Y(totals[i]) - 8, str(totals[i]), 13, "#1A1A1A", "middle", True))
        g.append(T(cx, y1 + 19, yr, 12, "#222", "middle", is_est))

    # Baseline only (no value axis, no gridlines)
    g.append(L(x0, y1, x1, y1, "#555", 1.2))

    # CAGR growth arrow from 2022 total (66) to 2026E total (129): +18% CAGR
    x_a, x_b = centers[0], centers[-1]
    y_top = 20
    g.append(L(x_a, Y(totals[0]) - 24, x_a, y_top, "#444", 1.1))
    g.append(L(x_a, y_top, x_b, y_top, "#444", 1.1))
    g.append(L(x_b, y_top, x_b, Y(totals[-1]) - 30, "#444", 1.1))
    ay = Y(totals[-1]) - 25
    g.append(f'<polygon points="{x_b:.1f},{ay:.1f} {x_b - 4:.1f},{ay - 7:.1f} {x_b + 4:.1f},{ay - 7:.1f}" fill="#444"/>')
    mx = (x_a + x_b) / 2
    g.append(R(mx - 48, y_top - 12, 96, 23, PANEL, 11.5, 'stroke="#666" stroke-width="1.1"'))
    g.append(T(mx, y_top + 4, "+18% 年均", 12, "#222", "middle", True))

    # Direct series labels aligned to rightmost column segments
    rx = centers[-1] + bw / 2 + 12
    g.append(T(rx, last_mids[2] - 2, "海外", 12, ACC, "start", True))
    g.append(T(rx, last_mids[2] + 14, "+50% 年均（增量占 38%）", 11, ACC, "start"))
    g.append(T(rx, last_mids[1] + 4, "华南与华北（+11% 年均）", 12, "#555", "start"))
    g.append(T(rx, last_mids[0] + 4, "华东（+15% 年均）", 12, "#555", "start"))

    return page(
        "企业订阅年收入预计 4 年增长 95% 至 129 亿元，增量中海外贡献 38%",
        "年度经常性收入，亿元",
        svg_wrap(W, H, g),
        "注：2026E 为预计值（斜线）；总收入由 66 亿元增至 129 亿元（+63 亿元），其中海外增加 24 亿元（占 38.1%）。来源：示例数据（虚构）。",
    )


def gen_waterfall() -> str:
    W, H = 748, 355
    x0, x1 = 20, 728
    y0, y1 = 58, 290
    # Truncated axis floor = 180 so intermediate bridge drivers (+46, +18, -31, -18, +5) are tall and clear
    floor, top = 180.0, 318.0

    def Y(v: float) -> float:
        return y1 - (y1 - y0) * (v - floor) / (top - floor)

    # 240 + 46 + 18 - 31 - 18 + 5 = 260 (+20, +8.3%)
    steps = [
        ("2025 实际", floor, 240 - floor, 240, "total", DARK),
        ("销量增长", 240, 46, 46, "pos_focal", ACC),
        ("单价结构", 286, 18, 18, "pos_focal", ACC),
        ("原材料涨价", 273, 31, -31, "neg", MID),
        ("交付与履约", 255, 18, -18, "neg", MID),
        ("汇率变动", 255, 5, 5, "pos_other", LIGHT),
        ("2026E", floor, 260 - floor, 260, "total_est", DARK),
    ]
    n = len(steps)
    gap = (x1 - x0) / n
    bw = gap * 0.56

    g: list[str] = [
        '<defs><pattern id="h-dark" width="7" height="7" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">'
        f'<rect width="7" height="7" fill="{DARK}"/><line x1="0" y1="0" x2="0" y2="7" stroke="#FFF" stroke-width="1.5" stroke-opacity="0.48"/></pattern></defs>'
    ]

    centers: list[float] = []
    run_levels = [240, 286, 304, 273, 255, 260]
    for i, (name, base, span, signed, kind, col) in enumerate(steps):
        cx = x0 + gap * (i + 0.5)
        centers.append(cx)
        bx = cx - bw / 2
        yt = Y(base + span)
        yb = Y(base)
        bh = max(3.0, yb - yt)
        fill = "url(#h-dark)" if kind == "total_est" else col
        g.append(R(bx, yt, bw, bh, fill))

        # Axis break "//" on truncated start/end total bars
        if kind in ("total", "total_est"):
            by = y1 - 14
            g.append(f'<polygon points="{bx - 3:.1f},{by + 4:.1f} {bx + bw + 3:.1f},{by - 2:.1f} {bx + bw + 3:.1f},{by + 3:.1f} {bx - 3:.1f},{by + 9:.1f}" fill="{PANEL}"/>')
            g.append(L(bx - 3, by + 4, bx + bw + 3, by - 2, "#666", 1.1))
            g.append(L(bx - 3, by + 9, bx + bw + 3, by + 3, "#666", 1.1))

        if i < n - 1:
            nx_bx = (x0 + gap * (i + 1.5)) - bw / 2
            g.append(L(bx + bw, Y(run_levels[i]), nx_bx, Y(run_levels[i]), "#888", 1.0, "2,2"))

        if kind in ("total", "total_est"):
            g.append(T(cx, yt - 8, fmt_int(signed), 13, "#1A1A1A", "middle", True))
        else:
            lbl = f"+{signed}" if signed > 0 else f"−{abs(signed)}"
            if bh >= 24 and kind in ("pos_focal", "neg"):
                g.append(T(cx, (yt + yb) / 2 + 4, lbl, 12, "#FFF", "middle", True))
            else:
                g.append(T(cx, yt - 7, lbl, 12, ACC if kind == "pos_focal" else "#333", "middle", kind == "pos_focal"))

        g.append(T(cx, y1 + 19, name, 12, "#222", "middle", kind in ("total", "total_est")))

    g.append(L(x0, y1, x1, y1, "#555", 1.2))

    # Level-difference arrow 240 -> 260 (+8.3%, +20)
    x_a, x_b = centers[0], centers[-1]
    y_top = 18
    g.append(L(x_a, Y(240) - 24, x_a, y_top, "#444", 1.1))
    g.append(L(x_a, y_top, x_b, y_top, "#444", 1.1))
    g.append(L(x_b, y_top, x_b, Y(260) - 30, "#444", 1.1))
    ay = Y(260) - 25
    g.append(f'<polygon points="{x_b:.1f},{ay:.1f} {x_b - 4:.1f},{ay - 7:.1f} {x_b + 4:.1f},{ay - 7:.1f}" fill="#444"/>')
    mx = (x_a + x_b) / 2
    g.append(R(mx - 54, y_top - 12, 108, 23, PANEL, 11.5, 'stroke="#666" stroke-width="1.1"'))
    g.append(T(mx, y_top + 4, "+8.3% (+20)", 12, "#222", "middle", True))

    # Under-axis brackets so every aggregate in the title closes arithmetically
    for i_start, i_end, col, blbl in [
        (1, 2, ACC, "量价增长 +64"),
        (3, 4, "#555", "成本上升 −49"),
    ]:
        xa = centers[i_start] - bw * 0.45
        xb = centers[i_end] + bw * 0.45
        yg = y1 + 30
        g.append(L(xa, yg - 4, xa, yg, col, 1.2))
        g.append(L(xa, yg, xb, yg, col, 1.2))
        g.append(L(xb, yg - 4, xb, yg, col, 1.2))
        g.append(T((xa + xb) / 2, yg + 16, blbl, 11.5, col, "middle", True))

    return page(
        "预计营业利润增长 8.3% 至 260 亿元（量价 +64、汇率 +5，成本 −49）",
        "年度营业利润变动拆解，亿元",
        svg_wrap(W, H, g),
        "注：起止柱在 180 亿元处截断（//）；2026E 为预计值（斜线）。来源：示例数据（虚构）。",
    )


def gen_mekko() -> str:
    W, H = 748, 355
    x0, x1 = 22, 572
    y0, y1 = 36, 290

    # Total market = 200 (80 + 50 + 40 + 30); East + South = 130 (65% of national market)
    regions = [
        ("华东", 80, [("本方", 20, ACC, "#FFF"), ("竞品甲", 35, MID, "#FFF"), ("其他", 45, PALE, "#333")]),
        ("华南", 50, [("本方", 18, ACC, "#FFF"), ("竞品甲", 36, MID, "#FFF"), ("其他", 46, PALE, "#333")]),
        ("华北", 40, [("本方", 35, ACC, "#FFF"), ("竞品甲", 30, MID, "#FFF"), ("其他", 35, PALE, "#333")]),
        ("中西部", 30, [("本方", 40, ACC, "#FFF"), ("竞品甲", 20, MID, "#FFF"), ("其他", 40, PALE, "#333")]),
    ]
    tot_size = sum(r[1] for r in regions)
    avail_w = x1 - x0

    g: list[str] = []
    cur_x = float(x0)
    col_bounds: list[tuple[float, float]] = []
    last_mids: list[float] = []

    for r_idx, (rname, size, segs) in enumerate(regions):
        cw = avail_w * size / tot_size
        cx = cur_x + cw / 2
        col_bounds.append((cur_x, cur_x + cw))

        cur_pct = 0.0
        for s_idx, (sname, pct, col, tcol) in enumerate(segs):
            bh = (y1 - y0) * (pct / 100.0)
            yt = y1 - (y1 - y0) * ((cur_pct + pct) / 100.0)
            g.append(R(cur_x, yt, cw, bh, col, 0, 'stroke="#FAFAFA" stroke-width="1.5"'))
            ymid = yt + bh / 2
            if r_idx == len(regions) - 1:
                last_mids.append(ymid)
            if bh >= 20 and cw >= 52:
                g.append(T(cx, ymid + 4, f"{pct}%", 12, tcol, "middle", s_idx == 0))
            cur_pct += pct

        g.append(T(cx, y0 - 9, f"{size} 亿", 12.5, "#1A1A1A", "middle", True))
        g.append(T(cx, y1 + 19, rname, 12, "#222", "middle", r_idx < 2))
        cur_x += cw

    g.append(L(x0, y1, x1, y1, "#555", 1.2))

    # Under-axis bracket spanning East (80) + South (50) = 130 (65% of 200)
    xa, xb, yg = col_bounds[0][0] + 3, col_bounds[1][1] - 3, y1 + 30
    g.append(L(xa, yg - 4, xa, yg, ACC, 1.2))
    g.append(L(xa, yg, xb, yg, ACC, 1.2))
    g.append(L(xb, yg - 4, xb, yg, ACC, 1.2))
    g.append(T((xa + xb) / 2, yg + 16, "合计 130 亿（占全国 65%），本方合计 25 亿（19.2%）", 11.5, ACC, "middle", True))

    # Direct labels aligned to rightmost column segments
    rx = x1 + 12
    g.append(T(rx, last_mids[2] + 4, "其他（全国 42.5%）", 12, "#555", "start"))
    g.append(T(rx, last_mids[1] + 4, "竞品甲（全国 32.0%）", 12, "#555", "start"))
    g.append(T(rx, last_mids[0] - 2, "本方（全国 25.5% / 51 亿）", 12, ACC, "start", True))
    g.append(T(rx, last_mids[0] + 14, "华北 35%、中西部 40%", 11, "#666", "start"))

    return page(
        "华东与华南占全国 65% 市场规模，本方在这两区份额均不超 20%",
        "区域工业软件市场规模（柱宽，亿元，全国共 200 亿元）与竞争份额（柱高，%），2026 年",
        svg_wrap(W, H, g),
        "注：全国份额按各区规模加权计算（本方 51 亿元 / 25.5%，竞品甲 64 亿元 / 32.0%，其他 85 亿元 / 42.5%）。来源：示例数据（虚构）。",
    )


def gen_bar() -> str:
    W, H = 748, 320
    x0, x1 = 104, 596
    dx_col = 682
    y0, y1 = 36, 286
    vmax = 100.0

    def X(v: float) -> float:
        return x0 + (x1 - x0) * (v / vmax)

    rows = [
        ("苏州一线", 94, +3, MID, False),
        ("合肥一线", 91, +5, MID, False),
        ("苏州二线", 86, +1, LIGHT, False),
        ("武汉一线", 83, +2, LIGHT, False),
        ("华南一线", 79, 0, LIGHT, False),
        ("华南二线", 74, -6, ACC, True),
    ]
    n = len(rows)
    row_h = (y1 - y0) / n
    bar_h = row_h * 0.58

    g: list[str] = []
    # Column headers
    g.append(T(x0, y0 - 14, "2026Q3 直通率", 11.5, "#666", "start"))
    g.append(T(dx_col, y0 - 14, "较上年，百分点", 11.5, "#666", "middle"))

    # Target vertical dashed line drawn BEFORE label chips so labels never get cut
    xt = X(90)
    g.append(L(xt, y0 - 4, xt, y1 + 4, "#555", 1.2, "4,3"))
    g.append(T(xt, y1 + 20, "目标线 90%", 11.5, "#444", "middle", True))

    for i, (name, val, delta, col, is_focal) in enumerate(rows):
        yc = y0 + row_h * (i + 0.5)
        by = yc - bar_h / 2
        bw = X(val) - x0
        g.append(R(x0, by, bw, bar_h, col))
        g.append(T(x0 - 10, yc + 4, name, 12, ACC if is_focal else "#222", "end", is_focal))

        # White backing chip behind bar-end value so the 90% target line never slices text
        lx = X(val) + 6
        g.append(R(lx - 2, yc - 9, 36, 18, PANEL))
        g.append(T(lx, yc + 4, f"{val}%", 12, ACC if is_focal else "#1A1A1A", "start", is_focal or val >= 90))

        dlbl = f"+{delta}" if delta > 0 else (f"−{abs(delta)}" if delta < 0 else "0")
        g.append(T(dx_col, yc + 4, dlbl, 12, ACC if is_focal else "#444", "middle", is_focal))

    g.append(L(x0, y0 - 4, x0, y1 + 4, "#555", 1.2))

    return page(
        "6 条产线中有 2 条直通率达 90% 目标，华南二线较上年下降 6 个百分点",
        "一次装调直通率，%，2026Q3",
        svg_wrap(W, H, g),
        "注：赭橙色标识同比下降的产线（华南二线 −6 个百分点）；中灰为已达标产线，浅灰为未达标但同比持平或上升的产线。来源：示例数据（虚构）。",
    )


def gen_paired_bar() -> str:
    W, H = 748, 330
    x0, x1 = 118, 520
    dx_col = 686
    y0, y1 = 34, 322
    vmax = 80.0
    n_ref, n_ads = 400, 600

    # (stage, referral count, ads count); order follows the user journey, not bar length
    rows = [
        ("完善资料", 288, 366),
        ("首周下单", 164, 135),
        ("注册 30 天内复购", 72, 57),
        ("开通会员", 26, 24),
        ("提交投诉", 0, 3),
    ]
    row_h = (y1 - y0) / len(rows)
    bar_h = 18.0

    g: list[str] = [
        T(x0, y0 - 14, "达成率（括号内为人数）", 11.5, "#666"),
        T(dx_col, y0 - 14, "推荐较广告，百分点", 11.5, "#666", "middle"),
    ]
    for i, (name, ref, ads) in enumerate(rows):
        yc = y0 + row_h * (i + 0.5)
        focal = i == 1
        if i:
            g.append(L(0, y0 + row_h * i, W, y0 + row_h * i, "#EBEBEB"))
        g.append(T(x0 - 10, yc + 4, name, 12, "#222", "end", focal))
        for k, (cnt, total, col, tcol, series) in enumerate(
            [(ref, n_ref, ACC, ACC, "推荐注册"), (ads, n_ads, MID, "#555", "广告注册")]
        ):
            pct = cnt / total * 100
            by = yc - bar_h - 1 + k * (bar_h + 2)
            bw = (x1 - x0) * pct / vmax
            if cnt:  # a true zero gets a label only, never a visible bar
                g.append(R(x0, by, bw, bar_h, col))
            lbl = f"{pct:.1f}%（{cnt}/{total}）" + (f"{series}" if i == 0 else "")
            g.append(T(x0 + bw + 6, by + 13, lbl, 12, tcol, "start", k == 0))
        diff = ref / n_ref * 100 - ads / n_ads * 100
        g.append(T(dx_col, yc + 4, f"{'+' if diff > 0 else '−'}{abs(diff):.1f}", 13 if focal else 12, "#1A1A1A" if focal else "#444", "middle", focal))
    g.append(L(x0, y0, x0, y1, "#555", 1.2))

    return page(
        "推荐来的新用户首周下单率 41.0%，比广告来的高 18.5 个百分点",
        "两种来源的新用户在 5 个环节的达成率，%，2026 年 9 月注册",
        svg_wrap(W, H, g),
        "注：推荐注册 400 人，广告注册 600 人，每个环节都以注册人数为分母；0 人的环节不画柱。来源：示例数据（虚构）。",
    )


def gen_relation() -> str:
    """Mechanism chart: boxes on top, table columns aligned to the boxes below."""
    W, H = 748, 150
    label_w, col_w, box_w, box_h = 100, 216, 132, 74
    y = 34
    cols = [
        ("接入层", "确认是谁在申请", DARK),
        ("编排层", "决定下一步做什么", DARK),
        ("执行层", "唯一能动钱的一层", ACC),
    ]

    def arrow(xa: float, xb: float, yy: float, text: str, dash: str | None = None) -> None:
        d = 1 if xb > xa else -1
        g.append(L(xa, yy, xb - 6 * d, yy, "#666", 1.2, dash))
        g.append(f'<polygon points="{xb:.1f},{yy:.1f} {xb - 7 * d:.1f},{yy - 4:.1f} {xb - 7 * d:.1f},{yy + 4:.1f}" fill="#666"/>')
        g.append(T((xa + xb) / 2, yy - 7 if d > 0 else yy + 16, text, 11.5, "#444", "middle"))

    g: list[str] = [
        R(2, y, 54, box_h, PANEL, 0, 'stroke="#9A9A9A" stroke-width="1.2"'),
        T(29, y + box_h / 2 + 4, "用户", 13, "#333", "middle", True),
    ]
    flows = [("申请退款", "退款进度"), ("已验身份", "处理进度"), ("退款指令", "到账结果")]
    prev_right = 56.0
    for i, (name, duty, col) in enumerate(cols):
        cx = label_w + col_w * (i + 0.5)
        bx = cx - box_w / 2
        focal = col == ACC
        g.append(R(bx, y, box_w, box_h, ACC if focal else PANEL, 0, f'stroke="{col}" stroke-width="1.4"'))
        g.append(T(cx, y + 31, name, 14, "#FFF" if focal else "#1A1A1A", "middle", True))
        g.append(T(cx, y + 52, duty, 11.5, "#FFF" if focal else "#555", "middle"))
        arrow(prev_right + 4, bx - 4, y + 24, flows[i][0])
        arrow(bx - 4, prev_right + 4, y + 50, flows[i][1], "4,3")
        prev_right = bx + box_w

    body = [
        ("只负责", "登录与身份核对", "退款步骤与超时重试", "向支付渠道发起退款"),
        ("不能做", "不判断该不该退", "不保存银行卡信息", "不自行决定退款金额"),
        ("何时要再加一个", "新增登录方式时", "新增退款流程时", "新增支付渠道时"),
        ("出错时用户看到", "请重新登录", "退款处理中", "退款未成功，可重试"),
    ]
    trs = "".join(
        f'<tr><td class="row-hd">{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td><strong style="color:{ACC}">{r[3]}</strong></td></tr>'
        for r in body
    )
    # Centered cells keep each table column visually under its box
    table_html = f"""
    <table class="aligned" style="table-layout:fixed;text-align:center">
      <colgroup><col style="width:{label_w}px"><col span="3" style="width:{col_w}px"></colgroup>
      <thead><tr><th class="row-hd">三层分工</th><th>接入层</th><th>编排层</th><th style="color:{ACC}">执行层</th></tr></thead>
      <tbody>{trs}</tbody>
    </table>
    <style>table.aligned th:not(.row-hd), table.aligned td:not(.row-hd) {{ text-align: center; }}</style>
    """
    return page(
        "一笔退款经过 3 层：接入层认人，编排层定步骤，只有执行层能动钱",
        "退款请求的传递顺序与每层职责；实线为请求，虚线为返回结果",
        svg_wrap(W, H, g) + table_html,
        "注：下表 3 列与上图 3 个方框逐列对齐。来源：示例系统（虚构）。",
    )


def gen_cutaway() -> str:
    """Physical cutaway: text-free transparent RGBA cutout + SVG hairline leader callouts in open margins."""
    W, H = 748, 276
    iw, ih = 328, 232
    ix, iy = (W - iw) / 2 - 12, 18

    def leader(pts_str: str, stroke: str, width: float) -> None:
        g.append(
            f'<polyline fill="none" stroke="{PANEL}" stroke-width="{width + 1.6:.2f}" '
            f'stroke-opacity="0.78" points="{pts_str}"/>'
        )
        g.append(f'<polyline fill="none" stroke="{stroke}" stroke-width="{width:.2f}" points="{pts_str}"/>')

    def dot(px: float, py: float, col: str, r: float = 3.2) -> None:
        g.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r}" '
            f'fill="{col}" stroke="{PANEL}" stroke-width="1.3"/>'
        )

    def callout(
        u: float,
        v: float,
        elbow_x: float,
        ly: float,
        end_x: float,
        col: str,
        head: str,
        sub: str,
        focal: bool = False,
        extra_uv: tuple[float, float] | None = None,
    ) -> None:
        px, py = ix + u * iw, iy + v * ih
        side = 1 if end_x > px else -1
        anchor = "start" if side > 0 else "end"
        tx = end_x + 6 * side
        lc = ACC if focal else "#666"
        lw = 1.35 if focal else 1.1
        leader(f"{px:.1f},{py:.1f} {elbow_x:.1f},{ly:.1f} {end_x:.1f},{ly:.1f}", lc, lw)
        if extra_uv is not None:
            ex, ey = ix + extra_uv[0] * iw, iy + extra_uv[1] * ih
            leader(f"{ex:.1f},{ey:.1f} {elbow_x:.1f},{ly:.1f}", lc, lw)
            dot(ex, ey, col)
        dot(px, py, col, 3.6 if focal else 3.2)
        g.append(T(tx, ly - 2, head, 12.2 if focal else 11.8, col, anchor, True))
        g.append(T(tx, ly + 14, sub, 11, "#666", anchor))

    g: list[str] = [
        f'<image href="assets/cutaway-cutout.png" x="{ix:.1f}" y="{iy:.1f}" width="{iw}" height="{ih}"/>'
    ]
    callout(0.405, 0.22, 266, 44, 192, BLUE, "冷却液进口：32°C 去离子水流入", "流量 1.12 升/分，向下冲刷铜片水道")
    callout(0.475, 0.61, 262, 220, 192, "#1A1A1A", "中央计算芯片：产热 504 瓦", "满载温度为 68°C（纯风冷为 89°C）")
    callout(0.598, 0.19, 456, 40, 528, BLUE, "冷却液出口：38°C 流出（升温 6°C）", "水流吸热汇出，共带走 468 瓦热量")
    callout(0.535, 0.46, 474, 125, 528, ACC, "微通道铜冷板：带走 468 瓦（78%）", "间距 0.2 毫米铜片贴合芯片顶盖导热", True)
    callout(
        0.675,
        0.74,
        482,
        222,
        528,
        DARK,
        "供电散热片 96 瓦 + 主板 36 瓦",
        "其余 132 瓦（22%）由机箱风道带走",
        False,
        (0.48, 0.84),
    )

    return page(
        "微通道铜冷板带走整板 78% 热量（468 瓦），满载芯片温度为 68°C",
        "单块 600 瓦计算板卡剖面结构与散热去向，瓦（占整板总产热 %）",
        svg_wrap(W, H, g),
        "注：整板总产热 600 瓦（芯片 504 瓦 + 供电器件 96 瓦）= 铜冷板液冷 468 瓦（78%）+ 供电散热片 96 瓦（16%）+ 芯片传至主板 36 瓦（6%）。来源：示例数据（虚构）。",
    )


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 scripts/gen_examples.py <output_dir>")
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    bundled_cutout = Path(__file__).resolve().parent.parent / "references" / "assets" / "cutaway-cutout.png"
    target_cutout = out_dir / "assets" / "cutaway-cutout.png"
    if bundled_cutout.is_file() and bundled_cutout.resolve() != target_cutout.resolve():
        target_cutout.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(bundled_cutout, target_cutout)
    outputs = {
        "trend-log.html": gen_trend_log(),
        "scatter-fit.html": gen_scatter_fit(),
        "chart-table.html": gen_chart_table(),
        "stacked-column.html": gen_stacked_column(),
        "waterfall.html": gen_waterfall(),
        "mekko.html": gen_mekko(),
        "bar.html": gen_bar(),
        "paired-bar.html": gen_paired_bar(),
        "relation.html": gen_relation(),
        "cutaway.html": gen_cutaway(),
    }
    for filename, html_text in outputs.items():
        (out_dir / filename).write_text(html_text, encoding="utf-8")
    print(f"Wrote {len(outputs)} reference HTML files to {out_dir}")


if __name__ == "__main__":
    main()
