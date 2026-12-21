"""Regenerate the reference charts from the fictional example data below.

Usage: python3 gen_examples.py <out_dir>
All data in this file is invented for illustration.
"""
import sys
from pathlib import Path

ACC, DARK, MID, LIGHT, PALE = "#C37648", "#4A4A4A", "#9A9A9A", "#BDBDBD", "#D2D2D2"
FONT = '"Helvetica Neue", Arial, "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif'
SOURCE = "示例数据（虚构）"
CSS = f"""body{{margin:32px;background:#fff;font-family:{FONT};color:#222}}
.chart{{width:760px}}
.title{{font-size:19px;font-weight:600;margin:0;line-height:1.35}}
.unit{{font-size:12px;color:#555;margin:14px 0 4px}}
.note{{font-size:10.5px;color:#777;margin:10px 0 0;line-height:1.5}}
svg{{display:block;font-family:{FONT};overflow:visible}}"""


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;")


def T(x, y, s, size=12, fill="#222", anchor="middle", bold=False):
    w = ' font-weight="600"' if bold else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{w}>{esc(s)}</text>'


def L(x1, y1, x2, y2, c="#222", w=0.8, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{d}/>'


def R(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{extra}/>'


def arrow(xa, ya_from, xb, yb_to, y_bar, label, shape="rect"):
    """think-cell style bracket arrow: up from A, across at y_bar, down to B, label box in the middle."""
    g = [L(xa, ya_from, xa, y_bar), L(xa, y_bar, xb, y_bar), L(xb, y_bar, xb, yb_to - 6)]
    g.append(f'<polygon points="{xb - 4:.1f},{yb_to - 7:.1f} {xb + 4:.1f},{yb_to - 7:.1f} {xb:.1f},{yb_to:.1f}" fill="#222"/>')
    xm, w = (xa + xb) / 2, 14 + 7.2 * len(label)
    if shape == "ellipse":
        g.append(f'<ellipse cx="{xm:.1f}" cy="{y_bar:.1f}" rx="{w / 2 + 4:.1f}" ry="12" fill="#fff" stroke="#222" stroke-width="0.8"/>')
    else:
        g.append(f'<rect x="{xm - w / 2:.1f}" y="{y_bar - 10:.1f}" width="{w:.1f}" height="20" rx="3" fill="#fff" stroke="#222" stroke-width="0.8"/>')
    g.append(T(xm, y_bar + 4, label, 12, bold=True))
    return g


def page(title, unit, svg, note):
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>{esc(title)}</title><style>{CSS}</style></head>
<body><div class="chart">
  <p class="title">{esc(title)}</p>
  <p class="unit">{esc(unit)}</p>
  {svg}
  <p class="note">{esc(note)}</p>
</div></body></html>
"""


def svg(w, h, g):
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">' + "".join(g) + "</svg>"


HATCH = ('<defs><pattern id="e" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
         '<line x1="0" y1="0" x2="0" y2="6" stroke="#fff" stroke-width="1.2" stroke-opacity="0.45"/></pattern></defs>')


# ---------- 1. stacked column: totals on top, CAGR arrow, series labels at the right, hatched estimate ----------
YEARS = ["2021", "2022", "2023", "2024", "2025E"]
REGIONS = [("华东", [38, 44, 51, 58, 66], MID), ("华南", [22, 25, 27, 30, 33], LIGHT), ("海外", [6, 9, 14, 21, 30], ACC)]


def stacked_column():
    n = len(YEARS)
    tot = [sum(r[1][i] for r in REGIONS) for i in range(n)]
    W, y0, y1, x0, x1 = 760, 46, 262, 10, 620
    Y = lambda v: y1 - (y1 - y0) * v / (max(tot) * 1.08)
    gap = (x1 - x0) / n
    bw = gap * 0.6
    g = [HATCH, L(x0, y1, x1, y1, "#222", 1)]
    for i, yr in enumerate(YEARS):
        cx, b = x0 + gap * (i + 0.5), 0
        for _, vals, col in REGIONS:
            v = vals[i]
            g.append(R(cx - bw / 2, Y(b + v), bw, Y(b) - Y(b + v), col, ' stroke="#fff" stroke-width="1"'))
            if yr.endswith("E"):
                g.append(R(cx - bw / 2, Y(b + v), bw, Y(b) - Y(b + v), "url(#e)"))
            if Y(b) - Y(b + v) >= 15:
                g.append(T(cx, (Y(b) + Y(b + v)) / 2 + 4, v, 11.5, "#222" if col == LIGHT else "#fff"))
            else:  # too thin to hold a label: put it just outside, same colour as the segment
                g.append(T(cx + bw / 2 + 4, (Y(b) + Y(b + v)) / 2 + 4, v, 11.5, ACC if col == ACC else "#222", "start"))
            b += v
        g.append(T(cx, Y(tot[i]) - 6, tot[i], 12.5, bold=True))
        g.append(T(cx, y1 + 17, yr, 12))
    lx, b = x0 + gap * (n - 0.5) + bw / 2 + 10, 0
    for name, vals, col in REGIONS:
        g.append(T(lx, (Y(b) + Y(b + vals[-1])) / 2 + 4, name, 12, ACC if col == ACC else "#222", "start"))
        b += vals[-1]
    cagr = (tot[-1] / tot[0]) ** (1 / (n - 1)) - 1
    g += arrow(x0 + gap * 0.5, Y(tot[0]) - 22, x0 + gap * (n - 0.5), Y(tot[-1]) - 20, Y(max(tot)) - 32, f"+{cagr * 100:.0f}% 年均", "ellipse")
    sea = REGIONS[2][1]
    g.append(T(lx + 36, Y(tot[-1] - sea[-1] / 2) + 4, f"+{((sea[-1] / sea[0]) ** (1 / (n - 1)) - 1) * 100:.0f}% 年均", 11.5, ACC, "start", True))
    growth = tot[-1] / tot[0] - 1
    share = (sea[-1] - sea[0]) / (tot[-1] - tot[0])
    return page(
        f"收入 2021 至 2025E 预计增长 {growth * 100:.0f}%，增量中海外占 {share * 100:.0f}%",
        "收入，亿元",
        svg(W, y1 + 28, g),
        f"注：2025E 为预测（斜线）；年均增长按 2021 至 2025E 复合计算。来源：{SOURCE}。",
    )


# ---------- 2. waterfall bridge: signed deltas, connectors, total difference arrow ----------
BRIDGE = [("2024 净利润", 120, "total"), ("销量", 46, "up"), ("价格", -18, "down"), ("原材料", -22, "down"),
          ("人工", -9, "down"), ("汇率", 5, "up"), ("2025 净利润", None, "total")]


def waterfall():
    steps, run = [], 0
    for name, v, kind in BRIDGE:
        if kind == "total":
            v = run if v is None else v
            steps.append((name, 0, v, kind)); run = v
        else:
            base = run if v > 0 else run + v
            steps.append((name, base, abs(v), kind)); run += v
    start, end = steps[0][2], steps[-1][2]
    assert end == start + sum(v for _, v, k in BRIDGE if k != "total")
    focus = max((s for s in steps if s[3] != "total"), key=lambda s: s[2])[0]
    W, y0, y1, x0, x1 = 760, 60, 262, 10, 750
    top = max(s[1] + s[2] for s in steps) * 1.03
    floor = min(s[1] for s in steps if s[3] != "total") * 0.8  # value-axis break: totals start below the cut
    Y = lambda v: y1 - (y1 - y0) * max(v - floor, 0) / (top - floor) if v else y1
    gap = (x1 - x0) / len(steps)
    bw = gap * 0.6
    g = [L(x0, y1, x1, y1, "#222", 1)]
    prev = None
    for k, (name, base, v, kind) in enumerate(steps):
        cx = x0 + gap * (k + 0.5)
        col = DARK if kind == "total" else (ACC if name == focus else PALE)
        g.append(R(cx - bw / 2, Y(base + v), bw, Y(base) - Y(base + v), col))
        if kind == "total":  # axis-break mark across the shortened bar
            yb = y1 - 22
            g.append(f'<polygon points="{cx - bw / 2 - 3:.1f},{yb + 3:.1f} {cx + bw / 2 + 3:.1f},{yb - 3:.1f} {cx + bw / 2 + 3:.1f},{yb + 1:.1f} {cx - bw / 2 - 3:.1f},{yb + 7:.1f}" fill="#fff"/>')
        lab = v if kind == "total" else (f"+{v}" if kind == "up" else f"−{v}")
        g.append(T(cx, Y(base + v) - 6, lab, 12.5, ACC if name == focus else "#222", bold=kind == "total"))
        if prev is not None:
            g.append(L(cx - gap + bw / 2, Y(prev), cx - bw / 2, Y(prev), "#666", 0.6))
        prev = base + v if kind in ("total", "up") else base
        g.append(T(cx, y1 + 17, name, 12))
    # group bracket under the axis labels for items the title sums up
    names = [st[0] for st in steps]
    ia, ib = names.index("原材料"), names.index("人工")
    xa, xb, yg = x0 + gap * ia + gap * 0.2, x0 + gap * (ib + 1) - gap * 0.2, y1 + 26
    g += [L(xa, yg, xb, yg, "#555"), L(xa, yg - 4, xa, yg, "#555"), L(xb, yg - 4, xb, yg, "#555")]
    g.append(T((xa + xb) / 2, yg + 15, f"成本 {sum(v for n, v, k in BRIDGE if n in ('原材料', '人工')):+d}".replace("-", "−"), 12, "#222", "middle", True))
    diff = (end - start) / start
    g += arrow(x0 + gap * 0.5, Y(start) - 22, x0 + gap * (len(steps) - 0.5), Y(end) - 22, y0 - 22, f"{diff * 100:+.1f}%")
    d = {n: v for n, v, k in BRIDGE if k != "total"}
    cost = d["原材料"] + d["人工"]
    return page(
        f"净利润 {diff * 100:+.1f}%：销量 {d['销量']:+d}，价格 {d['价格']:+d}，成本 {cost:+d}，汇率 {d['汇率']:+d}".replace("-", "−"),
        "净利润变动，亿元",
        svg(W, y1 + 48, g),
        f"注：起止柱做了截断（白色斜口）。价格为同口径产品的平均售价变化；原材料与人工按 2024 年销量折算。来源：{SOURCE}。",
    )


# ---------- 3. Mekko: column width = market size, height = share; series labels at the right ----------
MARKET = [("华东", 400, [26, 30, 18, 26]), ("华南", 250, [15, 22, 28, 35]), ("华北", 200, [12, 35, 20, 33]), ("西部", 150, [9, 18, 25, 48])]
PLAYERS = [("本公司", ACC), ("对手 A", MID), ("对手 B", LIGHT), ("其他", PALE)]


def mekko():
    total = sum(m[1] for m in MARKET)
    W, y0, y1, x0, x1 = 760, 30, 262, 10, 640
    Y = lambda p: y1 - (y1 - y0) * p / 100
    g = [L(x0, y1, x1, y1, "#222", 1)]
    x = x0
    for name, size, shares in MARKET:
        assert sum(shares) == 100
        w = (x1 - x0) * size / total
        b = 0
        for (pl, col), s in zip(PLAYERS, shares):
            g.append(R(x, Y(b + s), w, Y(b) - Y(b + s), col, ' stroke="#fff" stroke-width="1.5"'))
            lab = f"{pl} {s}%" if name == MARKET[0][0] else f"{s}%"
            g.append(T(x + w / 2, (Y(b) + Y(b + s)) / 2 + 4, lab, 11.5, "#fff" if col in (ACC, MID) else "#222"))
            b += s
        g.append(T(x + w / 2, y0 - 8, size, 12.5, bold=True))
        g.append(T(x + w / 2, y1 + 17, name, 12))
        last = (x, w, shares)
        x += w
    lx, b = x1 + 10, 0
    overall = []
    for k, (pl, col) in enumerate(PLAYERS):
        s = last[2][k]
        share = sum(m[1] * m[2][k] for m in MARKET) / total
        overall.append(share)
        g.append(T(lx, (Y(b) + Y(b + s)) / 2 + 4, f"{pl}  整体 {share:.0f}%", 12, ACC if col == ACC else "#222", "start", col == ACC))
        b += s
    own = [m[2][0] for m in MARKET]
    hi, lo = MARKET[own.index(max(own))][0], MARKET[own.index(min(own))][0]
    return page(
        f"本公司整体份额 {overall[0]:.0f}%：在{hi}占 {max(own)}%，在{lo}占 {min(own)}%",
        f"市场规模（柱宽与柱顶，亿元，合计 {total:,}）与各家份额（%）",
        svg(W, y1 + 28, g),
        f"注：整体份额按各地区市场规模加权。来源：{SOURCE}。",
    )


# ---------- 4. ranked horizontal bars: reference line + delta column; focus = the rows the title names ----------
CITIES = [("上海", 38, 2), ("杭州", 35, 1), ("深圳", 34, -1), ("北京", 33, 3), ("成都", 30, -2), ("武汉", 29, -4), ("西安", 27, 1), ("重庆", 25, -3)]


def bar():
    rows = sorted(CITIES, key=lambda c: -c[1])
    avg = sum(c[1] for c in rows) / len(rows)
    down = [c for c in rows if c[2] < 0]
    worst = min(rows, key=lambda c: c[2])
    W, xl, xr, y0, rh = 760, 70, 470, 24, 28
    X = lambda v: xl + (xr - xl) * v / 42
    xd = xr + 90
    g = [L(X(avg), y0 - 10, X(avg), y0 + rh * len(rows) + 4, "#222", 1, "4 3")]
    g.append(L(xl, y0 - 6, xl, y0 + rh * len(rows), "#222", 1))
    g.append(T(xd, y0 - 10, "较 2024，百分点", 11.5, "#555", "end"))
    for i, (city, v, d) in enumerate(rows):
        y = y0 + rh * i
        col = ACC if d < 0 else MID
        g.append(R(xl, y + 4, X(v) - xl, rh - 8, col))
        g.append(T(xl - 8, y + rh / 2 + 4, city, 12, "#222", "end"))
        g.append(R(X(v) + 3, y + 6, 34, rh - 12, "#fff"))  # label sits on a white chip so the reference line never cuts it
        g.append(T(X(v) + 6, y + rh / 2 + 4, f"{v}%", 12, "#222", "start", True))
        g.append(T(xd, y + rh / 2 + 4, f"{d:+d}".replace("-", "−"), 12, ACC if d < 0 else "#222", "end", d < 0))
    yb = y0 + rh * len(rows)
    g.append(T(X(avg), yb + 18, f"8 城平均 {avg:.1f}%", 11.5, "#222", "middle", True))
    return page(
        f"{len(down)} 个城市毛利率较 2024 下降，{worst[0]}降幅最大（{worst[2]} 个百分点）".replace("-", "−"),
        "2025 年毛利率，%",
        svg(W, yb + 26, g),
        f"注：平均为 8 城简单平均。来源：{SOURCE}。",
    )


OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
for name, fn in (("stacked-column", stacked_column), ("waterfall", waterfall), ("mekko", mekko), ("bar", bar)):
    (OUT / f"{name}.html").write_text(fn())
    print("wrote", OUT / f"{name}.html")
