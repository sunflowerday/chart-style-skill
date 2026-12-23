// Render chart HTML to 2x PNG and fail on layout defects a script can prove.
//
//   node scripts/render.mjs <file.html|dir>... [--out <dir>]          PNGs go next to the HTML unless --out is set
//   node scripts/render.mjs --cutout <in.jpg|png> <out.png> [--width] strip connected white ground to RGBA PNG
//   node scripts/render.mjs --self-test                               every known defect must fail, clean charts pass
//
// Needs Node and Playwright (`npm i -g playwright`); uses installed Chrome, else Playwright's Chromium.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const MIME_BY_EXT = {
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".gif": "image/gif",
  ".svg": "image/svg+xml",
};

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

function fileDataUrl(absPath) {
  const mime = MIME_BY_EXT[path.extname(absPath).toLowerCase()];
  if (!mime || !fs.existsSync(absPath) || !fs.statSync(absPath).isFile()) return null;
  return `data:${mime};base64,${fs.readFileSync(absPath).toString("base64")}`;
}

async function buildImageMap(page) {
  const urls = await page.evaluate(() => {
    const panel = document.querySelector(".panel");
    if (!panel) return [];
    return [...panel.querySelectorAll("img, svg image")]
      .map((el) => (el.getAttribute("src") || el.getAttribute("href") || el.getAttribute("xlink:href") || "").trim())
      .filter((raw) => raw && !raw.startsWith("data:"))
      .map((raw) => {
        try { return new URL(raw, document.baseURI).href; } catch { return ""; }
      })
      .filter((u) => u.startsWith("file:"));
  });
  const map = {};
  for (const u of new Set(urls)) {
    try {
      map[u] = fileDataUrl(fileURLToPath(u));
    } catch {
      map[u] = null;
    }
  }
  return map;
}

// Runs inside the page. Coordinates are CSS pixels.
async function audit(imageMap = {}) {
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

  const panelRasters = [];
  for (const el of panel.querySelectorAll("img, svg image")) {
    if (el.closest("defs")) continue;
    const raw = (el.getAttribute("src") || el.getAttribute("href") || el.getAttribute("xlink:href") || "").trim();
    if (!raw) { add("image-broken", "empty src/href"); continue; }
    let dataSrc = raw;
    if (!raw.startsWith("data:")) {
      let resolved = "";
      try { resolved = new URL(raw, document.baseURI).href; } catch {}
      if (!resolved || (resolved in imageMap && !imageMap[resolved])) { add("image-broken", raw); continue; }
      if (resolved in imageMap) dataSrc = imageMap[resolved];
      else dataSrc = resolved;
    }
    const probe = new Image();
    probe.src = dataSrc;
    const ok = await probe.decode().then(() => probe.naturalWidth > 0 && probe.naturalHeight > 0).catch(() => false);
    if (!ok) { add("image-broken", raw.slice(0, 60)); continue; }
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) { add("image-broken", raw.slice(0, 60)); continue; }

    const isSvgImg = el.tagName.toLowerCase() === "image" && el.namespaceURI === "http://www.w3.org/2000/svg";
    const stretches = isSvgImg
      ? (el.getAttribute("preserveAspectRatio") || "").trim() === "none"
      : (getComputedStyle(el).objectFit || "fill") === "fill";
    const natRatio = probe.naturalWidth / probe.naturalHeight;
    const boxRatio = r.width / r.height;
    if (stretches && Math.abs(boxRatio / natRatio - 1) > 0.05) {
      add("image-stretched", `${Math.round(r.width)}x${Math.round(r.height)} vs ${probe.naturalWidth}x${probe.naturalHeight}`);
    }
    let dl = r.left, dt = r.top, dw = r.width, dh = r.height;
    if (!stretches) {
      const scale = Math.min(r.width / probe.naturalWidth, r.height / probe.naturalHeight);
      dw = probe.naturalWidth * scale;
      dh = probe.naturalHeight * scale;
      dl = r.left + (r.width - dw) / 2;
      dt = r.top + (r.height - dh) / 2;
    }
    const cw = Math.max(1, Math.round(dw)), ch = Math.max(1, Math.round(dh));
    const canvas = document.createElement("canvas");
    canvas.width = cw;
    canvas.height = ch;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(probe, 0, 0, cw, ch);
    const rgba = ctx.getImageData(0, 0, cw, ch).data;
    panelRasters.push({
      l: dl, t: dt, r: dl + dw, b: dt + dh,
      alphaAt(px, py) {
        const ix = Math.floor(((px - dl) / dw) * cw), iy = Math.floor(((py - dt) / dh) * ch);
        if (ix < 0 || ix >= cw || iy < 0 || iy >= ch) return 0;
        return rgba[(iy * cw + ix) * 4 + 3];
      },
    });
  }

  if (panelRasters.length) {
    for (const el of panel.querySelectorAll("*")) {
      if (el.closest("svg, table, h1, .scope, .note") || el.children.length > 0) continue;
      const s = (el.textContent || "").trim();
      if (!s) continue;
      const t = box(el);
      let hits = 0;
      for (let py = Math.floor(t.t + 2); py < Math.ceil(t.b - 2) && hits <= 6; py++) {
        for (let px = Math.floor(t.l + 1); px < Math.ceil(t.r - 1) && hits <= 6; px++) {
          if (panelRasters.some((im) => im.alphaAt(px, py) > 32)) hits++;
        }
      }
      if (hits > 6) add("text-on-image", s);
    }
  }

  for (const svg of panel.querySelectorAll("svg")) {
    const sb = box(svg);
    const rasters = panelRasters.filter((im) => overlap(im, sb).every((v) => v > 1));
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
      if (rasters.length) {
        const cx = (c.l + c.r) / 2, cy = (c.t + c.b) / 2, rad = Math.max(3, (c.r - c.l) / 2 + 2);
        let onSubject = false;
        for (let dy = -rad; dy <= rad && !onSubject; dy++) {
          for (let dx = -rad; dx <= rad && !onSubject; dx++) {
            if (rasters.some((im) => im.alphaAt(cx + dx, cy + dy) > 32)) onSubject = true;
          }
        }
        if (!onSubject) add("leader-misses-subject", `point at ${Math.round(cx - sb.l)},${Math.round(cy - sb.t)}`);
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
      if (rasters.length) {
        let hits = 0;
        for (let py = Math.floor(t.t + 2); py < Math.ceil(t.b - 2) && hits <= 6; py++) {
          for (let px = Math.floor(t.l + 1); px < Math.ceil(t.r - 1) && hits <= 6; px++) {
            if (rasters.some((im) => im.alphaAt(px, py) > 32)) hits++;
          }
        }
        if (hits > 6) add("text-on-image", t.s);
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

// Flood-fill exterior flat white background to alpha=0, un-halo the 1px boundary, and tight-crop.
async function cutoutWhiteInBrowser({ src, targetW }) {
  const img = new Image();
  img.src = src;
  await img.decode();
  const w = img.naturalWidth, h = img.naturalHeight;
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const ctx = c.getContext("2d");
  ctx.drawImage(img, 0, 0);
  const imd = ctx.getImageData(0, 0, w, h);
  const d = imd.data;
  const isBg = (i) => {
    const r = d[i], g = d[i + 1], b = d[i + 2];
    return r >= 240 && g >= 240 && b >= 240 && Math.max(r, g, b) - Math.min(r, g, b) <= 14;
  };
  const bg = new Uint8Array(w * h);
  const q = new Int32Array(w * h);
  let head = 0, tail = 0;
  const push = (idx) => { bg[idx] = 1; q[tail++] = idx; };
  for (let x = 0; x < w; x++) {
    if (!bg[x] && isBg(x * 4)) push(x);
    const bi = (h - 1) * w + x;
    if (!bg[bi] && isBg(bi * 4)) push(bi);
  }
  for (let y = 0; y < h; y++) {
    const li = y * w, ri = y * w + w - 1;
    if (!bg[li] && isBg(li * 4)) push(li);
    if (!bg[ri] && isBg(ri * 4)) push(ri);
  }
  while (head < tail) {
    const idx = q[head++];
    const x = idx % w, y = (idx - x) / w;
    if (x > 0 && !bg[idx - 1] && isBg((idx - 1) * 4)) push(idx - 1);
    if (x + 1 < w && !bg[idx + 1] && isBg((idx + 1) * 4)) push(idx + 1);
    if (y > 0 && !bg[idx - w] && isBg((idx - w) * 4)) push(idx - w);
    if (y + 1 < h && !bg[idx + w] && isBg((idx + w) * 4)) push(idx + w);
  }
  let minX = w, minY = h, maxX = 0, maxY = 0;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const idx = y * w + x, p = idx * 4;
      if (bg[idx]) { d[p + 3] = 0; continue; }
      const adj = (x > 0 && bg[idx - 1]) || (x + 1 < w && bg[idx + 1]) || (y > 0 && bg[idx - w]) || (y + 1 < h && bg[idx + w]);
      if (adj) {
        const m = Math.min(d[p], d[p + 1], d[p + 2]);
        if (m > 160) {
          const af = Math.max(0, Math.min(1, (255 - m) / 105));
          if (af < 0.05) { d[p + 3] = 0; continue; }
          d[p]     = Math.max(0, Math.min(255, Math.round((d[p]     - 255 * (1 - af)) / af)));
          d[p + 1] = Math.max(0, Math.min(255, Math.round((d[p + 1] - 255 * (1 - af)) / af)));
          d[p + 2] = Math.max(0, Math.min(255, Math.round((d[p + 2] - 255 * (1 - af)) / af)));
          d[p + 3] = Math.round(af * 255);
        }
      }
      if (d[p + 3] > 16) {
        if (x < minX) minX = x;
        if (x > maxX) maxX = x;
        if (y < minY) minY = y;
        if (y > maxY) maxY = y;
      }
    }
  }
  if (maxX < minX) { minX = 0; minY = 0; maxX = w - 1; maxY = h - 1; }
  ctx.putImageData(imd, 0, 0);
  const pad = 20;
  const cx0 = Math.max(0, minX - pad), cy0 = Math.max(0, minY - pad);
  const cw = Math.min(w, maxX + pad + 1) - cx0, ch = Math.min(h, maxY + pad + 1) - cy0;
  const outW = targetW > 0 ? targetW : cw;
  const outH = Math.max(1, Math.round((ch * outW) / cw));
  const out = document.createElement("canvas");
  out.width = outW;
  out.height = outH;
  const octx = out.getContext("2d");
  octx.imageSmoothingEnabled = true;
  octx.imageSmoothingQuality = "high";
  octx.drawImage(c, cx0, cy0, cw, ch, 0, 0, outW, outH);
  return { b64: out.toDataURL("image/png").split(",")[1], width: outW, height: outH };
}

// 48x48 RGBA PNG: 12px transparent margin around a 24x24 opaque #C37648 square.
const CUTOUT = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADAAAAAwCAYAAABXAvmHAAAAP0lEQVR42u3PUQkAMAhAQeMtkQUN5ir4I4xxBy/AiwAAYKzy9GYGDBgwYMCAAQMGDBgwYMCAAQMG3hwAAPjIBYRkoEzBmFmlAAAAAElFTkSuQmCC";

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
  "image-broken": wrap('<image href="data:image/png;base64,bad" x="10" y="10" width="60" height="40"/>'),
  "image-stretched": wrap(`<image href="${CUTOUT}" x="10" y="10" width="120" height="40" preserveAspectRatio="none"/>`),
  "text-on-image": wrap(`<image href="${CUTOUT}" x="10" y="10" width="60" height="60"/><text x="26" y="44">压住实物</text>`),
  "leader-misses-subject": wrap(`<image href="${CUTOUT}" x="10" y="10" width="60" height="60"/><circle cx="14" cy="14" r="3"/><line x1="17" y1="14" x2="90" y2="14" stroke="#666"/><text x="95" y="18">指空</text>`),
};
const CLEAN = wrap(`<line x1="50" y1="0" x2="50" y2="90" stroke="#555"/><rect x="40" y="15" width="70" height="20" fill="#FAFAFA"/>
<text x="44" y="30">−12,000</text><rect x="150" y="20" width="60" height="40" fill="#C37648"/><text x="180" y="44" text-anchor="middle">46%</text>
<text x="230" y="44">2026-09-10</text>`);
const CLEAN_CUTOUT = wrap(`<image href="${CUTOUT}" x="10" y="10" width="60" height="60"/>
<circle cx="40" cy="40" r="3" fill="#C37648"/><line x1="44" y1="40" x2="90" y2="40" stroke="#666"/>
<text x="95" y="44">微通道冷板 78%</text><text x="12" y="18">透明留白区</text>`);

const args = process.argv.slice(2);
const selfTest = args.includes("--self-test");
const cutoutAt = args.indexOf("--cutout");
const widthAt = args.indexOf("--width");
const outAt = args.indexOf("--out");
const outDir = outAt >= 0 ? args[outAt + 1] : null;
const cutoutIn = cutoutAt >= 0 ? args[cutoutAt + 1] : null;
const cutoutOut = cutoutAt >= 0 ? args[cutoutAt + 2] : null;
const cutoutWidth = widthAt >= 0 ? Number(args[widthAt + 1]) : 840;
const skipIdx = new Set(
  [outAt, outAt >= 0 ? outAt + 1 : -1, cutoutAt, cutoutAt >= 0 ? cutoutAt + 1 : -1, cutoutAt >= 0 ? cutoutAt + 2 : -1, widthAt, widthAt >= 0 ? widthAt + 1 : -1].filter((i) => i >= 0),
);
const inputs = args.filter((a, i) => !a.startsWith("--") && !skipIdx.has(i));

if (!selfTest && cutoutAt < 0 && !inputs.length) {
  console.error("usage: node scripts/render.mjs <file.html|dir>... [--out <dir>] | --cutout <in> <out> [--width <px>] | --self-test");
  process.exit(2);
}
if (cutoutAt >= 0 && (!cutoutIn || !cutoutOut)) {
  console.error("usage: node scripts/render.mjs --cutout <in.jpg|png> <out.png> [--width <px>]");
  process.exit(2);
}

const { chromium } = loadPlaywright();
const browser = await chromium.launch({ channel: "chrome" }).catch(() => chromium.launch());
const page = await browser.newPage({ viewport: { width: 1400, height: 2000 }, deviceScaleFactor: 2 });
let failed = 0;
try {
  if (cutoutAt >= 0) {
    const src = fileDataUrl(path.resolve(cutoutIn));
    if (!src) throw new Error(`Cannot read input image: ${cutoutIn}`);
    const res = await page.evaluate(cutoutWhiteInBrowser, { src, targetW: cutoutWidth });
    fs.mkdirSync(path.dirname(path.resolve(cutoutOut)), { recursive: true });
    fs.writeFileSync(path.resolve(cutoutOut), Buffer.from(res.b64, "base64"));
    console.log(`ok   ${cutoutIn} -> ${cutoutOut} (${res.width}x${res.height} RGBA)`);
  } else if (selfTest) {
    for (const [kind, html] of Object.entries(DEFECTS)) {
      await page.setContent(html);
      const got = await page.evaluate(audit, {});
      const ok = got.some((x) => x.startsWith(kind + ":"));
      if (!ok) failed++;
      console.log(`${ok ? "ok  " : "MISS"} ${kind}`);
    }
    for (const [label, html] of [["clean chart", CLEAN], ["clean cutout", CLEAN_CUTOUT]]) {
      await page.setContent(html);
      const got = await page.evaluate(audit, {});
      if (got.length) failed++;
      console.log(`${got.length ? "FAIL" : "ok  "} ${label} ${got.join("; ")}`);
    }
  } else {
    const files = inputs.flatMap((p) => fs.statSync(p).isDirectory()
      ? fs.readdirSync(p).filter((f) => f.endsWith(".html")).sort().map((f) => path.join(p, f))
      : [p]);
    if (outDir) fs.mkdirSync(outDir, { recursive: true });
    for (const file of files) {
      await page.goto(pathToFileURL(path.resolve(file)).href);
      await page.evaluate(async () => {
        await document.fonts.ready;
        await Promise.all([...document.images].map((im) => im.complete ? null : new Promise((r) => { im.onload = r; im.onerror = r; })));
      });
      const imageMap = await buildImageMap(page);
      const issues = await page.evaluate(audit, imageMap);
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
