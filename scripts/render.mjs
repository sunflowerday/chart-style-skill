// Render chart HTML to 2x PNG and fail on layout defects a script can prove.
//
//   node scripts/render.mjs <file.html|dir>... [--out <dir>]   PNGs go next to the HTML unless --out is set
//   node scripts/render.mjs --self-test                        every known defect must fail, a clean chart must pass
//
// Needs Node and Playwright (`npm i -g playwright`); uses installed Chrome, else Playwright's Chromium.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { pathToFileURL } from "node:url";

function loadPlaywright() {
  const roots = [process.cwd(), import.meta.dirname];
  try {
    roots.push(path.dirname(execFileSync("npm", ["root", "-g"], { encoding: "utf8" }).trim()));
  } catch {}
  for (const root of roots) {
    for (const base of [path.join(root, "_.js"), path.join(root, "node_modules", "_.js")]) {
      try {
        return createRequire(base)("playwright");
      } catch {}
    }
  }
  throw new Error("Playwright not found. Install it with: npm i -g playwright");
}

// Runs inside the page. Coordinates are CSS pixels.
function audit() {
  const PANEL = "rgb(250, 250, 250)";
  const issues = [];
  const panel = document.querySelector(".panel");
  if (!panel) return ["missing .panel"];
  const add = (kind, detail) => issues.push(`${kind}: ${detail}`);
  const box = (el) => {
    const r = el.getBoundingClientRect();
    return { l: r.left, r: r.right, t: r.top, b: r.bottom };
  };
  const overlap = (a, b) => [Math.min(a.r, b.r) - Math.max(a.l, b.l), Math.min(a.b, b.b) - Math.max(a.t, b.t)];
  const lineCount = (el) => Math.round(el.getBoundingClientRect().height / parseFloat(getComputedStyle(el).lineHeight));

  const h1 = panel.querySelector("h1");
  const note = panel.querySelector(".note");
  if (h1 && lineCount(h1) > 1) add("title-wraps", h1.textContent.trim());
  if (note && lineCount(note) > 2) add("note-too-long", `${lineCount(note)} lines, max 2`);
  if (panel.scrollWidth > panel.clientWidth + 1) add("panel-overflow", `${panel.scrollWidth} > ${panel.clientWidth}`);

  const copy = panel.innerText + "\n" + [...panel.querySelectorAll("svg text")].map((t) => t.textContent).join("\n");
  for (const m of new Set(copy.match(/(?<![\w,.\-])-\d[\d,.]*%?/g) || [])) add("ascii-minus", `"${m}" should use −`);
  for (const m of new Set(copy.match(/(?<![\w,.\-])\d{5,}(?![\w,\-])/g) || [])) add("no-thousands-separator", m);

  for (const svg of panel.querySelectorAll("svg")) {
    const sb = box(svg);
    const texts = [], circles = [], segs = [], rects = [];
    [...svg.querySelectorAll("text,circle,line,polyline,rect")].forEach((el, z) => {
      if (el.closest("defs")) return;
      const cs = getComputedStyle(el);
      const b = { ...box(el), z, el };
      if (el.tagName === "text") {
        if (el.textContent.trim()) texts.push({ ...b, s: el.textContent.trim() });
      } else if (el.tagName === "circle") {
        circles.push(b);
      } else if (el.tagName === "rect") {
        rects.push({ ...b, masks: cs.fill === PANEL, framed: cs.stroke !== "none" && cs.stroke !== PANEL });
      } else {
        const m = el.getScreenCTM();
        const pts = el.tagName === "line"
          ? [[el.x1, el.y1], [el.x2, el.y2]].map(([x, y]) => new DOMPoint(x.baseVal.value, y.baseVal.value))
          : [...el.points].map((p) => new DOMPoint(p.x, p.y));
        const q = pts.map((p) => p.matrixTransform(m));
        for (let i = 1; i < q.length; i++) segs.push({ a: q[i - 1], b: q[i], z });
      }
    });

    for (const t of texts) {
      if (t.l < sb.l - 1 || t.r > sb.r + 1 || t.t < sb.t - 1 || t.b > sb.b + 1) add("text-clipped", t.s);
    }
    texts.forEach((a, i) => texts.slice(i + 1).forEach((b) => {
      const [x, y] = overlap(a, b);
      if (x > 1.5 && y > 2) add("text-overlap", `"${a.s}" / "${b.s}"`);
    }));
    for (const c of circles) {
      for (const t of texts) {
        const [x, y] = overlap({ l: t.l, r: t.r, t: t.t + 2, b: t.b - 2 }, c);
        if (x > 0.5 && y > 0.5) add("text-on-point", t.s);
      }
      if (rects.some((r) => r.masks && r.z > c.z && overlap(r, c).every((v) => v > 0.5))) {
        add("point-covered", `label background hides the point at ${Math.round(c.l - sb.l)},${Math.round(c.t - sb.t)}`);
      }
    }
    for (const t of texts) {
      const cx = (t.l + t.r) / 2, cy = (t.t + t.b) / 2;
      for (const r of rects) {
        const inside = cx > r.l && cx < r.r && cy > r.t && cy < r.b;
        const [x, y] = overlap({ l: t.l, r: t.r, t: t.t + 2, b: t.b - 2 }, r);
        const spills = t.l < r.l || t.r > r.r || t.t + 2 < r.t || t.b - 2 > r.b;
        if (r.framed && inside && (t.l - r.l < 5 || r.r - t.r < 5)) add("box-text-cramped", t.s);
        else if (!r.masks && x > 1 && y > 1 && spills) add("text-crosses-bar-edge", t.s);
      }
      // Trim ascent/descent so a line that only grazes the text box is not reported
      const core = { l: t.l + 1, r: t.r - 1, t: t.t + 3, b: t.b - 3 };
      for (const s of segs) {
        const n = Math.ceil(Math.hypot(s.b.x - s.a.x, s.b.y - s.a.y));
        let hit = false;
        for (let k = 0; k <= n && !hit; k++) {
          const px = s.a.x + ((s.b.x - s.a.x) * k) / (n || 1), py = s.a.y + ((s.b.y - s.a.y) * k) / (n || 1);
          hit = px > core.l && px < core.r && py > core.t && py < core.b;
        }
        if (!hit) continue;
        const hidden = rects.some((r) => r.z > s.z && r.z < t.z && r.l <= core.l && r.r >= core.r && r.t <= core.t && r.b >= core.b);
        if (!hidden) { add("line-through-text", t.s); break; }
      }
    }
  }
  return issues;
}

const wrap = (svg, { title = "标题", note = "注：来源。" } = {}) => `<!doctype html><meta charset="utf-8"><style>
*{margin:0;padding:0}body{padding:20px;font-family:Arial}.panel{width:400px;background:#FAFAFA}
h1{font-size:19px;line-height:1.3}.note{font-size:11px;line-height:1.4}svg{display:block}</style>
<figure class="panel"><h1>${title}</h1><svg width="400" height="100" font-size="12">${svg}</svg><div class="note">${note}</div></figure>`;

const DEFECTS = {
  "title-wraps": wrap("", { title: "很长的标题".repeat(8) }),
  "note-too-long": wrap("", { note: "很长的底注".repeat(30) }),
  "panel-overflow": wrap("").replace("</figure>", '<div style="width:500px">x</div></figure>'),
  "ascii-minus": wrap('<text x="9" y="30">-12%</text>'),
  "no-thousands-separator": wrap('<text x="9" y="30">12000</text>'),
  "text-clipped": wrap('<text x="380" y="30">超出右边界</text>'),
  "text-overlap": wrap('<text x="9" y="30">重叠甲</text><text x="15" y="33">重叠乙</text>'),
  "text-on-point": wrap('<circle cx="20" cy="26" r="4"/><text x="9" y="30">压住数据点</text>'),
  "point-covered": wrap('<circle cx="20" cy="26" r="4"/><rect x="10" y="15" width="40" height="20" fill="#FAFAFA"/>'),
  "box-text-cramped": wrap('<rect x="9" y="15" width="50" height="22" fill="#FAFAFA" stroke="#666"/><text x="34" y="30" text-anchor="middle">胶囊装不下</text>'),
  "text-crosses-bar-edge": wrap('<rect x="9" y="15" width="30" height="22" fill="#C37648"/><text x="20" y="30">跨出柱边</text>'),
  "line-through-text": wrap('<polyline points="0,20 60,34" stroke="#999" fill="none"/><text x="9" y="30">折线穿字</text>'),
};
const CLEAN = wrap(`<line x1="50" y1="0" x2="50" y2="90" stroke="#555"/><rect x="40" y="15" width="70" height="20" fill="#FAFAFA"/>
<text x="44" y="30">−12,000</text><rect x="150" y="20" width="60" height="40" fill="#C37648"/><text x="180" y="44" text-anchor="middle">46%</text>
<text x="230" y="44">2026-09-10</text>`);

const args = process.argv.slice(2);
const selfTest = args.includes("--self-test");
const outAt = args.indexOf("--out");
const outDir = outAt >= 0 ? args[outAt + 1] : null;
const inputs = args.filter((a, i) => !a.startsWith("--") && (outAt < 0 || i !== outAt + 1));
if (!selfTest && !inputs.length) {
  console.error("usage: node scripts/render.mjs <file.html|dir>... [--out <dir>] | --self-test");
  process.exit(2);
}

const { chromium } = loadPlaywright();
const browser = await chromium.launch({ channel: "chrome" }).catch(() => chromium.launch());
const page = await browser.newPage({ viewport: { width: 1400, height: 2000 }, deviceScaleFactor: 2 });
let failed = 0;
try {
  if (selfTest) {
    for (const [kind, html] of Object.entries(DEFECTS)) {
      await page.setContent(html);
      const got = await page.evaluate(audit);
      const ok = got.some((x) => x.startsWith(kind + ":"));
      if (!ok) failed++;
      console.log(`${ok ? "ok  " : "MISS"} ${kind}`);
    }
    await page.setContent(CLEAN);
    const got = await page.evaluate(audit);
    if (got.length) failed++;
    console.log(`${got.length ? "FAIL" : "ok  "} clean chart ${got.join("; ")}`);
  } else {
    const files = inputs.flatMap((p) => fs.statSync(p).isDirectory()
      ? fs.readdirSync(p).filter((f) => f.endsWith(".html")).sort().map((f) => path.join(p, f))
      : [p]);
    if (outDir) fs.mkdirSync(outDir, { recursive: true });
    for (const file of files) {
      await page.goto(pathToFileURL(path.resolve(file)).href);
      await page.evaluate(() => document.fonts.ready);
      const issues = await page.evaluate(audit);
      if (issues[0] === "missing .panel") {
        failed++;
        console.log(`FAIL ${file}\n       missing .panel, not rendered`);
        continue;
      }
      // Clip instead of resizing the viewport: a resize right before capture makes Chrome repeat tiles in the PNG
      const clip = await page.evaluate(() => {
        const r = document.querySelector(".panel").getBoundingClientRect();
        return { x: 0, y: 0, width: Math.ceil(r.right + r.left), height: Math.ceil(r.bottom + r.top) };
      });
      const png = path.join(outDir || path.dirname(file), path.basename(file, ".html") + ".png");
      await page.screenshot({ path: png, clip });
      if (issues.length) failed++;
      console.log(`${issues.length ? "FAIL" : "ok  "} ${file} -> ${png}`);
      for (const x of issues) console.log(`       ${x}`);
    }
  }
} finally {
  await browser.close();
}
process.exit(failed ? 1 : 0);
