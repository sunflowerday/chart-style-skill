"""Regenerate references/*.html from the fictional example data below.

Usage: python3 tools/gen_examples.py references
All data in this file is invented for illustration.
"""
import math
import statistics
import sys
from pathlib import Path

ACC, DARK, CTX_LINE, CTX_FILL = "#C37648", "#4A4A4A", "#A6A6A6", "#B3B3B3"
SOURCE = "示例数据（虚构）"

CSS = """
  :root { --font: "Palatino", "Palatino Linotype", "TeX Gyre Pagella", "Songti SC", "Source Han Serif SC", "Noto Serif CJK SC", serif; }
  body { margin: 32px; background: #fff; font-family: var(--font); color: #222; }
  figure { margin: 0; padding: 26px 30px 20px; background: #FAFAFA; width: 720px; }
  figure h2 { margin: 0; font-size: 20px; font-weight: 400; }
  figure .scope { margin: 4px 0 10px; font-size: 13px; color: #777; }
  figure .source { margin: 10px 0 0; font-size: 10.5px; color: #888; line-height: 1.5; }
  svg { display: block; font-family: var(--font); overflow: visible; }
  table { width: 100%; border-collapse: collapse; font-size: 12.5px; margin-top: 6px; }
  th, td { padding: 7px 6px; text-align: left; vertical-align: top; border-top: 1px solid #DDD; font-weight: 400; }
  thead th { border-top: 1px solid #999; font-size: 13.5px; }
  tbody tr:last-child td { border-bottom: 1px solid #999; }
  th:first-child, td:first-child { padding-left: 46px; }
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def T(x, y, s, size=12, fill="#555", anchor="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}">{esc(s)}</text>'


def L(x1, y1, x2, y2, stroke="#999", w=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{w}"{d}/>'


def page(title, scope, svg, source, after=""):
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>{esc(title)}</title><style>{CSS}</style></head>
<body><figure>
  <h2>{esc(title)}</h2>
  <p class="scope">{esc(scope)}</p>
  {svg}
  {after}
  <p class="source">{esc(source)}</p>
</figure></body></html>
"""


# ---------- 1. trend: one subject breaks out; mark the flat past, the cause, the peak, and the retreat ----------
CAMP = [1.0, 1.06, 1.08, 1.07, 1.05, 1.04, 1.02, 0.98, 0.95, 0.90, 0.88, 0.89, 0.92, 1.15, 1.6, 3.1, 3.1, 2.7, 2.7, 2.3, 1.9]
KITCHEN = [1.0, 0.98, 0.95, 0.93, 0.92, 0.92, 0.9, 0.88, 0.82, 0.74, 0.72, 0.78, 0.8, 0.82, 0.86, 0.95, 0.97, 0.9, 0.88, 0.97, 1.02]
OTHERS = [1.0, 1.03, 1.12, 1.24, 1.24, 1.2, 1.12, 1.06, 0.96, 0.8, 0.78, 0.74, 0.82, 0.86, 0.9, 0.92, 0.92, 0.82, 0.74, 0.65, 0.6]
KW = {"name": "便携电源", "may_2025": 48000, "may_2026": 520000, "share": 0.88}


def trend():
    n = len(CAMP)
    W, H, x0, x1, y0, y1 = 720, 300, 40, 560, 16, 262
    lo, hi = math.log(0.5), math.log(4)
    X = lambda i: x0 + (x1 - x0) * i / (n - 1)
    Y = lambda v: y1 - (y1 - y0) * (math.log(v) - lo) / (hi - lo)
    g = []
    for v in (0.5, 1, 2, 4):
        g.append(L(x0, Y(v), x1, Y(v), "#E3E3E3"))
        g.append(T(x0 - 8, Y(v) + 4, f"{v:g} 倍" if v != 0.5 else "0.5", anchor="end"))
    g.append(L(x0, y0 - 6, x0, y1, "#999"))
    g.append(L(x0, y1, x1, y1, "#999"))
    for i, lab in [(0, "2025 年 3 月"), (4, "7 月"), (8, "11 月"), (12, "2026 年 3 月"), (16, "7 月"), (20, "11 月")]:
        g.append(L(X(i), y1, X(i), y1 + 4, "#999"))
        g.append(T(X(i), y1 + 18, lab, anchor="middle"))
    g.append(L(x0, Y(1), x1, Y(1), "#555", 1, "4 4"))
    g.append(T(X(17.5), Y(1) - 6, "持平：2025 年 3 月水平", 11.5, "#555", "middle"))
    for vals, col, w in ((OTHERS, CTX_LINE, 1.5), (KITCHEN, "#777", 1.5), (CAMP, ACC, 2.2)):
        pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))
        g.append(f'<polyline fill="none" stroke="{col}" stroke-width="{w}" points="{pts}"/>')
        g.append(f'<circle cx="{X(n-1):.1f}" cy="{Y(vals[-1]):.1f}" r="3.2" fill="{col}"/>')
    g.append(T(x1 + 10, Y(CAMP[-1]) + 4, f"露营装备 {CAMP[-1]:.1f} 倍", 12.5, ACC))
    g.append(T(x1 + 10, Y(KITCHEN[-1]) + 4, f"厨房小家电 {KITCHEN[-1]:.1f} 倍", 12.5, "#777"))
    g.append(T(x1 + 10, Y(OTHERS[-1]) + 4, f"其余 13 个品类 {OTHERS[-1]:.2f} 倍", 12.5, "#888"))
    # reading order: flat for a year -> one keyword bursts in May -> peak -> retreat
    g.append(T(X(5), Y(1.24) - 26, f"此前 13 个月在 {min(CAMP[:13]):.2f}–{max(CAMP[:13]):.2f} 倍之间", 12, ACC, "middle"))
    i_may = 14
    g.append(L(X(i_may) - 4, Y(CAMP[i_may]), X(i_may) - 26, Y(2.15), ACC, 0.8))
    for j, line in enumerate((
        f"起因：5 月站内搜「{KW['name']}」{KW['may_2026'] / 1e4:.0f} 万次，",
        f"是上年同月的 {KW['may_2026'] / KW['may_2025']:.0f} 倍；本品类 8–11 月",
        f"搜索量 {KW['share'] * 100:.0f}% 来自这 1 个词",
    )):
        g.append(T(X(i_may) - 30, Y(2.15) - 28 + 15 * j, line, 12, ACC, "end"))
    pk = max(range(n), key=lambda i: CAMP[i])
    g.append(f'<circle cx="{X(pk):.1f}" cy="{Y(CAMP[pk]):.1f}" r="3.2" fill="{ACC}"/>')
    g.append(T(X(pk) - 8, Y(CAMP[pk]) - 8, f"6–7 月峰值 {CAMP[pk]:.1f} 倍", 12, ACC, "end"))
    drop = round((1 - CAMP[-1] / CAMP[pk]) * 100)
    xb = X(n - 1) + 4
    g.append(L(xb, Y(CAMP[pk]), xb + 6, Y(CAMP[pk]), ACC))
    g.append(L(xb + 6, Y(CAMP[pk]), xb + 6, Y(CAMP[-1]) - 6, ACC))
    g.append(T(xb + 10, (Y(CAMP[pk]) + Y(CAMP[-1])) / 2, f"5 个月回落 {drop}%，仍在下行", 12, ACC))
    g.append(T(X(4) + 4, Y(OTHERS[3]) - 8, f"其余品类 {OTHERS[3]:.2f} 倍见顶后一路下行", 12, "#888"))
    svg = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(g) + "</svg>"
    return page(
        "露营装备的暴涨来自 1 个词",
        "站内搜索量，相对 2025 年 3 月的倍数，3 个月滚动中位数，对数刻度",
        svg,
        f"来源：{SOURCE}，某电商站内搜索日志，15 个品类，2025 年 3 月至 2026 年 11 月。",
    )


# ---------- 2. relation: scatter; one exception in accent, everything else hollow gray ----------
CATS = [  # (name, yoy %, avg ad bid $)
    ("露营装备", 104, 22.0), ("厨房小家电", 11, 8.5), ("宠物用品", -14, 11.0), ("婴童用品", -60, 25.0),
    ("二手数码", -6, 1.1), ("家居收纳", -2, 2.4), ("运动鞋服", -18, 4.6), ("美妆个护", -24, 5.1),
    ("办公文具", -31, 3.1), ("园艺工具", -45, 2.0), ("汽车用品", -27, 4.0), ("母婴洗护", -52, 3.6),
    ("户外鞋靴", -29, 5.2), ("床品布艺", -38, 5.0), ("灯具照明", -53, 2.7), ("乐器配件", -25, 3.7),
    ("书籍文创", -55, 4.7), ("手机配件", -26, 2.7), ("茶饮冲调", -27, 7.8), ("节日礼品", -19, 3.8),
]


def relation():
    W, H, x0, x1, y0, y1 = 720, 330, 52, 690, 26, 290
    xa, xb = -80, 120
    ya, yb = math.log(1), math.log(32)
    X = lambda v: x0 + (x1 - x0) * (v - xa) / (xb - xa)
    Y = lambda v: y1 - (y1 - y0) * (math.log(v) - ya) / (yb - ya)
    g = []
    for v in (1, 2, 4, 8, 16, 32):
        g.append(L(x0, Y(v), x1, Y(v), "#E3E3E3"))
        g.append(T(x0 - 8, Y(v) + 4, f"${v}", anchor="end"))
    for v in (-80, -40, 0, 40, 80, 120):
        g.append(T(X(v), y1 + 18, f"{v:+d}%" if v else "0", anchor="middle"))
    g.append(L(x0, y0, x0, y1, "#999"))
    g.append(L(x0, y1, x1, y1, "#999"))
    g.append(T(x1, y1 + 36, "搜索量同比（2026 年 8–11 月对比 2025 年同期）", 12, "#555", "end"))
    g.append(T(x0 - 44, y0 - 14, "平均广告出价（美元，对数刻度）", 12, "#555"))
    g.append(L(X(0), y0, X(0), y1, "#555", 1, "4 4"))
    med = statistics.median(c[2] for c in CATS)
    g.append(L(x0, Y(med), x1, Y(med), "#555", 1, "4 4"))
    g.append(T(x1, Y(med) - 6, f"{len(CATS)} 个品类出价中位数 ${med:.1f}", 11.5, "#555", "end"))
    names = {
        "露营装备": ("露营装备：需求翻倍、出价最高", ACC, "end", -10, 4),
        "婴童用品": ("婴童用品：出价高，需求降 60%", "#555", "start", 10, 4),
        "厨房小家电": ("厨房小家电", "#555", "start", 9, 4),
        "宠物用品": ("宠物用品", "#555", "end", -9, 4),
        "二手数码": ("二手数码", "#555", "end", -9, 4),
    }
    for name, x, y in CATS:
        if name == "露营装备":
            g.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="5" fill="{ACC}"/>')
            g.append(T(X(x) - 10, Y(y) + 20, f"但其中 {KW['share'] * 100:.0f}% 搜索量来自「{KW['name']}」1 个词", 12, ACC, "end"))
        else:
            g.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4" fill="none" stroke="{CTX_LINE}" stroke-width="1.3"/>')
        if name in names:
            s, col, anc, dx, dy = names[name]
            g.append(T(X(x) + dx, Y(y) + dy, s, 12, col, anc))
    down = sum(1 for c in CATS if c[1] < 0)
    up = sorted((c for c in CATS if c[1] > 0), key=lambda c: -c[1])
    g.append(T(X(0) - 8, y0 + 4, f"← 同比下滑 {down} 个", 12, "#555", "end"))
    g.append(T(X(0) + 8, y0 + 4, f"同比增长 {len(up)} 个：" + "、".join(f"{c[0][:2]} {c[1]:+d}%" for c in up) + " →", 12, "#555"))
    svg = f'<svg width="{W}" height="{H + 30}" viewBox="0 0 {W} {H + 30}">' + "".join(g) + "</svg>"
    return page(
        f"{down} 个品类需求下滑，只有 1 个翻倍",
        f"每个点是一个品类，共 {len(CATS)} 个",
        svg,
        f"来源：{SOURCE}，站内搜索日志与广告后台出价，出价按搜索量加权。",
    )


# ---------- 3. waterfall: every item accounted for; the story block is the biggest unjudged drop ----------
FUNNEL = {"total": 12000, "gate1": 7200, "gate2": 1500, "gate3": 380, "thin": 2560, "price": 15,
          "head": 52, "over": 41, "cap": 3, "short": 50}


def waterfall():
    f = FUNNEL
    total, short = f["total"], f["short"]
    surv = total - f["gate1"] - f["gate2"] - f["gate3"]
    thin, price = f["thin"], f["price"]
    passed = surv - thin - price
    quota = passed - short - f["head"] - f["over"]
    assert passed > 0 and quota >= 0
    steps = [  # (column label, base, value, kind, sublabel)
        ("全部候选", 0, total, "total", ""),
        ("第一关", total - f["gate1"], f["gate1"], "drop", "毛利不够"),
        ("第二关", surv + f["gate3"], f["gate2"], "drop", "超大件难配送"),
        ("第三关", surv, f["gate3"], "drop", "同质化"),
        ("过前三关", 0, surv, "total", ""),
        ("第四关", surv - thin, thin, "story", "评价太少"),
        ("第四关", passed, price, "drop", "差评只骂价"),
        ("验证通过", 0, passed, "total", ""),
        ("配额外", short, passed - short, "drop", "见右注"),
        ("入选", 0, short, "final", ""),
    ]
    W, H, x0, x1, y0, y1 = 720, 300, 46, 712, 30, 240
    top = 15000
    Y = lambda v: y1 - (y1 - y0) * v / top
    bw, gap = 44, (x1 - x0) / len(steps)
    fills = {"total": CTX_FILL, "drop": "#D6D6D6", "story": ACC, "final": DARK}
    g = []
    for v in (0, 5000, 10000, 15000):
        g.append(L(x0, Y(v), x1, Y(v), "#E3E3E3"))
        g.append(T(x0 - 8, Y(v) + 4, f"{v}", anchor="end"))
    g.append(L(x0, y1, x1, y1, "#999"))
    prev_top = None
    for k, (label, base, val, kind, sub) in enumerate(steps):
        cx = x0 + gap * (k + 0.5)
        xl = cx - bw / 2
        h = max(Y(base) - Y(base + val), 1.5)
        g.append(f'<rect x="{xl:.1f}" y="{Y(base) - h:.1f}" width="{bw}" height="{h:.1f}" fill="{fills[kind]}"/>')
        inside = h > 22 and kind != "drop"
        col = "#fff" if inside else {"story": ACC, "final": DARK}.get(kind, "#444")
        g.append(T(cx, Y(base + val) + 16 if inside else Y(base + val) - 6, f"{val}", 12.5, col, "middle"))
        if prev_top is not None:
            g.append(L(cx - gap + bw / 2, Y(prev_top), xl, Y(prev_top), "#999", 0.8, "2 2"))
        prev_top = base if kind in ("drop", "story") else val
        g.append(T(cx, y1 + 17, label, 12.5, "#333", "middle"))
        if sub:
            g.append(T(cx, y1 + 32, sub, 11, ACC if kind == "story" else "#888", "middle"))
    cx5 = x0 + gap * 5.5
    for j, line in enumerate((f"{thin} 款评价太少，没判好坏就出局，", f"占过前三关的 {thin / surv * 100:.0f}%")):
        g.append(T(cx5 - bw / 2, Y(8600) + 15 * j, line, 12, ACC))
    g.append(L(cx5, Y(8600) + 22, cx5, Y(surv) - 4, ACC, 0.8))
    xq = x0 + gap * 8.5
    for j, line in enumerate((f"头部太稳 {f['head']}", f"单品类超 {f['cap']} 款 {f['over']}", f"分组配额外 {quota}")):
        g.append(T(xq, Y(passed) - 74 + 14 * j, line, 11.5, "#555", "middle"))
    g.append(T(x0 + gap * 9.5, Y(short) - 22, f"入选率 {short / total * 100:.1f}%", 12, DARK, "middle"))
    svg = f'<svg width="{W}" height="{H + 20}" viewBox="0 0 {W} {H + 20}">' + "".join(g) + "</svg>"
    return page(
        f"选出 {short} 款，但 {thin} 款没验证",
        "候选商品，按筛选步骤，款",
        svg,
        f"来源：{SOURCE}。第一关看毛利，第二关排除超大件，第三关排除同质化商品，第四关看差评里的具体硬伤；验证通过后按分组配额选出入选。",
    )


# ---------- 4. chart + aligned table: the story is an absence (a stopped pipeline) ----------
DAYS = [14, 15, 16, 17, 18, 19, 20, 21]
RUNS = {14: (540, 10), 15: (460, 470), 16: (980, 1950), 17: (920, 1850), 18: (870, 1710), 19: (175, 80), 20: (0, 0), 21: (60, 5)}
LAST_SCHED = (19, 11, 31)
READ_AT = (21, 20, 31)
PHASES = [  # header, success line, coverage, rows
    ("14–15 日：启动", "每天成功 500 次", "覆盖 204–216 张表", "日均同步 435 万 行"),
    ("16–18 日：全天运行", "每天成功 923 次", "覆盖 181–204 张表", "日均同步 415 万 行"),
    ("19 日起：停摆", "19 日上午成功 175 次，之后为 0", "覆盖 104 张；21 日手动补跑 36 张", "19 日同步 211 万 行"),
]


def chart_table():
    W, H, x0, x1, y0, y1 = 720, 250, 46, 712, 26, 210
    Y = lambda v: y1 - (y1 - y0) * v / 3500
    col_w = (x1 - x0) / len(DAYS)
    X = lambda i: x0 + col_w * (i + 0.5)
    bw = 44
    g = []
    for v in (0, 1000, 2000, 3000):
        g.append(L(x0, Y(v), x1, Y(v), "#E3E3E3"))
        g.append(T(x0 - 8, Y(v) + 4, f"{v}", anchor="end"))
    g.append(L(x0, y1, x1, y1, "#999"))
    for i, d in enumerate(DAYS):
        a, b = RUNS[d]
        if a:
            g.append(f'<rect x="{X(i) - bw/2:.1f}" y="{Y(a):.1f}" width="{bw}" height="{Y(0) - Y(a):.1f}" fill="#CFCFCF"/>')
        if b:
            g.append(f'<rect x="{X(i) - bw/2:.1f}" y="{Y(a + b):.1f}" width="{bw}" height="{Y(a) - Y(a + b):.1f}" fill="#8C8C8C"/>')
        g.append(T(X(i), Y(a + b) - 6, f"{a + b}", 12, "#333", "middle"))
        g.append(T(X(i), y1 + 17, f"{d} 日", 12.5, "#333", "middle"))
    a18, b18 = RUNS[18]
    g.append(T(X(4) + bw / 2 + 6, Y(a18 + b18 / 2) + 4, "失败", 12, "#666"))
    g.append(T(X(4) + bw / 2 + 6, Y(a18 / 2) + 4, "成功", 12, "#777"))
    run_days = (16, 17, 18)
    ratio = sum(RUNS[d][1] for d in run_days) / sum(RUNS[d][0] for d in run_days)
    yb = Y(max(sum(RUNS[d]) for d in DAYS)) - 24
    g.append(L(X(2) - bw / 2, yb, X(4) + bw / 2, yb, DARK))
    g.append(L(X(2) - bw / 2, yb, X(2) - bw / 2, yb + 5, DARK))
    g.append(L(X(4) + bw / 2, yb, X(4) + bw / 2, yb + 5, DARK))
    g.append(T(X(3), yb - 6, f"停摆前：失败已是成功的 {ratio:.1f} 倍", 12, DARK, "middle"))
    d, hh, mm = LAST_SCHED
    xs = x0 + col_w * DAYS.index(d) + col_w * (hh * 60 + mm) / 1440
    rd, rh, rm = READ_AT
    hours = (rd - d) * 24 + (rh - hh) + (rm - mm) / 60
    g.append(L(xs, y0 + 10, xs, Y(sum(RUNS[d])) - 22, ACC, 1.2, "4 4"))
    ya = y0 + 22
    g.append(L(xs, ya, x1, ya, ACC, 1.2))
    g.append(L(x1, ya - 4, x1, ya + 4, ACC, 1.2))
    g.append(T(xs + 8, ya - 8, f"{d} 日 {hh}:{mm:02d} 起停摆 {hours:.0f} 小时", 12.5, ACC))
    g.append(T(xs + 8, ya + 18, "原因：定时任务未加载", 12, ACC))
    g.append(T(xs + 8, ya + 33, "（调度器里查无此任务，21 日核）", 11, "#888"))
    g.append(T(X(7), Y(sum(RUNS[21])) - 22, "手动补跑", 11, "#888", "middle"))
    svg = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(g) + "</svg>"

    def share(ds):
        a = sum(RUNS[x][0] for x in ds); b = sum(RUNS[x][1] for x in ds)
        return f"失败占 {b / (a + b) * 100:.0f}%"
    shares = [share([14, 15]), share([16, 17, 18]), share([19])]
    cells = lambda k: "".join(f"<td>{esc(v)}</td>" for v in k)
    table = f"""<table>
  <colgroup><col style="width:{x0 + 2*col_w:.0f}px"><col style="width:{3*col_w:.0f}px"><col></colgroup>
  <thead><tr><th>{PHASES[0][0]}</th><th>{PHASES[1][0]}</th><th style="color:{ACC}">{PHASES[2][0]}</th></tr></thead>
  <tbody>
    <tr>{cells([p[1] for p in PHASES])}</tr>
    <tr>{cells(shares)}</tr>
    <tr>{cells([p[2] for p in PHASES])}</tr>
    <tr>{cells([p[3] for p in PHASES])}</tr>
  </tbody></table>"""
    return page(
        f"数据管道 {d} 日起停摆 {hours:.0f} 小时",
        "每日运行次数，按结果分，北京时间",
        svg,
        f"来源：{SOURCE}，某数据管道运行日志，读取于 {rd} 日 {rh}:{rm:02d}。失败含空表；部分成功与跳过的运行未计入柱高。",
        after=table,
    )


OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
for name, fn in (("trend", trend), ("relation", relation), ("waterfall", waterfall), ("chart-table", chart_table)):
    (OUT / f"{name}.html").write_text(fn())
    print("wrote", OUT / f"{name}.html")
