// All pixel art is drawn by code: no image files.
// Sprites face right. Each frame is drawn once on its own small canvas, outlined, and kept.
const Art = (() => {
const INK = "#0a0718";
// Colour ramps: light, middle, dark.
const YEL = ["#fff2a8", "#ffd34d", "#e2842f"], PNK = ["#ffa3c7", "#ff4d8d", "#a3246b"], CYN = ["#d2fffb", "#3df5e6", "#1c8db0"],
  RED = ["#ff9a7d", "#ff3344", "#99143f"], VIO = ["#c3adff", "#8662ff", "#46309e"], GRN = ["#d8ffdc", "#5dff9b", "#1f9c72"],
  WHT = ["#ffffff", "#dedaf5", "#968ec6"], NGT = ["#5a529a", "#332d66", "#1d1840"], ORG = ["#ffd58a", "#ff9838", "#c24a26"],
  BLU = ["#9fd0ff", "#4a86f0", "#2a3f9e"], PAP = ["#fff8e2", "#efe2c2", "#b89f86"], SKIN = ["#e8a878", "#c27c50", "#8a4c3c"];
const { sin, cos, abs, max, min, round, floor, ceil, sqrt, hypot, PI } = Math;
const TAU = PI * 2;
const rnd = n => { const v = sin(n * 127.1 + 3.7) * 43758.5453; return v - floor(v); };
const canvas = (w, h) => Object.assign(document.createElement("canvas"), { width: w, height: h });

const FONT = { A: "25755", B: "65656", C: "34443", D: "65556", E: "74647", F: "74644", G: "34553", H: "55755", I: "72227", J: "11152", K: "55655", L: "44447", M: "hrlhh", N: "9db99", O: "75557", P: "75744", Q: "75571", R: "65655", S: "34216", T: "72222", U: "55557", V: "55552", W: "hhlrh", X: "55255", Y: "55222", Z: "71247", 0: "75557", 1: "26227", 2: "61247", 3: "71317", 4: "55711", 5: "74616", 6: "34757", 7: "71122", 8: "75757", 9: "75716", "!": "22202", "?": "71202", ".": "00002", ":": "02020", "-": "00700", "+": "02720", "%": "51245", " ": "00000" };

const WIDE = { M: 5, W: 5, N: 4 }, chW = ch => WIDE[ch] || 3;
const textW = (s, k = 1) => [...s].reduce((a, ch) => a + chW(ch) + 1, -1) * k;
let mirrored = false; // true while painting a flipped sprite, so that its words stay readable

// Drawing tools that only ever fill whole pixels.
function pen(c) {
  const late = [];
  const p = {
    c, late,
    top: fn => late.push(fn), // drawn after the outline: beams, sparks, sweat
    b(x, y, w, h, col) { p.c.fillStyle = col; p.c.fillRect(round(x), round(y), round(w), round(h)); },
    e(cx, cy, rx, ry, col) {
      p.c.fillStyle = col;
      for (let y = floor(cy - ry); y < cy + ry; y++) {
        const k = 1 - ((y + .5 - cy) / ry) ** 2; if (k <= 0) continue;
        const a = round(cx - rx * sqrt(k)), z = round(cx + rx * sqrt(k)); p.c.fillRect(a, y, z - a, 1);
      }
    },
    ball(cx, cy, rx, ry, [light, mid, dark]) {
      p.e(cx, cy, rx, ry, mid);
      for (let y = floor(cy - ry); y < cy + ry; y++) for (let x = floor(cx - rx); x < cx + rx; x++) {
        const nx = (x + .5 - cx) / rx, ny = (y + .5 - cy) / ry, a = round(cx - rx * sqrt(max(0, 1 - ny * ny))), z = round(cx + rx * sqrt(max(0, 1 - ny * ny)));
        if (x < a || x >= z || abs(ny) >= 1) continue;
        const d = nx * .5 + ny * .8;
        if (d > .5) p.b(x, y, 1, 1, dark); else if (hypot(nx + .35, ny + .45) < .33) p.b(x, y, 1, 1, light);
      }
    },
    q(pts, col) {
      p.c.fillStyle = col;
      const ys = pts.map(a => a[1]);
      for (let y = floor(min(...ys)); y < max(...ys); y++) {
        const xs = [];
        pts.forEach(([x0, y0], i) => { const [x1, y1] = pts[(i + 1) % pts.length], m = y + .5; if (y0 <= m !== y1 <= m) xs.push(x0 + (m - y0) / (y1 - y0) * (x1 - x0)); });
        xs.sort((a, b) => a - b);
        for (let i = 0; i + 1 < xs.length; i += 2) { const a = round(xs[i]); p.c.fillRect(a, y, max(1, round(xs[i + 1]) - a), 1); }
      }
    },
    l(x0, y0, x1, y1, w, col) {
      p.c.fillStyle = col;
      const n = ceil(max(abs(x1 - x0), abs(y1 - y0), 1));
      for (let i = 0; i <= n; i++) p.c.fillRect(round(x0 + (x1 - x0) * i / n - w / 2), round(y0 + (y1 - y0) * i / n - w / 2), w, w);
    },
    // Arm or leg with a joint: bend > 0 pushes the joint forward.
    limb(x0, y0, x1, y1, bend, w, col) {
      const mx = (x0 + x1) / 2, my = (y0 + y1) / 2, d = hypot(x1 - x0, y1 - y0) || 1, k = bend * max(0, 1 - d / 13);
      const jx = mx + (y1 - y0) / d * k, jy = my - (x1 - x0) / d * k;
      p.l(x0, y0, jx, jy, w, col); p.l(jx, jy, x1, y1, w, col);
    },
    s(x, y, rows, col) { p.c.fillStyle = col; rows.split("/").forEach((r, j) => [...r].forEach((ch, i) => ch !== "." && p.c.fillRect(round(x) + i, round(y) + j, 1, 1))); },
    t(text, x, y, col, k = 1) {
      p.c.fillStyle = col; let at = 0; const all = textW(text);
      for (const ch of text) { const w = chW(ch); [...FONT[ch]].forEach((r, j) => { for (let b = 0; b < w; b++) if (parseInt(r, 32) >> (w - 1 - b) & 1) p.c.fillRect(round(x) + (mirrored ? all - 1 - at - b : at + b) * k, round(y) + j * k, k, k); }); at += w + 1; }
    },
  };
  return p;
}

function tinted(src, col) {
  const o = canvas(src.width, src.height), c = o.getContext("2d");
  c.drawImage(src, 0, 0); c.globalCompositeOperation = "source-in"; c.fillStyle = col; c.fillRect(0, 0, o.width, o.height);
  return o;
}
// Dark outline around the shape and a thin cool light on its upper left edge.
function inked(src, rim = "#c9d8ff") {
  const o = canvas(src.width, src.height), c = o.getContext("2d"), dark = tinted(src, INK);
  for (const [x, y] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) c.drawImage(dark, x, y);
  c.drawImage(src, 0, 0);
  const edge = tinted(src, rim), e = edge.getContext("2d");
  e.globalCompositeOperation = "destination-out"; e.drawImage(src, 1, 1);
  c.globalAlpha = .38; c.drawImage(edge, 0, 0);
  return o;
}
// name: { w, h, st: { state: [frames, frames per second, 1 = play once] }, draw(pen, state, frame) }
const S = {};

const walk = (f, n, len, lift) => { const a = f / n * TAU; return [len * cos(a), min(0, sin(a)) * lift]; };

S.hero = {
  w: 24, h: 32,
  st: { idle: [24, 8], run: [8, 15], jump: [3, 12, 1], fall: [2, 8], dash: [3, 18], scan: [6, 10], throw: [5, 18, 1], hurt: [2, 10], win: [8, 10] },
  draw(p, s, f) {
    let up = 0, lean = 0, far = [-3, 0], near = [3, 0], hFar = [4, -10], hNear = [-5, -10], tip = [-10, -23], eye = "open", squash = 0;
    if (s === "idle") { up = f % 8 > 3 ? -1 : 0; tip = [-10, -22 - up]; if (f === 20) eye = "shut"; }
    if (s === "run") {
      near = walk(f, 8, 7, 6); far = walk(f + 4, 8, 7, 6); up = [0, -1, 1, 1, 0, -1, 1, 1][f]; lean = 2;
      const a = f / 8 * TAU; hNear = [-1 - 7 * cos(a), -12 - 2 * abs(cos(a))]; hFar = [3 + 6 * cos(a), -13 - abs(cos(a))];
      tip = [-12, -24 + [0, -2, -3, -1, 0, -2, -3, -1][f]];
    }
    if (s === "jump") { up = 1 + (f === 0 ? -1 : 1); near = [4, -5]; far = [-4, -1]; hNear = [-8, -19]; hFar = [8, -21]; tip = [-8, -17]; squash = f === 0 ? 0 : -1; lean = 1; }
    if (s === "fall") { up = 1; near = [5, -2]; far = [-5, -4]; hNear = [-9, -21 + f]; hFar = [9, -20 - f]; tip = [-8, -34 + f]; eye = "wide"; }
    if (s === "dash") { up = -3; lean = 6; near = [-9, -3 - f % 2]; far = [-6, -6]; hNear = [-8, -13]; hFar = [10, -14]; tip = [-13, -23 + f % 2]; eye = "keen"; }
    if (s === "scan") { hFar = [9, -16]; hNear = [-5, -11]; eye = "visor"; up = f > 2 ? -1 : 0; }
    if (s === "throw") { hNear = [[-9, -17], [-8, -21], [5, -24], [11, -16], [9, -12]][f]; hFar = [[5, -14], [5, -14], [-2, -12], [-5, -11], [-4, -11]][f]; lean = [-2, -2, 2, 4, 3][f]; near = [5, 0]; far = [-5, 0]; tip = [[-10, -22], [-11, -24], [-12, -25], [-13, -23], [-11, -22]][f]; eye = "keen"; }
    if (s === "hurt") { lean = -4; up = -1; near = [6, -2 - f]; far = [1, 0]; hNear = [7, -20]; hFar = [9, -17]; tip = [-12, -30]; eye = "ouch"; }
    if (s === "win") { const k = [0, 1, 4, 6, 6, 4, 1, 0][f]; up = k; near = k > 2 ? [5, -k - 4] : [4, 0]; far = [-3, -k]; hFar = k > 2 ? [12, -33 - k] : [9, -20]; hNear = [-7, -13 - k]; tip = [-9, -24 + (f < 4 ? 4 : -5) - k]; eye = "glad"; squash = k === 0 ? 1 : 0; }
    const hip = -9 - up + squash, neck = -17 - up + squash, hx = lean, hy = -23 - up + squash * 2;
    const hand = (at, dark) => p.b(at[0] - 1, at[1] - 1, 3, 3, SKIN[dark ? 2 : 1]);
    const shoe = ([x, y], c) => { p.b(x - 2, y - 3, 5, 2, c); p.b(x - 2, y - 1, 6, 1, "#fff"); };
    // far arm and leg, darker
    p.limb(lean / 2 + 2, neck + 2, ...hFar, -5, 3, YEL[2]); hand(hFar, 1);
    p.limb(1, hip, far[0], far[1] - 3, 5, 3, "#2b2c70"); shoe(far, PNK[2]);
    // hood tip flops behind
    p.q([[hx - 3, hy - 7], [hx - 7, hy + 3], [tip[0] + lean / 2, tip[1] + 1], [tip[0] + lean / 2, tip[1] - 1]], YEL[2]);
    p.b(tip[0] + lean / 2 - 1, tip[1] - 1, 3, 3, CYN[1]);
    p.limb(-1, hip, near[0], near[1] - 3, 5, 4, "#4048a4"); shoe(near, PNK[1]);
    // hoodie
    const w = 5 + squash;
    p.q([[lean / 2 - w + 1, neck], [lean / 2 + w, neck], [w, hip + 2], [-w, hip + 2]], YEL[1]);
    p.b(-w, hip, w * 2, 2, YEL[2]); p.q([[lean / 2 - w + 1, neck], [lean / 2 - w + 3, neck], [-w + 2, hip], [-w, hip]], YEL[2]);
    p.b(lean / 2 + 1, neck + 3, 3, 2, CYN[1]);
    // head
    p.ball(hx, hy, 8 + max(0, squash), 7.5 - squash * .5, YEL);
    p.e(hx + 2.5, hy + 1, 5.5, 5, "#3b2233");
    p.e(hx + 3, hy + 2, 5, 4, SKIN[1]); p.b(hx + 1, hy + 4, 6, 1, SKIN[0]);
    p.q([[hx - 2, hy - 3], [hx + 7, hy - 3], [hx + 8, hy + 1], [hx + 5, hy - 1], [hx + 3, hy + 1], [hx + 1, hy - 1], [hx - 2, hy + 2]], "#3b2233");
    if (eye === "open" || eye === "keen") { p.b(hx + 2, hy + 1, 2, 3, INK); p.b(hx + 6, hy + 1, 2, 3, INK); p.b(hx + 2, hy + 1, 1, 1, "#fff"); p.b(hx + 6, hy + 1, 1, 1, "#fff"); if (eye === "keen") p.b(hx + 1, hy, 7, 1, "#3b2233"); }
    if (eye === "wide") { p.b(hx + 2, hy, 2, 4, INK); p.b(hx + 6, hy, 2, 4, INK); p.b(hx + 4, hy + 4, 2, 2, "#7a2233"); }
    if (eye === "shut") { p.b(hx + 1, hy + 2, 3, 1, INK); p.b(hx + 6, hy + 2, 2, 1, INK); }
    if (eye === "glad") { p.s(hx + 1, hy + 1, ".#./#.#", INK); p.s(hx + 5, hy + 1, ".#./#.#", INK); p.b(hx + 3, hy + 4, 3, 2, "#fff"); }
    if (eye === "ouch") { p.s(hx + 1, hy + 1, "#../.#./#..", INK); p.s(hx + 5, hy + 1, "..#/.#./..#", INK); p.b(hx + 3, hy + 5, 3, 1, "#7a2233"); }
    if (eye === "visor") { p.b(hx - 5, hy, 14, 4, CYN[2]); p.b(hx + 1, hy, 8, 4, CYN[1]); p.b(hx + 2 + f, hy, 2, 4, "#fff"); }
    // near arm
    p.limb(lean / 2 - 3, neck + 2, ...hNear, -5, 3, YEL[1]); hand(hNear);
    p.l(lean / 2 - 3, neck + 2, lean / 2 - 3, neck + 3, 2, YEL[0]);
    if (s === "scan") {
      p.b(9, -19, 4, 5, NGT[1]); p.b(12, -18, 1, 3, CYN[1]);
      p.top(() => { for (let i = 0; i < 18; i++) { const h = 2 + i * .8; p.c.globalAlpha = .34 - i * .012; p.b(14 + i, -17 - h / 2, 1, h, CYN[1]); } p.c.globalAlpha = .9; const k = f * 3; p.b(14 + k, -17 - 1 - k * .4, 1, 3 + k * .8, "#fff"); });
    }
    if (s === "throw" && f < 3) { const [x, y] = hNear; p.b(x - 2, y - 6, 5, 6, "#fff"); p.b(x - 1, y - 5, 3, 2, CYN[1]); }
    if (s === "throw" && f > 1 && f < 4) p.top(() => { p.c.globalAlpha = .8; for (let i = 0; i < 9; i++) { const a = -2.4 + i * .28; p.b(1 + 13 * cos(a), -15 + 12 * sin(a), 2, 1 + i / 4, i > 5 ? "#fff" : CYN[1]); } });
    if (s === "dash") p.top(() => { for (let i = 0; i < 5; i++) { const x = -14 - rnd(i + f * 7) * 8; p.b(x, -26 + i * 5, 7 + rnd(i) * 6, 1, i % 2 ? CYN[1] : "#fff"); } });
    if (s === "win" && f > 1 && f < 6) p.top(() => [[-11, -26], [12, -22], [9, -38]].forEach(([x, y], i) => p.s(x + f % 2, y - i, ".#./###/.#.", i ? CYN[1] : YEL[0])));
  },
};

S.hoot = {
  w: 16, h: 16, st: { fly: [6, 12], talk: [6, 10], glitch: [6, 12] },
  draw(p, s, f) {
    const bad = s === "glitch", up = [0, 1, 2, 2, 1, 0][f], body = bad ? RED : CYN, sh = bad ? (f % 3 - 1) * 2 : 0, wing = [-4, -1, 3, 4, 2, -2][f];
    for (const k of [-1, 1]) p.q([[k * 6, -10 - up], [k * 13, -9 - up + wing - 2], [k * 11, -6 - up + wing], [k * 6, -5 - up]], body[2]);
    p.q([[-7, -16 - up], [-3, -14 - up], [-7, -11 - up]], body[2]); p.q([[7, -16 - up], [3, -14 - up], [7, -11 - up]], body[2]);
    p.ball(0, -8 - up, 7, 7, body);
    p.b(-4, -4 - up, 8, 2, WHT[1]); p.b(-3, -2 - up, 6, 1, WHT[2]);
    for (const k of [-1, 1]) { p.e(k * 3.5 + sh / 2, -9 - up, 3.5, 3.5, "#fff"); p.e(k * 3.5 + sh / 2, -9 - up, 2.5, 2.5, INK); p.b(k * 3.5 - 1 + sh, -10 - up, 2, 2, bad ? RED[1] : YEL[1]); }
    p.q([[-2, -7 - up], [2, -7 - up], [0, -3 - up + (s === "talk" && f % 2 ? 2 : 0)]], ORG[1]);
    p.b(0, -18 - up, 1, 3, WHT[2]); p.b(-1, -19 - up, 2, 2, bad ? RED[1] : f % 3 ? GRN[1] : "#fff");
    p.top(() => {
      p.c.globalAlpha = .7; p.b(-2, 0 - up, 4, 1, YEL[1]); p.b(-1, 1 - up + f % 2, 2, 1, YEL[0]);
      if (bad) { p.c.globalAlpha = 1; p.b(-11 + f, -13 + f, 8, 1, CYN[1]); p.b(3 - f, -6 - f, 9, 1, RED[1]); p.t("?", 9, -19 + f % 2, RED[1]); }
      if (s === "talk") { p.c.globalAlpha = 1; for (let i = 0; i <= f % 3; i++) p.b(9 + i * 3, -16 - i * 2, 2, 2, "#fff"); }
    });
  },
};

// Classmates: [hair, hair dark, skin ramp, top ramp, trousers, hair style]
const KIDS = { student1: ["#ff7a3d", "#b8452c", ["#ffd9bb", "#f2b48c", "#c27c62"], BLU, "#2a2c5e", "buns"], student2: ["#2d2347", "#1b142e", ["#a8714f", "#85533c", "#59342e"], PNK, "#40386e", "afro"], student3: ["#7adfc6", "#3b9c98", ["#f3cfa4", "#d9a577", "#a56f54"], VIO, "#23284f", "long"] };
for (const [name, [hair, hairD, skin, top, legs, style]] of Object.entries(KIDS)) S[name] = {
  w: 20, h: 30, st: { worried: [6, 9], happy: [8, 11] },
  draw(p, s, f) {
    const glad = s === "happy", up = glad ? [0, 1, 4, 5, 5, 4, 1, 0][f] : 0, dx = glad ? 0 : f % 2, hy = -21 - up;
    if (style === "long") p.b(-8 + dx, hy - 3, 16, 14, hairD);
    for (const k of [-1, 1]) { p.l(k * 3, -8 - up, k * 3 + (glad && up > 2 ? k * 2 : 0), -2 - up, 3, legs); p.b(k * 3 - 2 + (glad && up > 2 ? k * 2 : 0), -2 - up, 5, 2, "#fff"); }
    p.q([[-5, -15 - up], [5, -15 - up], [6, -6 - up], [-6, -6 - up]], top[1]); p.b(-6, -8 - up, 12, 2, top[2]); p.b(-1, -14 - up, 2, 5, top[0]);
    if (style === "afro") p.ball(dx, hy - 2, 10, 8.5, ["#4a3b70", hair, hairD]);
    if (style === "buns") for (const k of [-1, 1]) p.ball(k * 6 + dx, hy - 8, 3.5, 3.5, ["#ffa26b", hair, hairD]);
    p.e(dx, hy, 7, 6.5, hair); p.e(dx, hy + 1, 6, 5.5, skin[1]);
    p.q([[-7 + dx, hy - 3], [-4 + dx, hy - 7], [4 + dx, hy - 7], [7 + dx, hy - 2], [3 + dx, hy - 3], [0 + dx, hy - 1], [-3 + dx, hy - 3], [-7 + dx, hy + 1]], hair);
    if (glad) { for (const k of [-4, 2]) p.s(k + dx, hy, ".#./#.#", INK); p.b(-2, hy + 3, 4, 2, "#8a2340"); p.b(-2, hy + 3, 4, 1, "#fff"); }
    else { for (const k of [-4, 2]) { p.b(k + dx, hy, 2, 3, INK); p.b(k + dx, hy, 1, 1, "#fff"); } p.s(-2 + dx, hy + 4, ".##./#..#", "#7a2233"); }
    for (const k of [-1, 1]) { const at = glad ? [k * 11, -25 - up + (f % 2)] : [k * 8 + dx, hy + 4]; p.limb(k * 6, -12 - up, ...at, 0, 3, top[k < 0 ? 0 : 2]); p.b(at[0] - 1, at[1] - 2, 3, 3, skin[0]); }
    if (!glad) p.top(() => { p.b(9, hy - 5 + f, 2, 3, CYN[1]); p.b(-11, hy - 2 + (f + 3) % 6, 2, 2, CYN[1]); if (f < 3) p.t("!", 10, hy - 12, RED[1]); });
  },
};
const dizzy = (p, f, y) => p.top(() => { for (let i = 0; i < 3; i++) { const a = i / 3 * TAU + f * TAU / 18; p.s(cos(a) * 10 - 1, y + sin(a) * 3, ".#./###/.#.", sin(a) > 0 ? YEL[1] : YEL[2]); } });
const xEye = (p, x, y, col = INK) => p.s(x, y, "#.#/.#./#.#", col);
const feet = (p, f, n, col, y = -2, gap = 5) => [0, n / 2].forEach((o, i) => { const [x, dy] = walk(f + o, n, 3.5, 3); p.l((i * 2 - 1) * gap * .6, y - 4, (i * 2 - 1) * gap * .6 + x, dy - 2, 2, INK); p.b((i * 2 - 1) * gap * .6 + x - 2, dy - 2, 5, 2, col); });
const MOVES = { move: [8, 12], attack: [4, 12], stunned: [6, 9], hidden: [8, 6] };

const M = {
  // A panicking alarm clock.
  rush(p, s, f) {
    const hit = s === "stunned", go = s === "attack", sh = go ? f % 2 * 2 - 1 : 0, lean = go ? 4 : 0, y = -15 - (hit ? -3 : [0, 1, 1, 0][f % 4]);
    if (!hit) feet(p, go ? f * 2 : f, 8, YEL[2]); else { p.b(-8, -2, 5, 2, YEL[2]); p.b(4, -2, 5, 2, YEL[2]); }
    for (const k of [-1, 1]) { p.ball(k * 6 + sh + lean, y - 9, 4.5, 3.5, YEL); p.l(k * 4 + lean, y - 7, k * 3 + lean, y - 4, 2, YEL[2]); }
    if (!hit) p.b(sh * 3 - 1 + lean, y - 13, 3, 4, WHT[1]);
    p.ball(lean / 2, y, 10, 9.5, go ? RED : ORG); p.e(lean / 2 + 1, y, 7.5, 7, go ? "#ffe0d0" : "#fff");
    for (const a of [0, 1, 2, 3]) p.b(lean / 2 + 1 + cos(a * PI / 2) * 6 - .5, y + sin(a * PI / 2) * 6 - .5, 1, 1, RED[2]);
    const ex = lean / 2;
    if (hit) { xEye(p, ex - 3, y - 4); xEye(p, ex + 3, y - 4); p.b(ex - 1, y + 2, 5, 1, INK); dizzy(p, f, y - 14); }
    else {
      for (const k of [-2, 4]) { p.e(ex + k + .5, y - 1.5, 2.5, 3, INK); p.b(ex + k + (go ? 1 : 0), y - 3, 2, 2, go ? RED[1] : "#fff"); }
      if (go) { p.l(ex - 4, y - 6, ex, y - 4, 1, RED[2]); p.l(ex + 7, y - 6, ex + 3, y - 4, 1, RED[2]); }
      p.b(ex - 1, y + 3, 5, go ? 3 : 2, INK); p.b(ex - 1, y + 3, 5, 1, "#fff");
    }
    if (go) p.top(() => { for (let i = 0; i < 4; i++) p.b(-18 - rnd(i + f * 3) * 5, -20 + i * 5, 8, 1, i % 2 ? YEL[1] : "#fff"); p.e(-11 - f, -3, 3, 2, "#ffffff66"); });
  },
  // A furious face on fire. Calm, it turns soft and blue.
  rage(p, s, f) {
    const calm = s === "stunned", go = s === "attack", y = -10 - [0, 1, 1, 0][f % 4], r = go ? 11 : 10, skin = calm ? BLU : RED;
    if (!calm) for (const [x, h, k] of [[-7, 8, 0], [-2, 12, 2], [4, 10, 1], [8, 6, 3]]) { const up = h + [0, 3, 1, 2][(f + k) % 4] + (go ? 4 : 0); p.q([[x - 4, y - 5], [x + 4, y - 5], [x + 1 + (f + k) % 3 - 1, y - 7 - up]], ORG[1]); p.q([[x - 2, y - 5], [x + 2, y - 5], [x, y - 6 - up * .5]], YEL[1]); }
    for (const k of [-5, 5]) p.b(k - 2, -2, 5, 2, skin[2]);
    p.ball(0, y, r, 9, skin);
    if (calm) { p.s(-6, y - 2, "#..#/.##.", INK); p.s(3, y - 2, "#..#/.##.", INK); p.s(-2, y + 3, "#...#/.###.", INK); p.b(-8, y + 1, 2, 1, PNK[0]); p.b(7, y + 1, 2, 1, PNK[0]); p.top(() => { p.c.globalAlpha = .7; p.b(-1 + f % 2, y - 13 - f, 2, 2, "#fff"); p.b(3 - f % 2, y - 11 - f, 1, 2, "#fff"); }); return; }
    for (const k of [-1, 1]) { p.e(k * 4 + 1, y - 1, 3, 2.5, "#fff"); p.b(k * 4 + 1, y - 1, 2, 2, INK); p.l(k * 8 + 1, y - 6, k * 2 + 1, y - 3, 2, INK); }
    const m = go ? 6 : 3 + f % 2; p.b(-5, y + 3, 12, m, "#4a0620"); p.s(-5, y + 3, "##.##.##.##", "#fff"); if (go) p.b(-2, y + 6, 6, 2, PNK[1]);
    if (go) p.top(() => { for (const a of [-.5, 0, .5]) p.b(14 + f * 2 + cos(a) * 2, y + sin(a) * 14, 4, 1, YEL[1]); p.s(-11, y - 11, "#.#/.../#.#", "#fff"); });
  },
  // A masked expert. Scanned ("stunned"), it turns out to be a sock puppet.
  expert(p, s, f) {
    const go = s === "attack", hit = s === "stunned", mask = !hit, up = [0, 0, 1, 1][f % 4], hx = go ? 3 : hit ? -2 : 0, hy = -19 - up + (hit ? 3 : 0);
    feet(p, hit || go ? 0 : f, 8, "#6b3f2a", -1);
    p.q([[-5, -15 - up], [5, -15 - up], [9, -2], [-9, -2]], WHT[1]); p.q([[-5, -15 - up], [-2, -15 - up], [-5, -2], [-9, -2]], WHT[2]); p.b(0, -14 - up, 1, 12, WHT[2]); p.q([[-2, -15 - up], [4, -15 - up], [1, -9 - up]], PNK[1]); p.b(4, -9, 3, 2, CYN[1]);
    if (mask) {
      p.ball(0, hy, 7, 7.5, YEL); p.b(-4, hy - 2, 3, 2, INK); p.b(2, hy - 2, 3, 2, INK); p.t("?", -1, hy + 1, YEL[2]);
      p.q([[-9, hy - 7], [0, hy - 11], [10, hy - 7], [0, hy - 4]], NGT[1]); p.b(8, hy - 7, 1, 5, PNK[1]);
      p.top(() => { const k = f * 4 % 24; if (k < 14) for (let i = 0; i < 6; i++) p.b(k - 7 + (i > 2 ? 1 : 0), hy - 4 + i, 1, 1, "#fff"); p.t(["PHD", "DR.", "PHD", "DR."][f >> 1], 10, hy - 6 - f % 2, YEL[1]); });
    } else {
      const sock = ["#fff6e0", "#f2dcb8", "#b98f7c"];
      p.b(hx - 4, hy + 2, 8, 7, sock[1]); p.b(hx - 4, hy + 3, 8, 1, PNK[1]); p.b(hx - 4, hy + 6, 8, 1, PNK[1]);
      p.ball(hx + 1, hy - 2, 8, 5.5, sock); const open = f % 4 > 1 ? 3 : 1; p.b(hx + 1, hy - 1, 9, open, "#5a1238"); p.b(hx + 2, hy - 1 + open, 7, 2, sock[2]); p.q([[hx + 5, hy - 7], [hx + 9, hy - 4], [hx + 10, hy - 1], [hx + 6, hy - 1]], PNK[1]); p.b(hx - 5, hy - 3, 2, 3, PNK[1]); p.l(hx - 2, hy - 8, hx - 4, hy - 11, 1, ORG[1]); p.l(hx, hy - 8, hx + 1, hy - 12, 1, ORG[1]);
      dizzy(p, f, hy - 11); for (const k of [-2, 4]) { p.e(hx + k, hy - 4, 2.5, 2.5, k > 0 ? BLU[2] : INK); p.b(hx + k - 1, hy - 5, 1, 1, "#fff"); p.b(hx + k, hy - 4, 1, 1, "#fff"); } // odd buttons for eyes
    }
    if (go) { p.l(5, -12, 12, -14, 3, WHT[1]); p.b(12, -15, 4, 2, SKIN[0]); p.top(() => { for (let i = 0; i < 3; i++) p.b(17 + i * 3 + f, -17 + i * 3 - f, 4, 3, "#fff"); }); }
  },
  // A parrot that repeats. The clone ("hidden") has no crown and flickers.
  crowd(p, s, f) {
    const clone = s === "hidden", go = s === "attack", hit = s === "stunned", up = hit ? 0 : 2 + [0, 1, 3, 4, 4, 3, 1, 0][f % 8] * .6, w = hit ? 4 : [-9, -5, 1, 5, 5, 1, -5, -9][f % 8], body = clone ? ["#b3b7ff", "#7c7fe0", "#42439a"] : VIO;
    p.q([[-5, -8 - up], [-15, -2 - up], [-13, -5 - up], [-15, -7 - up], [-6, -13 - up]], PNK[clone ? 2 : 1]);
    p.q([[-1, -14 - up], [-9, -13 - up + w], [-13, -9 - up + w], [-3, -7 - up]], body[2]);
    p.ball(0, -10 - up, 8, 8, body); p.e(2, -7 - up, 4.5, 4.5, clone ? "#a7c9d8" : CYN[1]);
    p.ball(4, -18 - up, 6.5, 6, body);
    const gape = go ? 4 : f % 4 > 1 ? 2 : 0; p.q([[8, -21 - up], [14, -18 - up], [13, -14 - up], [11, -16 - up], [8, -16 - up]], YEL[1]); p.q([[8, -16 - up + gape / 2], [12, -15 - up + gape], [8, -13 - up + gape / 2]], YEL[2]);
    if (hit) { xEye(p, 3, -21 - up); dizzy(p, f, -27); } else { p.e(5, -19 - up, 3, 3, "#fff"); p.b(5, -20 - up, 2, 2, INK); if (go) p.l(2, -23 - up, 7, -21 - up, 1, INK); }
    for (const k of [-2, 2]) p.b(k, -2 - up, 2, 2, YEL[2]);
    p.q([[-3, -10 - up], [3, -12 - up], [-4, -11 - up + w * .7], [-10, -6 - up + w]], body[1]); p.l(-3, -10 - up, -9, -7 - up + w, 1, body[0]);
    if (!clone) p.s(0, -29 - up, "#..#..#/##.#.##/#######", YEL[1]); else { p.b(1, -26 - up, 2, 3, body[2]); p.b(4, -27 - up, 2, 4, body[2]); }
    if (clone && f % 4 === 0) p.top(() => { p.c.globalAlpha = .5; p.b(-10, -18 + f, 22, 1, CYN[1]); });
    if (go) p.top(() => { for (let i = 0; i < 3; i++) { p.c.globalAlpha = 1 - i * .25; const r = 3 + i * 3 + f; p.b(15 + i * 4, -17 - up - r / 2, 1, r, "#fff"); } });
  },
  // An old holiday photo with a fresh sticker on it.
  recycled(p, s, f) {
    const go = s === "attack", hit = s === "stunned", gone = s === "hidden", up = [0, 1, 1, 0][f % 4], tilt = hit ? 3 : go ? -2 : [0, 1, 0, -1][f >> 1 & 3], y = -24 - up;
    if (gone) { for (let i = 0; i < 20; i++) { const a = (i + f / 2) / 20 * TAU; if (i % 4) p.b(cos(a) * 10 - 1, -13 + sin(a) * 10, 2, 2, i % 4 === 1 ? YEL[1] : ORG[2]); } p.b(-5, -19, 10, 12, "#5a3f35"); p.b(-3, -17, 6, 7, ORG[2]); return; }
    feet(p, hit || go ? 0 : f, 8, ORG[2], -1);
    p.q([[-10 + tilt, y], [10 + tilt, y], [10 - tilt, y + 21], [-10 - tilt, y + 21]], PAP[1]); p.q([[-10 + tilt, y], [-8 + tilt, y], [-8 - tilt, y + 21], [-10 - tilt, y + 21]], PAP[0]); p.b(-9 - tilt, y + 19, 19, 2, PAP[2]);
    p.b(-7 + tilt / 2, y + 2, 15, 13, "#c98b4e"); p.b(-7 + tilt / 2, y + 2, 15, 5, "#e8bb74"); p.b(-7 + tilt / 2, y + 11, 15, 4, "#7a4a36"); p.e(5 + tilt / 2, y + 5, 2, 2, "#fff0c0");
    const ex = tilt / 2;
    if (hit) { xEye(p, -4 + ex, y + 6); xEye(p, 3 + ex, y + 6); dizzy(p, f, y - 5); } else for (const k of [-3, 4]) { p.e(k + ex, y + 8, 2.5, 3, "#fff"); p.b(k + ex, y + 7, 2, 3, INK); }
    p.b(-1 + ex, y + 12, go ? 5 : 3, go ? 3 : 1, INK);
    p.q([[1, y + 15], [13, y + 13], [13, y + 20], [1, y + 22]], RED[1]); p.t("NEW", 2, y + 15, "#fff");
    p.b(-12 + tilt, y - 2, 7, 3, "#9ff5ee"); // tape
    if (go) p.top(() => { p.c.globalAlpha = .9 - f * .2; p.e(13, y + 2, 4 + f * 2, 4 + f * 2, "#fff"); p.c.globalAlpha = 1; p.b(5, y + 2, 17, 1, YEL[0]); p.b(13, y - 7, 1, 18, YEL[0]); });
  },
  // Disguise: a sweet kitten with one leg and one tail too many. Scanned: melted, too many eyes and fingers.
  "ai-image"(p, s, f) {
    const up = [0, 0, 1, 1][f % 4];
    if (s === "hidden") {
      const fur = ["#ffe6c4", "#ffbf7d", "#c97b50"];
      for (const k of [0, 1]) p.limb(-7, -6, -14 + k * 2 + (f % 4 > 1 ? 1 : 0), -15 - k * 5 + up, -9, 2, fur[2 - k]);
      for (let i = 0; i < 5; i++) p.b(-8 + i * 4, -4, 3, 4, i % 2 ? fur[2] : fur[1]);
      p.ball(-1, -7 - up * .5, 9, 5, fur); p.b(-5, -11 - up, 2, 4, fur[2]); p.b(-1, -11 - up, 2, 4, fur[2]);
      p.q([[0, -22 - up], [5, -18 - up], [0, -13 - up]], fur[1]); p.q([[13, -22 - up], [8, -18 - up], [13, -13 - up]], fur[1]);
      p.ball(6.5, -13 - up, 8, 6.5, fur);
      for (const k of [3, 9]) { p.e(k + .5, -13 - up, 2, 2.5, f === 6 ? fur[2] : INK); if (f !== 6) p.b(k, -15 - up, 1, 1, "#fff"); }
      p.b(6, -11 - up, 2, 1, PNK[1]); p.b(2, -10 - up, 2, 1, PNK[0]); p.b(11, -10 - up, 2, 1, PNK[0]);
      return;
    }
    const go = s === "attack", hit = s === "stunned", wob = sin(f / 4 * PI) * 1.5, skin = ["#ffd0ea", "#f58ad0", "#8c3fa8"];
    p.q([[-10, 0], [-9 + wob, -12], [-5, -21 - up], [4, -22 - up], [9 + wob, -13], [11, 0], [7, -2], [4, 0], [0, -2], [-4, 0], [-7, -2]], skin[1]);
    p.q([[-10, 0], [-9 + wob, -12], [-5, -21 - up], [-3, -20 - up], [-6 + wob, -11], [-7, -2]], CYN[1]); p.q([[5, -3], [9 + wob, -13], [11, 0], [7, -2]], skin[2]);
    for (const [x, y, r] of [[-3, -16, 3], [4, -17, 2.5], [1, -11, 2], [7, -11, 1.5]]) if (hit) xEye(p, x - 1, y - 1); else { p.e(x, y - up, r, r, "#fff"); p.b(x, y - up - 1, r > 2 ? 2 : 1, 2, INK); }
    p.l(-2, -7, 6, -6 + wob, 1, "#5a1238"); p.s(-1, -6, "#.#.#", "#fff");
    // six-fingered hand
    const hx = go ? 14 : 12, hy = go ? -14 - f : -9; p.l(8, -9, hx, hy, 3, skin[1]); for (let i = 0; i < 6; i++) { const a = -1.7 + i * .55; p.l(hx, hy, hx + cos(a) * 5, hy + sin(a) * 5, 1, i % 2 ? skin[0] : skin[1]); }
    if (hit) dizzy(p, f, -27); else p.top(() => { p.b(-12 + f, -20 + f * 2 % 14, 3, 2, CYN[1]); p.b(8 - f, -24 + f, 2, 2, YEL[1]); });
  },
  // A smooth-talking chat bubble that rolls out endless paper.
  "ai-text"(p, s, f) {
    const go = s === "attack", hit = s === "stunned", ghost = s === "hidden", up = 3 + [0, 1, 1, 2, 2, 1, 1, 0][f % 8], y = -24 - up + (hit ? 4 : 0);
    for (let i = 0; i < 9; i++) { const x = -5 - i * 1.6, wy = y + 16 + sin(i * .9 + f * .8) * 1.5 + i * .4; p.b(x - 2, wy, 3, 5, i % 2 ? "#fff" : WHT[1]); if (i % 3 === 1) p.b(x - 1, wy + 2, 1, 1, VIO[2]); }
    p.q([[3, y + 16], [10, y + 16], [12, y + 23]], VIO[2]);
    p.q([[-9, y], [10, y], [13, y + 3], [13, y + 14], [10, y + 17], [-9, y + 17], [-12, y + 14], [-12, y + 3]], VIO[1]);
    p.b(-9, y + 1, 19, 1, VIO[0]); p.b(-9, y + 15, 20, 2, VIO[2]);
    if (ghost) { for (let i = 0; i < 3; i++) p.b(-5 + i * 5, y + 7 - (f % 4 === i ? 2 : 0), 3, 3, "#fff"); return; }
    if (hit) { xEye(p, -5, y + 4, "#fff"); xEye(p, 3, y + 4, "#fff"); p.t("...", -5, y + 8, "#fff"); dizzy(p, f, y - 6); }
    else {
      for (const k of [-4, 5]) { p.b(k - 2, y + 4, 5, 4, "#fff"); p.b(k, y + 5, 2, 3, INK); p.b(k - 2, y + 4, 5, 1, VIO[2]); }
      p.l(-4, y + 11, 6, y + 12, 2, "#fff"); p.b(7, y + 10, 1, 2, "#fff"); if (go) { p.b(-3, y + 11, 10, 4, "#3a1458"); p.s(-3, y + 11, "##.##.##.#", "#fff"); }
    }
    p.q([[-5, y + 17], [-5, y + 23], [0, y + 20]], PNK[1]); p.q([[5, y + 17], [5, y + 23], [0, y + 20]], PNK[1]); p.b(-1, y + 19, 2, 2, PNK[0]);
    if (go) p.top(() => ["1", "2", "3"].forEach((n, i) => { p.b(15 + i * 6 + f, y + 4 + i * 3, 5, 7, "#fff"); p.t(n, 16 + i * 6 + f, y + 5 + i * 3, VIO[2]); }));
  },
  // A burnt-out light bulb that believes nothing.
  cynic(p, s, f) {
    const go = s === "attack", hit = s === "stunned", dark = s === "hidden", up = [0, 0, 1, 1][f % 4], y = -17 - up, glass = hit ? YEL : ["#8e88b8", "#5c5688", "#373159"];
    if (dark) { if (f !== 6) for (const k of [-5, 3]) { p.b(k, y, 4, 2, YEL[1]); p.b(k + 2, y, 1, 2, INK); } else p.b(-5, y + 1, 12, 1, "#15112a"); return; }
    p.q([[-6, -8], [6, -8], [9, 0], [5, -2], [2, 0], [-2, -2], [-5, 0], [-9, 0]], NGT[2]); p.q([[-1, -8], [3, -8], [4, -1], [2, 0]], NGT[1]);
    p.b(-4, -11 - up, 9, 4, WHT[2]); p.b(-4, -10 - up, 9, 1, NGT[1]); p.b(-4, -8 - up, 9, 1, NGT[1]);
    p.ball(0, y, 9, 8, glass); p.b(-4, y + 7, 9, 2, glass[2]);
    p.s(-3, y + 3, "..##../.#..#./#....#", hit ? ORG[2] : INK);
    if (hit) { for (const k of [-4, 3]) p.e(k, y - 1, 2, 2.5, INK); p.top(() => { for (let i = 0; i < 8; i++) { const a = i / 8 * TAU; p.b(cos(a) * (13 + f % 2), y + sin(a) * (12 + f % 2), 2, 2, YEL[1]); } }); return; }
    for (const k of [-4, 4]) { p.b(k - 2, y - 1, 5, 3, YEL[0]); p.b(k + 1, y, 1, 2, INK); p.b(k - 3, y - 2, 7, 2, glass[2]); }
    // arm with a pull cord
    const pull = go ? [0, 3, 6, 4][f] : 0; p.l(5, -8, 11, -12 + pull, 2, NGT[0]); p.b(10, -14 + pull, 3, 3, WHT[1]); p.l(11, -30 + pull, 11, -14 + pull, 1, PAP[2]);
    if (go) p.top(() => { p.c.globalAlpha = .55; p.e(0, y, 14 + f * 3, 13 + f * 3, "#05030f"); p.c.globalAlpha = 1; for (const k of [-4, 4]) p.b(k - 2, y, 5, 2, YEL[1]); });
  },
};
for (const [name, draw] of Object.entries(M)) S[name] = { w: 24, h: 24, st: MOVES, melt: 1, draw };
const BOSS = { idle: [8, 8], talk: [6, 10], attack: [6, 12], stunned: [6, 8], beaten: [4, 5] };

// A newspaper page that screams its own headline.
S["boss-horns"] = {
  w: 96, h: 96, st: BOSS,
  draw(p, s, f) {
    const go = s === "attack", hit = s === "stunned", lost = s === "beaten", yell = s === "talk";
    const up = lost ? -20 : hit ? -3 : [0, 1, 2, 2, 2, 1, 0, 0][f] + (go ? 3 : 0), sway = lost ? 3 : hit ? (f % 2) * 2 - 1 : go ? (f % 2) * 2 : [0, 0, 1, 1, 1, 0, 0, 0][f];
    const top = -74 - up, x0 = -31 + sway, x1 = 31 + sway;
    // legs and shoes
    for (const k of [-1, 1]) { p.l(k * 13, -16, k * 15, -5, 5, NGT[1]); p.b(k * 15 - 6 + k * 2, -5, 13, 5, RED[2]); p.b(k * 15 - 6 + k * 2, -5, 13, 2, RED[1]); }
    // horns
    for (const k of [-1, 1]) for (let i = 0; i < 22; i++) {
      const u = i / 21, x = k * (20 + 19 * sin(u * 2.3)) + sway, y = top + 9 - u * 29 + (lost ? u * u * 34 : 0), r = 7.5 * (1 - u) + 1;
      p.e(x, y, r, r, i % 5 === 4 ? "#a6553d" : u > .72 ? RED[1] : "#f2c98a"); if (i % 5 !== 4) p.e(x - r * .35, y - r * .3, r * .4, r * .4, u > .72 ? RED[0] : "#fff0cf");
    }
    // back page, then front page with a torn lower edge
    p.q([[x0 + 5, top - 4], [x1 + 6, top + 1], [x1 + 5, -14], [x0 + 8, -14]], "#8d7a70");
    if (!lost) for (let i = 0; i < 5; i++) p.b(x1 + 1, top + 10 + i * 11, 3, 1, "#5c4a50");
    const page = [[x0, top], [x1, top - 2]]; for (let i = 0; i <= 10; i++) page.push([31 - i * 6.2, -10 - (i % 2) * 5]);
    p.q(page, PAP[1]); p.q([[x0, top], [x0 + 4, top], [-27, -13], [-31, -10]], PAP[0]); p.q([[x1 - 4, top], [x1, top - 2], [31, -11], [26, -15]], PAP[2]);
    p.t("DAILY SCREAM", sway - 25, top + 2, "#5c4a50"); p.b(x0 + 5, top + 8, 52, 1, "#5c4a50");
    p.t("HORNS!", sway - 24 + (go ? f % 2 : 0), top + 10, INK, 2);
    // eyes are two printed photos
    const ey = top + 27;
    for (const k of [-1, 1]) {
      const ex = k * 15 + sway; p.b(ex - 11, ey, 22, 14, "#3a2d3d"); for (let i = 0; i < 20; i++) p.b(ex - 10 + i * 4 % 20, ey + 1 + floor(i / 5) * 3 + i % 2, 1, 1, "#6b5965");
      if (hit || lost) { p.l(ex - 4, ey + 3, ex + 4, ey + 10, 2, PAP[0]); p.l(ex + 4, ey + 3, ex - 4, ey + 10, 2, PAP[0]); }
      else { p.e(ex, ey + 7, 7, 5.5, go ? YEL[1] : "#fff"); p.e(ex + 2, ey + 7, 3, 4, RED[1]); p.b(ex + 1, ey + 5, 2, 4, INK); p.q([[ex - k * 12, ey - 2], [ex + k * 12, ey - 5], [ex + k * 12, ey - 1], [ex - k * 12, ey + 5]], INK); }
    }
    // columns of print and the mouth
    const my = top + 43, mh = lost ? 5 : hit ? 8 : go ? 23 : yell ? [8, 17, 12, 19, 10, 15][f] : 10 + [0, 0, 1, 2, 2, 1, 0, 0][f], mw = go ? 21 : 18;
    if (!lost) for (let i = 0; i < 6; i++) for (const k of [-29, 21]) p.b(k + sway / 2, my + i * 3, 8 - (i * 3) % 4, 1, "#9c8a80");
    if (!lost) {
    p.q([[-mw, my], [mw, my], [mw - 3, my + mh], [-mw + 3, my + mh]], "#3a0618"); if (mh > 9) p.e(1, my + mh - 3, mw * .6, 4, PNK[1]);
    for (let i = 0; i < mw / 3 - 1; i++) { p.q([[-mw + i * 6 + 1, my], [-mw + i * 6 + 6, my], [-mw + i * 6 + 3.5, my + 5]], "#fff"); if (mh > 9) p.q([[-mw + i * 6 + 4, my + mh], [-mw + i * 6 + 9, my + mh], [-mw + i * 6 + 6.5, my + mh - 4]], "#fff"); }
    }
    // arms: rolled-up papers
    for (const k of [-1, 1]) {
      const hx = k * (go ? 46 : 42), hy = lost ? -10 : hit ? -22 : go ? -70 + f % 2 * 3 : -34 + [0, 1, 2, 3, 3, 2, 1, 0][f] * k;
      p.l(k * 31, -44 - min(up, 3), hx, hy, 6, PAP[2]); p.l(k * 31, -45 - min(up, 3), hx, hy - 1, 3, PAP[0]); p.ball(hx, hy, 5.5, 5.5, RED);
    }
    if (go) p.top(() => { for (let i = 0; i < 3; i++) { p.c.globalAlpha = .8 - i * .2; for (let a = -8; a <= 8; a++) p.b(cos(a / 10) * (40 + i * 7 + f * 2) - 6, my + 12 + sin(a / 10) * (30 + i * 6), 2, 2, i % 2 ? YEL[1] : RED[1]); } });
    if (hit) dizzyBig(p, f, top - 8);
    if (lost) p.top(() => p.t("OOPS", -15, -70 - f % 2, YEL[1], 2));
  },
};
const dizzyBig = (p, f, y) => p.top(() => { for (let i = 0; i < 5; i++) { const a = i / 5 * TAU + f * TAU / 30; p.s(cos(a) * 24 - 2, y + sin(a) * 5, "..#../.###./#####/.###./..#..", sin(a) > 0 ? YEL[1] : YEL[2]); } });

// A professor who happens to be a goldfish. The bowl walks.
S["boss-goldfish"] = {
  w: 96, h: 96, st: BOSS,
  draw(p, s, f) {
    const go = s === "attack", hit = s === "stunned", lost = s === "beaten", yell = s === "talk";
    const up = lost ? -10 : [0, 1, 2, 2, 2, 1, 0, 0][f], cy = -55 - up, bob = [0, 1, 2, 3, 2, 1, 0, 0][f] * (hit ? 0 : 1);
    // three brass legs
    for (const [k, g] of [[-1, 0], [1, 2], [0, 4]]) { const st = lost ? k * 8 : 0; p.l(k * 14, -23 - up, k * 27 + st, -15 - up / 2, 4, ORG[2]); p.l(k * 27 + st, -15 - up / 2, k * 23 + st, -3, 4, k ? ORG[1] : ORG[2]); p.b(k * 23 + st - 5, -3, 11, 3, WHT[2]); }
    // far arm with a stopwatch
    const wx = -42, wy = hit || lost ? -22 : -42 + (f >> 1) - up; p.limb(-21, -27 - up, wx, wy + 7, 9, 3, WHT[2]);
    p.b(wx - 1, wy - 11, 4, 3, YEL[2]); p.ball(wx, wy, 8.5, 8.5, YEL); p.e(wx, wy, 6, 6, "#fff"); p.t("8", wx - 3, wy - 5, hit ? WHT[2] : RED[1], 2);
    // water and glass
    p.e(0, cy, 33, 30, "#1b5f8f"); p.b(-28, cy - 17, 56, 2, "#8ffcf0");
    p.q([[-28, cy - 16], [28, cy - 16], [33, cy], [-33, cy]], "#2389ab"); p.e(0, cy + 9, 31, 19, "#1f76a3"); p.e(0, cy + 20, 22, 8, "#e0b87a");
    for (let i = 0; i < 9; i++) p.b(-18 + i * 4.4, cy + 18 + i % 3 * 3, 3, 2, [PNK[1], "#fff", CYN[1]][i % 3]);
    p.l(-24, cy + 20, -25 + bob / 2, cy + 2, 2, GRN[2]); p.l(-21, cy + 20, -20 - bob / 2, cy + 7, 2, GRN[1]);
    // the fish
    const fx = go ? [-3, 0, 5, 7, 5, 1][f] : 1, fy = lost ? cy + 6 : cy + 1 - bob / 2, t2 = [0, 2, 4, 2, 0, -2, -3, -1][f];
    p.q([[fx - 12, fy], [fx - 25, fy - 11 + t2], [fx - 21, fy], [fx - 25, fy + 11 - t2]], ORG[2]); p.q([[fx - 12, fy], [fx - 22, fy - 7 + t2], [fx - 18, fy], [fx - 22, fy + 7 - t2]], YEL[1]);
    p.q([[fx - 8, fy - 11], [fx + 2, fy - 18], [fx + 6, fy - 10]], ORG[2]);
    p.ball(fx, fy, 17, 13, ORG); p.e(fx + 3, fy + 7, 10, 4, YEL[0]);
    for (let i = 0; i < 6; i++) p.s(fx - 12 + i % 3 * 4, fy - 3 + floor(i / 3) * 4, "#./.#/#.", ORG[2]);
    p.q([[fx - 4, fy + 4], [fx - 12, fy + 9 + t2], [fx - 2, fy + 9]], YEL[1]);
    for (const k of [0, 11]) { const ex = fx + 3 + k; p.e(ex, fy - 4, 6, 6, YEL[2]); p.e(ex, fy - 4, 5, 5, "#fff"); if (hit || lost) xEye(p, ex - 1, fy - 5); else { p.e(ex + 1, fy - 4 + (yell ? f % 2 : 0), 2.5, 3, INK); p.b(ex, fy - 6, 2, 2, "#fff"); if (go) p.l(ex - 4, fy - 9 + (k ? 3 : 0), ex + 4, fy - 9 + (k ? 0 : 3), 2, INK); } }
    const gape = go ? 8 : yell ? [2, 6, 3, 7, 2, 5][f] : 2; p.e(fx + 12, fy + 6, 4, gape / 2 + 1.5, ORG[2]); p.e(fx + 12, fy + 6, 2.5, gape / 2, "#4a0620");
    p.q([[fx + 11, fy + 1], [fx + 2, fy + 2], [fx + 1, fy + 6], [fx + 8, fy + 5]], "#fff"); p.q([[fx + 12, fy + 1], [fx + 19, fy + 2], [fx + 21, fy + 5], [fx + 14, fy + 4]], "#fff");
    // rim and shine
    for (let i = 0; i < 24; i++) { const a = 1.9 + i * .06; p.b(cos(a + 1) * 30, cy + sin(a + 1) * 27, 2, 2, "#bff7ff"); }
    p.e(21, cy - 8, 2.5, 6, "#d8fbff"); p.e(22, cy + 3, 1.5, 2, "#d8fbff");
    for (let i = 0; i < 4; i++) p.b(-14 + i * 11 + (f + i) % 2, cy + 12 - (f * 4 + i * 9) % 27, 2, 2, "#c4fbff");
    p.b(-27, cy - 29, 54, 4, "#9fe9f5"); p.b(-27, cy - 26, 54, 2, "#4aa5c4"); p.b(-25, cy - 29, 14, 1, "#fff");
    // academic hat floats on top
    const hy = cy - 34 - bob / 2 + (hit ? 4 : 0), tilt = hit ? 4 : go ? f % 2 * 2 : 0;
    p.b(-10, hy - 1, 21, 8, NGT[1]); p.q([[-24, hy - 3 + tilt], [0, hy - 10], [25, hy - 3 - tilt], [0, hy + 4]], NGT[0]); p.q([[-24, hy - 3 + tilt], [0, hy + 2], [25, hy - 3 - tilt], [0, hy + 4]], NGT[2]);
    p.l(1, hy - 3, 19, hy - 1, 1, YEL[1]); p.l(19, hy - 1, 19 + bob / 2, hy + 8, 1, YEL[1]); p.b(18 + bob / 2, hy + 7, 3, 5, YEL[1]);
    // brass base with a name plate
    p.q([[-21, -28 - up], [21, -28 - up], [25, -18 - up], [-25, -18 - up]], ORG[1]); p.b(-25, -20 - up, 50, 3, ORG[2]); p.b(-20, -28 - up, 40, 1, YEL[0]); p.b(-12, -27 - up, 25, 8, INK); p.t("PROF.", -9, -26 - up, YEL[1]);
    // near arm with a pointer
    const px = go ? [26, 30, 40, 44, 40, 32][f] : 37, py = hit || lost ? -16 : go ? [-66, -70, -44, -28, -32, -44][f] : -36 - up - (yell ? f % 2 * 4 : 0);
    p.limb(21, -27 - up, px, py, -9, 4, WHT[1]); p.ball(px, py, 4.5, 4.5, CYN); p.l(px, py, px + (hit || lost ? 5 : 8), py + (go && f > 1 ? 12 : hit || lost ? 12 : -22), 2, "#e8c48e"); if (!go) p.b(px + (hit || lost ? 4 : 7), py + (hit || lost ? 11 : -23), 3, 3, RED[1]);
    if (go) p.top(() => { for (let i = 0; i < 7; i++) { const a = -.9 - i * .2; p.e(cos(a) * (36 + f * 2), cy + 4 + sin(a) * (38 + f * 2), 2, 2, i % 2 ? "#c4fbff" : CYN[1]); } });
    if (hit) dizzyBig(p, f, cy - 43);
    if (lost) p.top(() => p.t("WHAT WAS I SAYING?", -37, cy - 52, YEL[1]));
  },
};

// A shark glued together from photos that do not belong together.
const SKINS = [["#7fb4e8", "#4276b8", "#dfeeff"], ["#c99a63", "#8a5a3e", "#f5dfb4"], ["#a6a6b8", "#62627a", "#eeeef6"], ["#69d89a", "#237a62", "#d2ffdc"], ["#93a5f2", "#4c4fb0", "#e8e6ff"]];
function sharkPart(p, i, jaw, s) {
  const [mid, dark, pale] = SKINS[i], hurt = s === "stunned" || s === "beaten";
  if (i === 0) { p.q([[-46, -58], [-37, -42], [-24, -42], [-24, -26], [-37, -34], [-50, -22], [-44, -40]], mid); p.q([[-46, -58], [-42, -46], [-40, -38], [-44, -40]], dark); p.q([[-37, -35], [-24, -30], [-24, -26]], pale); }
  if (i === 1) { p.q([[-26, -46], [-8, -54], [-8, -19], [-26, -27]], mid); p.q([[-26, -46], [-8, -54], [-8, -47], [-26, -41]], dark); p.q([[-26, -32], [-8, -27], [-8, -19], [-26, -27]], pale); for (let k = 0; k < 4; k++) p.b(-23 + k * 4, -40 + k % 2 * 4, 2, 2, dark); }
  if (i === 2) { p.q([[-10, -54], [-6, -82], [12, -56], [14, -16], [-10, -19]], mid); p.q([[-10, -54], [-6, -82], [-2, -74], [-3, -54]], dark); p.q([[-10, -27], [14, -27], [14, -16], [-10, -19]], pale); for (let k = 0; k < 3; k++) p.l(4 + k * 3, -42, 3 + k * 3, -32, 1, dark); }
  if (i === 3) { p.q([[-6, -29], [10, -29], [1, -8], [-13, -5]], mid); p.q([[-6, -29], [-1, -29], [-9, -6], [-13, -5]], dark); }
  if (i === 4) {
    p.q([[10, -60], [30, -58], [49, -44], [44, -36], [10, -36]], mid); p.q([[10, -60], [30, -58], [49, -44], [44, -45], [28, -53], [10, -54]], dark);
    p.q([[10, -37], [44, -37], [44, -33], [16, -33], [16, -20 + jaw], [42, -23 + jaw], [38, -16 + jaw], [12, -13 + jaw / 2], [10, -15]], pale);
    p.q([[16, -34], [44, -35], [41, -23 + jaw], [16, -20 + jaw]], "#5a0a24"); p.e(25, -22 + jaw, 8, 2.5, PNK[1]);
    for (let k = 0; k < 6; k++) { p.q([[17 + k * 4.6, -35], [21 + k * 4.6, -35], [19 + k * 4.6, -29]], "#fff"); if (k < 5) p.q([[18 + k * 4.6, -20 + jaw], [22 + k * 4.6, -21 + jaw], [20 + k * 4.6, -26 + jaw]], "#fff"); }
    if (hurt) { p.l(24, -52, 31, -45, 2, INK); p.l(31, -52, 24, -45, 2, INK); } else { p.e(28, -48, 6, 5.5, "#fff"); p.e(30, -48, 2.5, 3, INK); p.b(29, -50, 1, 1, "#fff"); if (s === "attack") p.q([[20, -57], [36, -50], [36, -48], [20, -53]], INK); }
  }
}
S["boss-shark"] = {
  w: 96, h: 96, st: BOSS,
  draw(p, s, f) {
    const go = s === "attack", hit = s === "stunned", lost = s === "beaten", yell = s === "talk";
    const jaw = go ? [0, 5, 10, 12, 8, 3][f] : yell ? [0, 5, 2, 7, 1, 4][f] : hit || lost ? 5 : [0, 0, 1, 1, 1, 0, 0, 0][f];
    // puddle
    p.e(0, -4, 46, 4.5, "#1d5a86"); p.e(-3, -5, 36, 2.5, "#3aa0c4");
    const loose = lost ? [[-8, 24, -.5], [2, 20, .5], [-2, 20, -.5], [-32, 8, 1.4], [8, 14, .3]] : [[-3, -4, -.13], [0, 2, .07], [1, -2, -.06], [-2, 3, .18], [1, 1, .05]];
    [0, 1, 3, 2, 4].forEach(i => {
      const layer = canvas(144, 144), q = pen(layer.getContext("2d")), [dx, dy, r] = loose[i];
      q.c.translate(72, 120); sharkPart(q, i, jaw, s);
      const part = canvas(144, 144), c = part.getContext("2d"), white = tinted(layer, "#fffaf0");
      for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) if (abs(a) + abs(b) < 4) c.drawImage(white, a, b);
      c.drawImage(layer, 0, 0);
      const wob = lost ? 0 : sin((f / (s === "idle" ? 8 : 6) + i * .22) * TAU) * (hit ? 3 : 1.5), px = [-36, -17, 2, 0, 26][i], py = [-40, -37, -38, -18, -38][i];
      p.c.save(); p.c.imageSmoothingEnabled = false;
      p.c.translate(round(px + dx + (go ? [0, -3, 2, 6, 4, 1][f] * (i + 1) / 4 : 0)), round(py + dy + wob - 6)); p.c.rotate(r); p.c.drawImage(part, -72 - px, -120 - py); p.c.restore();
    });
    // tape over the joins
    if (!lost) for (const [x, y, k] of [[-25, -48, 1], [-9, -32, -1], [12, -56, 1], [12, -25, -1]]) { p.q([[x - 7, y - 2 - k * 2], [x + 7, y - 2 + k * 2], [x + 7, y + 3 + k * 2], [x - 7, y + 3 - k * 2]], "#ffe27a"); p.b(x - 5, y, 9, 1, "#fff3bd"); }
    // splash in front
    for (let i = 0; i < 9; i++) { const h = 3 + (f + i * 3) % 4 * (go ? 3 : 1.5); p.q([[-40 + i * 9, -2], [-35 + i * 9, -4 - h], [-31 + i * 9, -2]], i % 2 ? "#8ff0ff" : "#3aa0c4"); }
    if (go) p.top(() => { for (let i = 0; i < 8; i++) p.b(-44 + i * 12, -14 - (f * 7 + i * 11) % 34, 2, 3, i % 2 ? "#8ff0ff" : "#fff"); });
    if (hit) dizzyBig(p, f, -88);
    if (lost) p.top(() => p.t("FILE NOT FOUND", -29, -80 - f % 2, YEL[1]));
  },
};
// A loud machine that prints its own scary headline.
S["boss-robots"] = {
  w: 96, h: 96, st: BOSS,
  draw(p, s, f) {
    const go = s === "attack", hit = s === "stunned", lost = s === "beaten", yell = s === "talk";
    const up = lost ? -7 : [0, 1, 1, 2, 2, 1, 1, 0][f], sh = go ? f % 2 * 2 - 1 : 0, hx = sh + (hit ? f % 2 * 2 - 1 : lost ? 5 : 0), hy = -51 - up;
    // tank tracks
    for (const k of [-1, 1]) { p.q([[k * 19 - 15, -12], [k * 19 + 15, -12], [k * 19 + 18, -6], [k * 19 + 14, 0], [k * 19 - 14, 0], [k * 19 - 18, -6]], NGT[2]); for (let i = 0; i < 3; i++) { p.e(k * 19 - 10 + i * 10, -6, 4, 4, NGT[0]); p.b(k * 19 - 11 + i * 10, -7, 2, 2, WHT[2]); } for (let i = 0; i < 5; i++) p.b(k * 19 - 13 + (i * 6 + (lost ? 0 : f)) % 28, -1, 3, 1, WHT[2]); }
    // body of the printer
    p.b(-30, -46 - up, 60, 36 + up, VIO[2]); p.b(-30, -46 - up, 60, 3, VIO[0]); p.b(-30, -43 - up, 4, 32 + up, VIO[1]); p.b(-4, -50 - up, 8, 5, NGT[0]);
    // arms
    const ay = hit || lost ? -14 : go ? -66 + f % 2 * 4 : -34 - up + (yell ? f % 2 * 3 : 0);
    p.limb(-30, -38 - up, -42, hit || lost ? -16 : go ? -60 : -24 - up, 6, 5, WHT[2]); p.ball(-42, hit || lost ? -16 : go ? -61 : -24 - up, 5, 5, RED); for (const k of [-1, 1]) p.l(-42 + k * 3, (hit || lost ? -16 : go ? -61 : -24 - up) + (go ? -5 : 5), -42 + k * 4, (hit || lost ? -16 : go ? -61 : -24 - up) + (go ? -9 : 9), 3, WHT[1]);
    p.limb(30, -38 - up, 38, ay + 3, 6, 5, WHT[1]); p.q([[36, ay - 3], [47, ay - 10], [47, ay + 10], [36, ay + 3]], RED[1]); p.b(46, ay - 10, 2, 20, RED[0]); p.b(33, ay - 3, 4, 7, YEL[1]);
    // head: an old screen with a siren
    p.b(hx - 27, hy - 34, 54, 34, VIO[1]); p.b(hx - 27, hy - 34, 54, 2, VIO[0]); p.b(hx + 22, hy - 32, 5, 32, VIO[2]); p.b(hx - 27, hy - 3, 54, 3, VIO[2]);
    for (const k of [-1, 1]) p.b(hx + k * 29 - 2, hy - 24, 4, 12, NGT[0]);
    p.b(hx - 23, hy - 30, 44, 26, lost ? "#0b1c33" : go ? "#4a0622" : "#12092e"); for (let i = 0; i < 6; i++) p.b(hx - 23, hy - 29 + i * 4 + (lost ? 0 : f % 4), 44, 1, lost ? "#12304a" : go ? "#6b0a2e" : "#23124a");
    const lit = !lost && (go || f % 4 < 2); p.b(hx - 7, hy - 36, 14, 2, NGT[0]); p.q([[hx - 5, hy - 36], [hx - 4, hy - 42], [hx + 4, hy - 42], [hx + 5, hy - 36]], lit ? RED[1] : RED[2]); p.b(hx - 3, hy - 41, 2, 4, lit ? "#fff" : RED[1]);
    const face = go ? YEL[1] : RED[1];
    if (lost) { p.t("PAPER", hx - 20, hy - 27, CYN[1], 2); p.t("JAM", hx - 12, hy - 15, CYN[1], 2); }
    else if (hit) { for (const k of [-13, 7]) { p.l(hx + k - 1, hy - 25, hx + k + 5, hy - 19, 2, CYN[1]); p.l(hx + k + 5, hy - 25, hx + k - 1, hy - 19, 2, CYN[1]); } for (let i = 0; i < 12; i++) p.b(hx - 18 + i * 3, hy - 10 + (i + f) % 3, 3, 1, CYN[1]); }
    else {
      for (const k of [-1, 1]) { p.q([[hx - 1 + k * 18, hy - 28], [hx - 1 + k * 5, hy - 22], [hx - 1 + k * 6, hy - 18], [hx - 1 + k * 17, hy - 18]], face); p.b(hx - 2 + k * 11, hy - 22, 3, 4, "#fff"); }
      for (let i = 0; i < 9; i++) { const h = go ? 8 - i % 2 * 3 : yell ? 2 + (i * 5 + f * 3) % 8 : 2 + (i + (f >> 1)) % 3; p.b(hx - 18 + i * 4, hy - 11 - h / 2, 3, h, face); }
    }
    // the headline, fresh from the printer
    const py = -41 - up + (yell ? f % 2 : 0);
    p.b(-36, py - 2, 72, 4, INK); p.q([[-34, py], [34, py], [34, py + 27], [28, py + 30], [20, py + 27], [10, py + 30], [0, py + 27], [-10, py + 30], [-20, py + 27], [-28, py + 30], [-34, py + 27]], PAP[1]); p.b(-34, py, 68, 2, PAP[2]);
    p.t("ALL JOBS", -31, py + 3, INK, 2); p.t("GONE!", -20, py + 15, RED[1], 2);
    if (lost) { p.l(-32, py + 25, 31, py + 4, 2, RED[1]); p.l(-32, py + 4, 31, py + 25, 2, RED[1]); }
    if (go) p.top(() => { for (let i = 0; i < 3; i++) { p.c.globalAlpha = .9 - i * .25; const r = 7 + i * 5 + f; for (let a = -3; a <= 3; a++) p.b(51 + i * 5 - abs(a), ay + a * r / 3, 2, 2, i % 2 ? YEL[1] : RED[1]); } });
    if (hit) dizzyBig(p, f, hy - 40);
  },
};

const bigX = (p, x, y) => { p.l(x - 3, y - 3, x + 3, y + 3, 2, INK); p.l(x + 3, y - 3, x - 3, y + 3, 2, INK); };

// A firework rocket with a clock face, always three seconds from a show that never starts.
S["boss-fireworks"] = {
  w: 96, h: 96, st: BOSS,
  draw(p, s, f) {
    const go = s === "attack", hit = s === "stunned", lost = s === "beaten", yell = s === "talk";
    const up = lost ? -5 : hit ? 0 : [0, 1, 2, 3, 3, 2, 1, 0][f] + (go ? 3 : 0), sh = go || hit ? f % 2 * 2 - 1 : 0, cy = -46 - up;
    // flame
    if (!lost && !hit) for (const [x, w, k] of [[0, 9, 0], [-8, 5, 1], [8, 5, 2]]) { const y = -13 - up, h = min(12 + up, 8 + [0, 3, 1, 4][(f + k) % 4] + (go ? 5 : 0)); p.q([[x - w, y], [x + w, y], [x + f % 2, y + h]], ORG[1]); p.q([[x - w / 2, y], [x + w / 2, y], [x, y + h * .6]], YEL[0]); }
    // fins
    for (const k of [-1, 1]) { p.q([[k * 16 + sh, -38 - up], [k * 33 + sh, -20 - up], [k * 33 + sh, -6 - up], [k * 14 + sh, -15 - up]], k < 0 ? PNK[1] : PNK[2]); p.q([[k * 27 + sh, -26 - up], [k * 33 + sh, -20 - up], [k * 33 + sh, -6 - up], [k * 27 + sh, -9 - up]], YEL[1]); }
    // far arm
    const ly = hit || lost ? -20 : go ? -72 + f % 2 * 4 : -34 - up; p.limb(-18, -56 - up, -38, ly, 7, 5, BLU[2]); p.ball(-39, ly, 5, 5, WHT);
    // paper tube with stripes
    p.b(sh - 19, -70 - up, 38, 56, BLU[1]); for (let i = 0; i < 5; i++) p.q([[sh - 19, -62 - up + i * 13], [sh + 19, -70 - up + i * 13], [sh + 19, min(-14 - up, -64 - up + i * 13)], [sh - 19, min(-14 - up, -56 - up + i * 13)]], "#3868cf");
    p.b(sh - 19, -70 - up, 3, 56, BLU[0]); p.b(sh + 13, -70 - up, 6, 56, BLU[2]); p.b(sh - 14, -14 - up, 28, 3, NGT[0]);
    for (const k of [-1, 1]) { p.b(sh + k * 19 - 6, -67 - up, 12, 4, YEL[1]); for (let i = 0; i < 4; i++) p.b(sh + k * 19 - 6 + i * 3, -63 - up, 2, 4, YEL[2]); } // epaulettes
    // nose cone worn as a captain's hat
    p.q([[sh - 20, -73 - up], [sh + (lost ? 9 : 0), -96 - up + (lost ? 6 : 0)], [sh + 20, -73 - up]], "#fff"); p.q([[sh + 4, -73 - up], [sh + (lost ? 9 : 0), -96 - up + (lost ? 6 : 0)], [sh + 20, -73 - up]], WHT[2]);
    p.b(sh - 21, -76 - up, 42, 6, "#1b2470"); p.b(sh - 21, -76 - up, 42, 1, YEL[1]); p.q([[sh - 4, -71 - up], [sh + 27, -71 - up], [sh + 24, -67 - up], [sh - 2, -68 - up]], INK); p.s(sh - 3, -83 - up, "...#.../..###../#######/.#####./.##.##.", YEL[2]);
    // clock face
    p.e(sh, cy, 19, 18, YEL[2]); p.e(sh, cy, 18, 17, YEL[1]); p.e(sh, cy, 15, 14, lost ? WHT[2] : "#fffdf2");
    for (let i = 0; i < 12; i++) p.b(sh + cos(i * PI / 6) * 13 - .5, cy + sin(i * PI / 6) * 12 - .5, i % 3 ? 1 : 2, i % 3 ? 1 : 2, RED[2]);
    for (const k of [-1, 1]) {
      const ex = sh + 1 + k * 6;
      if (hit || lost) bigX(p, ex, cy - 5); else { p.e(ex, cy - 4, 4, 4, go ? YEL[0] : "#cfe0ff"); p.b(ex, cy - 6, 2, 4, INK); p.l(ex - 4, cy - 8 - (k < 0 ? 1 : -1) * (go ? 2 : 1), ex + 4, cy - 8 + (k < 0 ? 1 : -1) * (go ? 2 : 1), 2, INK); }
      p.l(sh + 1, cy + 1, sh + 1 + k * 9, cy + (lost ? 6 : go ? -1 : k > 0 ? 3 + (f >> 1) % 2 : 3), 2, INK); // the hands are his moustache
    }
    const m = go ? 7 : yell ? [2, 5, 3, 6, 2, 4][f] : 2; p.b(sh - 4, cy + 5, 10, m, "#5a0a24"); if (m > 3) { p.b(sh - 4, cy + 5, 10, 1, "#fff"); p.b(sh - 2, cy + 3 + m, 6, 2, PNK[1]); }
    // countdown
    p.b(sh - 12, -27 - up, 25, 10, INK); p.t("0:0" + (lost || hit ? 0 : 3 - floor(f / (s === "idle" ? 8 : 6) * 3)), sh - 7, -25 - up, lost ? WHT[2] : RED[1]);
    // near arm with a sparkler
    const ry = hit || lost ? -18 : go ? -68 : -42 - up - (yell ? f % 2 * 3 : 0); p.limb(18, -56 - up, 37, ry, -7, 5, BLU[0]); p.l(38, ry, 43, ry + (hit || lost ? 12 : -15), 2, WHT[2]); p.ball(38, ry, 5, 5, WHT);
    if (!hit && !lost) p.top(() => { for (let i = 0; i < 10; i++) { const a = i / 10 * TAU + f, r = 3 + (i * 3 + f * 2) % 6 + (go ? 3 : 0); p.b(43 + cos(a) * r, ry - 16 + sin(a) * r, i % 3 ? 1 : 2, i % 3 ? 1 : 2, [YEL[0], PNK[1], CYN[1]][i % 3]); } });
    if (go) p.top(() => { for (let i = 0; i < 10; i++) { const a = PI + i / 9 * PI, r = 30 + f * 3; p.l(cos(a) * r, -66 + sin(a) * r * .9, cos(a) * (r + 4), -66 + sin(a) * (r + 4) * .9, 2, [YEL[1], PNK[1], CYN[1]][i % 3]); } });
    if (lost) p.top(() => { p.t("PFFT...", -24, -108 - f % 2, YEL[1], 2); for (let i = 0; i < 4; i++) p.e(34 + i * 2, -88 - i * 5 - f, 3, 2, "#b9b3dd99"); });
    if (hit) dizzyBig(p, f, -94);
  },
};

// A "doctor" made of forwarded chat messages. There is nobody inside the coat.
S["boss-breath"] = {
  w: 96, h: 96, st: BOSS,
  draw(p, s, f) {
    const go = s === "attack", hit = s === "stunned", lost = s === "beaten", yell = s === "talk";
    const up = lost ? -9 : [0, 1, 2, 2, 2, 1, 0, 0][f], hx = hit ? f % 2 * 2 - 1 : go ? 3 : 0, hy = -70 - up, puff = s === "idle" ? [0, 1, 2, 3, 3, 3, 2, 1][f] : 0;
    for (const k of [-1, 1]) { p.l(k * 10, -14, k * 11, -4, 6, NGT[0]); p.b(k * 11 - 6, -4, 13, 4, INK); p.b(k * 11 - 6, -4, 13, 1, WHT[2]); }
    // far arm with a phone
    const ly = hit || lost ? -18 : go ? -60 : -38 - up; p.limb(-25, -48 - up, -39, ly, 7, 7, WHT[2]); p.b(-46, ly - 13, 12, 19, INK); p.b(-45, ly - 11, 10, 14, CYN[2]); p.b(-44, ly - 10, 6, 3, "#fff"); p.b(-41, ly - 5, 5, 3, PNK[1]); p.b(-43, ly, 6, 2, "#fff"); p.ball(-38, ly + 2, 3.5, 3.5, CYN);
    // coat
    p.q([[-24, -55 - up], [24, -55 - up], [31, -10], [-31, -10]], WHT[1]); p.q([[-24, -55 - up], [-17, -55 - up], [-21, -10], [-31, -10]], "#fff"); p.q([[19, -55 - up], [24, -55 - up], [31, -10], [23, -10]], WHT[2]);
    // the messages inside
    p.b(-19, -54 - up, 38, 42 + up, NGT[2]);
    [["FWD FWD", VIO, -18], ["100% TRUE", PNK, -18], ["SEND!", CYN, -6], ["TRUST ME", VIO, -17]].forEach(([text, c, x], i) => { const y = -52 - up + i * (lost ? 8 : 10) + (f + i) % 4 * .3, w = textW(text) + 4; p.b(x, y, w, 8, c[c === CYN ? 1 : 2]); p.b(x, y, w, 1, c[0]); p.b(x + (i % 2 ? w - 3 : 0), y + 8, 3, 1, c[c === CYN ? 1 : 2]); p.t(text, x + 2, y + 2, c === CYN ? INK : "#fff"); });
    // stethoscope
    for (const k of [-1, 1]) p.l(k * 17, -57 - up, k * 23, -42 - up, 2, NGT[0]); p.l(23, -42 - up, 25, -26, 2, NGT[0]); p.ball(25, -24, 4, 4, YEL);
    // head: one big chat bubble, holding its breath
    const pink = hit || lost ? WHT[1] : ["#8ff0e6", "#a9c4f2", "#d49ae6", "#ff8ab8"][go ? 3 : puff], w = 23 + puff, top = hy - 14, low = hy + 13;
    p.q([[hx - 16, low - 3], [hx - 3, low - 1], [hx - 18, low + 8]], pink);
    p.e(hx, hy + 1, w, 15, WHT[2]); p.e(hx, hy - 1, w, 14, pink); for (const k of [-1, 1]) if (puff || go) p.e(hx + k * (w - 3), hy + 5, 5 + puff, 5 + puff / 2, pink);
    for (const k of [-1, 1]) {
      const ex = hx + 2 + k * 8;
      if (hit || lost) bigX(p, ex, hy - 1); else { p.e(ex, hy - 1, 5, 5, WHT[2]); p.e(ex, hy - 1, 4, 4, "#fff"); p.b(ex + 1, hy - 2, 2, 4, INK); if (!puff) p.b(ex - 5, hy - 5, 10, 3, pink); p.l(ex - 5, hy - 5 + (go ? k * 2 : puff ? -2 : k), ex + 5, hy - 5 - (go ? k * 2 : puff ? 2 : k), 2, INK); }
      if (puff || go) p.e(hx + k * (w - 3), hy + 6, 3 + puff / 2, 2.5, PNK[1]);
    }
    if (go) { p.e(hx + 3, hy + 7, 4, 4, INK); p.e(hx + 3, hy + 7, 2, 2, "#7a1238"); } else if (yell) { const m = [2, 6, 3, 7, 2, 5][f]; p.b(hx - 6, hy + 4, 18, m, "#5a0a24"); p.b(hx - 5, hy + 4, 16, 1, "#fff"); } else if (hit || lost) p.s(hx - 4, hy + 5, "..##..##../##..##..##", INK); else if (puff) p.b(hx + 1, hy + 8, 4, 2, "#8a2340"); else p.s(hx - 3, hy + 7, "..........#/#........##/.########..", INK);
    if (!hit && !lost && !go) for (const k of [-1, 1]) p.q([[hx + 2, hy + 4], [hx + 2 + k * 9, hy + 3], [hx + 2 + k * 6, hy + 7], [hx + 2, hy + 6]], "#4a3f7a"); // a moustache to look serious
    // head mirror
    p.b(hx - w + 7, top + 3, w * 2 - 14, 3, NGT[0]); p.ball(hx + 2, top, 6, 6, WHT); p.e(hx + 2, top, 2, 2, INK);
    // near arm
    const ry = hit || lost ? -20 : go ? -54 : -32 - up - (yell ? f % 2 * 5 : 0); p.limb(25, -48 - up, 39, ry, -7, 7, WHT[1]); p.ball(40, ry, 4.5, 4.5, CYN); p.l(41, ry - 3, 43, ry - 9, 3, CYN[1]);
    if (go) p.top(() => { for (let i = 0; i < 3; i++) { const x = hx + 25 + i * 8 + f * 2; p.c.globalAlpha = .9 - i * .2; p.b(x, hy + 4 + i * 2, 8, 2, "#fff"); p.b(x - 2, hy + 10 + i * 2, 6, 2, CYN[1]); } });
    if (s === "idle" && puff > 2) p.top(() => { p.t("!", w + 5, hy - 12, YEL[1], 2); });
    if (hit) dizzyBig(p, f, top - 7);
    if (lost) p.top(() => p.t("MESSAGE DELETED", -31, top - 18 - f % 2, YEL[1]));
  },
};
const CARDS = {
  news: [PNK, p => { p.b(-4, -15, 8, 3, INK); for (let i = 0; i < 3; i++) p.b(-4, -11 + i * 2, 8 - i % 2 * 2, 1, INK); }],
  study: [CYN, p => { p.b(-1, -15, 2, 4, INK); p.q([[-1, -12], [1, -12], [5, -5], [-5, -5]], INK); p.b(-2, -8, 4, 2, CYN[1]); }],
  report: [BLU, p => { p.b(-4, -8, 2, 3, INK); p.b(-1, -11, 2, 6, INK); p.b(2, -14, 2, 9, INK); }],
  site: [VIO, p => { p.e(0, -10, 5, 5, INK); p.e(0, -10, 4, 4, "#fff"); p.b(0, -14, 1, 8, INK); p.b(-4, -10, 8, 1, INK); }],
  photo: [GRN, p => { p.b(-5, -14, 10, 9, "#8fd4ff"); p.q([[-5, -5], [-1, -11], [2, -7], [3, -9], [5, -6], [5, -5]], GRN[2]); p.b(2, -13, 2, 2, YEL[1]); }],
  video: [ORG, p => { p.b(-5, -14, 10, 9, INK); p.s(-2, -13, "#..../###../#####/#####/###../#....", "#fff"); }],
  clue: [YEL, p => { p.e(-1, -11, 4, 4, INK); p.e(-1, -11, 2.5, 2.5, "#bff7ff"); p.l(2, -8, 5, -5, 2, INK); }],
  message: [["#f3b8ff", "#cf5cf0", "#7a2aa0"], p => { p.b(-5, -15, 10, 8, INK); p.q([[1, -7], [5, -7], [5, -3]], INK); p.s(-4, -14, "....#../....##./#######/#...##./#...#..", "#fff"); }], // forwarded again and again
  quote: [WHT, p => { for (const x of [-5, 1]) p.s(x, -14, "..##/.##./##../####/####/####", INK); p.b(-5, -6, 10, 1, WHT[2]); }],
  post: [RED, p => { p.b(-5, -14, 10, 6, INK); p.q([[-3, -8], [1, -8], [-3, -4]], INK); p.b(-3, -12, 2, 2, RED[1]); p.b(1, -12, 2, 2, RED[1]); }],
};
for (const [kind, [ramp, icon]] of Object.entries(CARDS)) S[`card-${kind}`] = {
  w: 16, h: 20, st: { idle: [16, 10] },
  draw(p, s, f) {
    const up = round(1.5 + 1.5 * sin(f / 16 * TAU)); p.c.translate(0, -up);
    p.q([[-7, -20], [7, -20], [8, -19], [8, -1], [7, 0], [-7, 0], [-8, -1], [-8, -19]], ramp[1]); p.b(-8, -2, 16, 2, ramp[2]); p.b(-7, -20, 14, 1, ramp[0]);
    p.b(-6, -17, 12, 14, "#fffdf2"); icon(p);
    p.c.globalAlpha = .6; if (f < 7) for (let i = 0; i < 14; i++) { const x = -10 + f * 3 + round(i / 3); if (x >= -6 && x < 6) p.b(x, -4 - i, 1, 1, "#ffffff"); } p.c.globalAlpha = 1;
    p.top(() => { p.c.globalAlpha = .8; const k = f % 8; p.b(-10, -18 + k, 1, 1, ramp[0]); p.b(9, -6 - k, 1, 1, ramp[0]); if (f > 11) p.s(7, -22, ".#./###/.#.", "#fff"); });
  },
};
S.heart = { w: 12, h: 12, st: { idle: [8, 8] }, draw(p, s, f) { const k = f < 2 ? 1 : 0; p.s(-6, -11, ".###..###./##########/##########/##########/.########./..######../...####.../....##....", PNK[1]); p.b(-4, -10, 2, 2, "#fff"); p.s(-3, -5, "######./.####../..##...", PNK[2]); if (k) p.top(() => { p.b(-8, -12, 1, 2, PNK[0]); p.b(6, -12, 1, 2, PNK[0]); }); } };
S.terminal = {
  w: 24, h: 32, st: { idle: [12, 6] },
  draw(p, s, f) {
    p.b(-8, -3, 17, 3, NGT[1]); p.b(-4, -11, 8, 8, NGT[0]); p.q([[-10, -13], [10, -13], [12, -9], [-12, -9]], WHT[2]); for (let i = 0; i < 6; i++) p.b(-8 + i * 3, -12, 2, 1, "#fff");
    p.b(-12, -32, 24, 19, VIO[1]); p.b(-12, -32, 24, 1, VIO[0]); p.b(-12, -15, 24, 2, VIO[2]); p.b(-10, -30, 20, 14, "#071b2b");
    const pts = [[-7, -27], [-6, -19], [0, -23], [7, -27], [6, -19]]; for (const [x, y] of pts) p.l(0, -23, x, y, 1, CYN[2]); pts.forEach(([x, y], i) => p.b(x - 1, y - 1, 2, 2, i === f % 5 ? "#fff" : i === 2 ? PNK[1] : CYN[1]));
    p.b(-10, -30 + f, 20, 1, "#1c4a5e"); p.b(8, -35, 1, 3, WHT[2]); p.b(7, -37, 3, 2, f % 4 > 1 ? GRN[1] : GRN[2]);
  },
};
S.checkpoint = {
  w: 16, h: 32, st: { idle: [8, 8] },
  draw(p, s, f) {
    p.b(-6, -3, 12, 3, NGT[0]); p.b(-4, -5, 8, 2, NGT[1]); p.b(-1, -30, 2, 26, WHT[2]); p.b(-1, -30, 1, 26, "#fff");
    const w = i => round(sin(f / 8 * TAU - i * .6) * 1.2); for (let i = 0; i < 13; i++) p.b(1 + i, -30 + w(i), 1, i > 9 ? 10 - (i - 9) * 2 : 10, i % 13 < 1 ? GRN[2] : GRN[1]); p.s(3, -27 + w(6), "......#/.....#./#...#../.#.#.../..#....", INK);
    p.e(0, -31, 2, 2, YEL[1]);
  },
};
S.gate = {
  w: 40, h: 48, st: { idle: [12, 10] },
  draw(p, s, f) {
    p.b(-20, -44, 40, 44, NGT[0]); p.b(-20, -48, 40, 6, VIO[1]); p.b(-20, -48, 40, 1, VIO[0]); p.b(-20, -44, 3, 44, VIO[2]); p.b(17, -44, 3, 44, VIO[2]); p.b(-14, -36, 28, 36, "#0e2a4a");
    for (let i = 5; i > 0; i--) { const k = ((i + f / 6) % 5) / 5; p.c.globalAlpha = .75; p.e(0, -18, 14 * k, 18 * k, i % 2 ? CYN[2] : CYN[1]); } p.c.globalAlpha = 1; p.e(0, -18, 4 + f % 2, 6 + f % 2, "#fff");
    for (let i = 0; i < 3; i++) for (const k of [-16, 14]) p.b(k, -34 + i * 11, 2, 5, (f >> 2) % 3 === i ? GRN[1] : GRN[2]); p.t("EXIT", -7, -42, f % 12 < 10 ? GRN[1] : GRN[2]);
  },
};
const size = name => ({ w: S[name].w, h: S[name].h });
const kept = {};

function paint(name, state, f, flip) {
  const d = S[name], pad = d.w > 60 ? 40 : 34, w = d.w + pad * 2, h = d.h + pad + 8;
  if (d.melt && state === "beaten") return melt(frame(name, "stunned", 0, flip), f);
  mirrored = flip;
  const src = canvas(w, h), p = pen(src.getContext("2d"));
  p.c.translate(w / 2, h - 8); d.draw(p, state, f);
  const out = inked(src);
  p.c = out.getContext("2d"); p.c.setTransform(1, 0, 0, 1, w / 2, h - 8);
  for (const fn of p.late) { p.c.globalAlpha = 1; fn(); }
  mirrored = false;
  return out;
}
// A beaten monster squashes and breaks into clean green pixels.
function melt(src, f) {
  const o = canvas(src.width, src.height), c = o.getContext("2d"), w = o.width, h = o.height, ky = 1 - f * .09, kx = 1 + f * .06;
  c.imageSmoothingEnabled = false; c.drawImage(src, round(w / 2 - w / 2 * kx), round((h - 8) * (1 - ky)), round(w * kx), round(h * ky));
  for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) if (rnd(x * 3.1 + y * 7.7) < f / 7) c.clearRect(x, y, 2, 2);
  for (let i = 0; i < 16; i++) { c.fillStyle = GRN[i % 3 ? 1 : 0]; const k = 2 + i % 2 - (f > 5 ? 1 : 0); c.fillRect(round(w / 2 + (rnd(i) - .5) * (20 + f * 5)), round(h - 12 - rnd(i + 9) * 18 - f * 3 * rnd(i + 5)), k, k); }
  return o;
}
function frame(name, state, f, flip) { const key = name + state + f + flip; return kept[key] || (kept[key] = paint(name, state, f, flip)); }

function draw(ctx, name, state, t, x, y, { flip = false, scale = 1, alpha = 1, flash = false } = {}) {
  const d = S[name], [n, fps, once] = d.melt && state === "beaten" ? [8, 14, 1] : d.st[state], i = max(0, floor(t * fps)), f = once ? min(i, n - 1) : i % n;
  let img = frame(name, state, f, flip);
  if (flash) { const key = name + state + f + flip + "white"; img = kept[key] || (kept[key] = tinted(img, "#fff")); }
  const a = ctx.globalAlpha; ctx.save(); ctx.globalAlpha = a * alpha; ctx.imageSmoothingEnabled = false;
  ctx.translate(round(x), round(y)); if (flip || scale !== 1) ctx.scale(flip ? -scale : scale, scale);
  ctx.drawImage(img, -img.width / 2, 8 - img.height); ctx.restore();
}
// Backgrounds: every layer is one wide canvas that repeats, kept in a clean and a red version.
const LW = 640, LH = 270;
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
function dusk(c, cols, until) {
  const img = c.createImageData(LW, LH), rgb = cols.map(hex);
  for (let y = 0; y < LH; y++) for (let x = 0; x < LW; x++) {
    const k = min(1, y / until) * (cols.length - 1), v = rgb[min(cols.length - 1, floor(k) + (k % 1 > (BAYER[y % 4 * 4 + x % 4] + .5) / 16 ? 1 : 0))];
    img.data.set([...v, 255], (y * LW + x) * 4);
  }
  c.putImageData(img, 0, 0);
}
const glow = (p, x, y, r, col, a = .1) => { for (let i = 3; i > 0; i--) { p.c.globalAlpha = a; p.e(x, y, r * i / 3, r * i / 3, col); } p.c.globalAlpha = 1; };
function sign(p, text, x, y, col, k = 1) {
  const w = textW(text, k) + 6, h = 5 * k + 6;
  p.c.globalAlpha = .12; p.b(x - 4, y - 4, w + 8, h + 8, col); p.b(x - 2, y - 2, w + 4, h + 4, col); p.c.globalAlpha = 1;
  p.b(x, y, w, h, col); p.b(x + 1, y + 1, w - 2, h - 2, "#120c28"); p.t(text, x + 3, y + 3, col, k);
}
function tower(p, x, base, w, h, [face, side, edge], lights, seed, { gap = 7, ww = 3, wh = 4, lit = .45 } = {}) {
  p.b(x, base - h, w, h, face); p.b(x + w - max(3, w * .18), base - h, max(3, w * .18), h, side); p.b(x, base - h, w, 1, edge); p.b(x, base - h, 1, h, edge);
  const n = floor((w - 5) / gap), left = x + round((w - n * gap + gap - ww) / 2);
  for (let j = 0; j < floor((h - 8) / (wh + 4)); j++) for (let i = 0; i < n; i++) { const r = rnd(seed + i * 13.3 + j * 5.7); p.b(left + i * gap, base - h + 6 + j * (wh + 4), ww, wh, r < lit ? lights[floor(r / lit * lights.length)] : side); }
  if (rnd(seed) > .5) { p.b(x + w * .3, base - h - 9, 1, 9, side); p.b(x + w * .3 - 2, base - h - 6, 5, 1, side); } else { p.b(x + w * .5, base - h - 5, w * .25, 5, side); p.b(x + w * .5, base - h - 5, w * .25, 1, edge); }
}
const row = (p, seed, base, lo, hi, wMin, wMax, cols, lights, opt) => { for (let x = 0, i = 0; x < LW - 4; i++) { const w = min(LW - x, round(wMin + rnd(seed + i) * (wMax - wMin))); tower(p, x, base, w, round(lo + rnd(seed + i * 3.3) * (hi - lo)), cols, lights, seed + i * 17, opt); x += w + (rnd(seed + i * 2.2) > .7 ? 3 : 0); } };
const lamp = (p, x, base, h, col) => { p.b(x, base - h, 2, h, "#151030"); p.b(x - 2, base - 4, 6, 4, "#151030"); p.b(x - 5, base - h, 12, 2, "#151030"); p.b(x - 5, base - h + 2, 5, 2, col); p.c.globalAlpha = .1; for (let i = 0; i < 3; i++) p.q([[x - 5, base - h + 4], [x, base - h + 4], [x + 8 + i * 5, base], [x - 12 - i * 5, base]], col); p.c.globalAlpha = 1; glow(p, x - 3, base - h + 3, 10, col); };
const stars = (p, n, depth, seed) => { for (let i = 0; i < n; i++) p.b(rnd(seed + i) * LW, rnd(seed + i * 1.7) * depth, 1, 1, i % 5 ? "#ffffff88" : "#fff"); };
const cloud = (p, x0, y, w, col, hi) => { for (const x of [x0 - LW, x0, x0 + LW]) cloudAt(p, x, y, w, col, hi); };
const cloudAt = (p, x, y, w, col, hi) => { for (let i = 0; i < 6; i++) p.e(x + i * w / 6, y - rnd(x + i) * w * .08, w * .14, w * .07 + rnd(i + x) * w * .05, hi); for (let i = 0; i < 6; i++) p.e(x + i * w / 6, y + 3 - rnd(x + i) * w * .08, w * .14, w * .07 + rnd(i + x) * w * .05, col); };

// clinic: the same harbour with a clinic and giant phones instead of a chip shop and arcade machines
const harbour = clinic => ({
  sick: "#a81088", water: 184, tint: "#0b3350",
  layers: [
    [.02, p => { dusk(p.c, ["#060b2c", "#0a1f52", "#0c4478", "#117a94", "#3fc6ac", "#c8f0a8"], 196); stars(p, 110, 120, 8); for (let y = -17; y < 17; y++) for (let x = -17; x < 17; x++) if (hypot(x + .5, y + .5) < 17 && hypot(x - 7.5, y + 5.5) > 15) p.b(110 + x, 48 + y, 1, 1, "#f2fff0"); for (let k = 0; k < 3; k++) { p.c.globalAlpha = .16; for (let x = 0; x < LW; x += 2) p.b(x, 60 + k * 16 + sin(x / LW * TAU * 2 + k) * 14, 2, 12 - k * 2, k % 2 ? "#5dffb8" : "#3df5e6"); } p.c.globalAlpha = 1; }],
    [.1, p => { for (let x = 0; x < LW; x += 2) p.b(x, 166 - 9 * sin(x / LW * TAU * 2) - 5 * sin(x / LW * TAU * 5), 2, 30, "#0f4f78"); for (let i = 0; i < 46; i++) p.b(rnd(i) * LW, 168 + rnd(i + 4) * 13, 1, 1, i % 2 ? "#ffe9a0" : "#9ffff4"); p.b(520, 122, 9, 62, "#d8f2f0"); p.b(526, 122, 3, 62, "#7fb5c4"); for (let i = 0; i < 4; i++) p.b(520, 130 + i * 14, 9, 6, "#e0446e"); p.b(517, 117, 15, 6, "#163a5e"); p.b(520, 110, 9, 8, "#fff3b0"); p.q([[518, 110], [524.5, 103], [531, 110]], "#e0446e"); }],
    [.3, p => {
      // pier, roller coaster and arcade halls
      for (let x = 0; x < LW; x += 1) { const y = 138 - 26 * sin(x / LW * TAU * 3) - 12 * sin(x / LW * TAU * 5 + 1); p.b(x, y, 1, 2, "#ff7aa8"); if (x % 8 === 0) { p.b(x, y + 2, 1, 184 - y, "#1d3f72"); p.l(x, y + 12, x + 8, y + 24, 1, "#1d3f72"); } }
      const F = ["#16265c", "#0f1b48", "#3a62b0"];
      tower(p, 20, 184, 110, 46, F, ["#ff8ab0", "#ffd34d"], 3, { gap: 12, ww: 7, wh: 5, lit: .8 }); for (let i = 0; i < 10; i++) p.b(20 + i * 11, 164, 11, 5, i % 2 ? "#fff" : PNK[1]); sign(p, "ARCADE", 48, 124, PNK[1], 2);
      tower(p, 170, 184, 74, 62, F, ["#9ffff4", "#b79cff"], 15, { gap: 10, ww: 5, wh: 6, lit: .7 }); sign(p, clinic ? "CLINIC" : "PLAY", clinic ? 178 : 188, 110, clinic ? GRN[1] : CYN[1], 2); if (clinic) { p.b(200, 93, 14, 14, "#fff"); p.b(205, 95, 4, 10, GRN[2]); p.b(202, 98, 10, 4, GRN[2]); }
      p.e(330, 184, 42, 40, "#1c2f6e"); p.e(327, 182, 36, 34, "#2a4796"); p.b(285, 183, 90, 2, YEL[1]); for (let i = 0; i < 9; i++) p.b(293 + i * 9, 170 - 24 * sin(i / 8 * PI), 3, 3, i % 2 ? YEL[1] : PNK[1]); sign(p, clinic ? "PHONES" : "PRIZES", 316, 170, YEL[1]);
      tower(p, 420, 184, 64, 40, F, ["#ffd34d", "#5dff9b"], 25, { gap: 12, ww: 7, wh: 6, lit: .8 }); for (let i = 0; i < 6; i++) p.b(420 + i * 11, 166, 11, 5, i % 2 ? "#fff" : CYN[2]); sign(p, clinic ? "PHARMACY" : "FISH + CHIPS", clinic ? 434 : 428, 133, ORG[1]);
      tower(p, 570, 184, 50, 56, F, ["#ff8ab0", "#9ffff4"], 35, { gap: 10, ww: 5, wh: 6 }); sign(p, clinic ? "CHAT" : "1UP", clinic ? 576 : 580, 114, clinic ? PNK[1] : GRN[1], 2);
      p.b(0, 182, LW, 4, "#4a3a5c"); p.b(0, 182, LW, 1, "#a87a78");
    }, (p, t, rumor) => { // Ferris wheel
      const x = 530, y = 122; for (let i = 0; i < 12; i++) { const a = i / 12 * TAU + t * .15, gx = x + 34 * cos(a), gy = y + 34 * sin(a); p.l(x, y, gx, gy, 1, "#3a62b0"); p.b(gx - 2, gy, 5, 4, rumor > .5 ? RED[i % 3] : [PNK[1], YEL[1], CYN[1]][i % 3]); } for (let i = 0; i < 40; i++) { const a = i / 40 * TAU; p.b(x + 34 * cos(a), y + 34 * sin(a), 1, 1, (i + floor(t * 6)) % 4 ? "#7aa4f0" : "#fff"); } p.l(x, y, x - 14, 182, 2, "#3a62b0"); p.l(x, y, x + 14, 182, 2, "#3a62b0"); p.e(x, y, 4, 4, YEL[1]);
    }],
    "water",
    [.75, p => {
      for (let x = 0; x < LW; x += 80) { p.b(x, 160, 3, 110, "#101a40"); p.b(x - 1, 158, 5, 3, "#2a4796"); for (let i = 0; i < 80; i += 1) { const y = 162 + 14 * sin(i / 80 * PI); p.b(x + i, y, 1, 1, "#101a40"); if (i % 10 === 5) { p.c.globalAlpha = .18; p.e(x + i + 1, y + 3, 5, 5, [YEL[1], PNK[1], CYN[1]][(i + x) / 5 % 3 | 0]); p.c.globalAlpha = 1; p.b(x + i, y + 1, 3, 3, [YEL[0], PNK[0], CYN[0]][(i + x) / 5 % 3 | 0]); } } }
      for (const [x, c] of [[40, PNK], [292, CYN], [452, VIO]]) if (clinic) { p.b(x, 200, 30, 70, "#0d1030"); p.b(x, 200, 30, 1, c[1]); p.b(x, 200, 1, 70, c[1]); p.b(x + 3, 205, 24, 60, "#16265c"); p.b(x + 11, 202, 8, 1, c[1]); [[5, 14, WHT[2]], [10, 15, c[2]], [5, 10, WHT[2]], [13, 12, c[2]]].forEach(([dx, w, col], i) => { p.b(x + dx, 209 + i * 9, w, 6, col); p.b(x + dx + 2, 211 + i * 9, w - 5, 1, "#16265c"); }); p.c.globalAlpha = .1; p.e(x + 15, 226, 26, 26, c[1]); p.c.globalAlpha = 1; } else { p.b(x, 208, 28, 62, c[2]); p.b(x, 208, 3, 62, c[1]); p.b(x + 2, 202, 24, 8, c[1]); p.b(x + 4, 214, 20, 16, "#071b2b"); p.b(x + 7, 217, 4, 4, YEL[1]); p.b(x + 14, 222, 6, 3, GRN[1]); p.b(x + 2, 234, 24, 5, "#1b1838"); p.b(x + 6, 231, 2, 5, RED[1]); p.b(x + 16, 235, 3, 2, YEL[1]); p.c.globalAlpha = .1; p.e(x + 14, 222, 24, 22, c[1]); p.c.globalAlpha = 1; }
      for (const x of [150, 390, 600]) { p.b(x, 232, 14, 38, "#1d2350"); p.b(x - 2, 230, 18, 5, "#2f3a7c"); p.b(x, 240, 14, 3, "#c9a36b"); p.b(x, 244, 14, 2, "#c9a36b"); }
    }],
  ],
  live(p, W, t, cam) { for (let i = 0; i < 5; i++) { const x = mod(rnd(i) * 600 + t * (9 + i * 2) - cam * .15, W + 40) - 20, y = 60 + i * 13 + 5 * sin(t + i), w = sin(t * 6 + i) * 2; p.l(x - 4, y - w, x, y, 1, "#e8fbff"); p.l(x, y, x + 4, y - w, 1, "#e8fbff"); } for (let i = 0; i < 16; i++) { const x = mod(rnd(i + 9) * W - cam * .9, W), k = mod(rnd(i) * 90 + t * 12, 90); p.c.globalAlpha = .7 * (1 - k / 90); p.b(x + 3 * sin(t * 2 + i), 270 - k, 2, 2, "#b5fff6"); } p.c.globalAlpha = 1; },
});

// Each layer: [parallax speed, paint]. water: where the surface is; everything before it is mirrored.
const PLACES = {
  horns: {
    sick: "#e0103c", // the colour of the rumor in this district
    layers: [
      [.02, p => { dusk(p.c, ["#150d3d", "#2d1463", "#5d1f86", "#a82f8c", "#ee5c83", "#ffa66e"], 215); stars(p, 70, 110, 3); glow(p, 390, 62, 52, "#ffd0e8", .07); p.e(390, 62, 28, 28, "#ffe9d6"); p.e(383, 56, 6, 5, "#f3c6c4"); p.e(399, 70, 8, 6, "#f3c6c4"); p.e(402, 52, 3, 3, "#f3c6c4"); cloud(p, 40, 92, 120, "#8a2b8c", "#d8568f"); cloud(p, 420, 118, 150, "#a83a8c", "#f0719a"); }],
      [.12, p => row(p, 5, 270, 90, 150, 26, 60, ["#6a2685", "#58207a", "#9a3a98"], ["#ff9fb0", "#d95a98"], { lit: .25, gap: 6, ww: 2, wh: 3 })],
      [.28, p => { row(p, 41, 270, 76, 128, 34, 70, ["#3c1c69", "#2d1557", "#7a3a9c"], ["#ffd34d", "#ff8ab0", "#3df5e6"], { lit: .4 }); sign(p, "RAMEN", 70, 160, PNK[1]); sign(p, "24H", 262, 152, CYN[1]); sign(p, "KARAOKE", 455, 158, YEL[1]); }],
      [.5, p => {
        const F = ["#241a54", "#1a1240", "#5a45a8"];
        tower(p, 60, 270, 230, 104, F, ["#ffe9a0", "#ffd34d", "#9ffff4"], 9, { gap: 15, ww: 9, wh: 10, lit: .7 });
        p.b(56, 164, 238, 4, "#5a45a8"); p.b(56, 168, 238, 2, PNK[1]); p.c.globalAlpha = .12; p.b(52, 162, 246, 12, PNK[1]); p.c.globalAlpha = 1;
        p.b(150, 118, 50, 60, F[0]); p.b(150, 118, 1, 60, F[2]); p.b(192, 118, 8, 60, F[1]); p.q([[144, 119], [175, 96], [206, 119]], "#5a2a86"); p.q([[175, 96], [206, 119], [192, 119]], "#3d1c69");
        glow(p, 175, 138, 20, YEL[1], .08); p.e(175, 138, 13, 13, "#fff3c4"); p.e(175, 138, 11, 11, "#2b1b55"); p.l(175, 138, 175, 130, 2, YEL[1]); p.l(175, 138, 181, 141, 2, YEL[1]);
        sign(p, "NEON HIGH", 136, 176, CYN[1], 2);
        // gym with a round roof
        p.e(440, 190, 78, 34, "#2d2166"); p.e(440, 193, 76, 32, "#211850"); p.b(362, 190, 156, 80, "#241a54"); p.b(362, 190, 156, 1, "#5a45a8"); for (let i = 0; i < 6; i++) { p.b(374 + i * 23, 202, 15, 9, "#ffb3c8"); p.b(374 + i * 23, 206, 15, 1, "#241a54"); } sign(p, "GYM", 427, 172, YEL[1], 2);
        tower(p, 560, 270, 60, 92, F, ["#9ffff4", "#ffd34d"], 77, { gap: 11, ww: 6, wh: 7 }); sign(p, "LAB", 578, 168, GRN[1]);
      }],
      [.8, p => {
        for (let x = 0; x < LW; x += 8) { p.b(x, 208, 1, 62, "#3d2f78"); } p.b(0, 208, LW, 2, "#4f3f94"); p.b(0, 228, LW, 1, "#3d2f78");
        for (const [x, k] of [[70, 1], [330, 1.15], [560, .9]]) { p.l(x, 268, x + 2, 205, 6, "#2a1238"); p.l(x + 1, 214, x - 18 * k, 190, 3, "#2a1238"); p.l(x + 1, 210, x + 20 * k, 186, 3, "#2a1238"); for (const [dx, dy, r, c] of [[0, 0, 21, "#8c2a78"], [-22, 8, 16, "#8c2a78"], [23, 7, 17, "#8c2a78"], [-3, -4, 18, "#d84a92"], [-23, 4, 12, "#d84a92"], [20, 3, 13, "#d84a92"], [-7, -9, 9, "#ff86b4"], [15, -2, 7, "#ff86b4"], [-26, 0, 6, "#ff86b4"]]) p.e(x + dx * k, 186 + dy * k, r * k, r * .72 * k, c); for (let i = 0; i < 26; i++) p.b(x + (rnd(i + x) - .5) * 70 * k, 180 + (rnd(i * 2 + x) - .5) * 28 * k, 2, 1, i % 2 ? "#ffb7d2" : "#b03a86"); }
        p.b(206, 176, 3, 94, "#151030"); p.b(188, 160, 30, 20, "#e8e2ff"); p.b(190, 162, 26, 16, "#332d66"); p.b(197, 167, 12, 9, "#e8e2ff"); p.b(198, 168, 10, 7, "#332d66"); p.b(196, 180, 14, 2, ORG[1]); for (let i = 0; i < 4; i++) p.l(197 + i * 4, 182, 199 + i * 2.6, 191, 1, "#ffffff");
        lamp(p, 130, 270, 78, YEL[1]); lamp(p, 440, 270, 78, YEL[1]);
      }],
    ],
    live(p, W, t, cam) { for (let i = 0; i < 26; i++) { const s = 8 + i % 5 * 3, x = mod(rnd(i) * W + 30 * sin(t * .7 + i) - t * s - cam * (.6 + i % 3 * .2), W + 10) - 5, y = mod(rnd(i + 50) * 270 + t * s * 1.2, 280) - 5; p.b(x, y, sin(t * 4 + i) > 0 ? 2 : 1, sin(t * 4 + i) > 0 ? 1 : 2, i % 3 ? "#ff9cc2" : "#ffd9e6"); } },
  },
  shark: {
    sick: "#b83a10", water: 192, tint: "#12303a",
    layers: [
      [.02, p => { dusk(p.c, ["#0a1119", "#142230", "#233a48", "#3d5c62", "#78907c", "#c9ac78"], 200); for (let i = 0; i < 9; i++) cloud(p, i * 74 - 20, 22 + i % 3 * 17, 130, ["#1a2a38", "#22343f", "#142230"][i % 3], ["#334c58", "#3b5560", "#2a404c"][i % 3]); }],
      [.12, p => row(p, 12, 200, 60, 112, 28, 54, ["#2f4a55", "#28404b", "#4d6a70"], ["#ffc46b", "#86a39b"], { lit: .18, gap: 6, ww: 2, wh: 3 })],
      [.32, p => {
        const L = ["#ffc46b", "#ff9a4a", "#ffe6a8"];
        [[0, 92, 88, "#3b2b3c", "#2d2030", "#6a4a52"], [94, 70, 112, "#24363f", "#1a2932", "#4a6870"], [166, 100, 78, "#43322f", "#332524", "#7a564a"], [270, 62, 124, "#2a3148", "#1f2438", "#525c82"], [334, 96, 92, "#37403a", "#28302b", "#66786a"], [434, 78, 106, "#3b2b3c", "#2d2030", "#6a4a52"], [516, 120, 84, "#24363f", "#1a2932", "#4a6870"]].forEach(([x, w, h, ...c], i) => { tower(p, x, 196, w, h, c, L, i * 9 + 2, { gap: 13, ww: 6, wh: 8, lit: .42 }); for (let k = 0; k < w / 8 - 1; k++) p.b(x + 2 + k * 8, 172, 8, 6, k % 2 ? c[2] : "#d8cfb8"); p.b(x + 5, 178, w - 12, 16, "#ffb75c"); p.b(x + w / 2, 178, 2, 16, c[1]); p.b(x + w / 4, 178, 1, 16, c[1]); });
        sign(p, "CAFE", 22, 159, ORG[1]); sign(p, "HOTEL", 104, 140, PNK[1]); sign(p, "BOOKS", 202, 158, CYN[1]); sign(p, "UMBRELLAS", 350, 158, YEL[1]); sign(p, "PHOTO LAB", 546, 152, RED[1], 1);
      }],
      "water",
      [.7, p => {
        // half sunken street furniture
        const car = (x, y, c) => { p.q([[x + 10, y], [x + 17, y - 12], [x + 40, y - 12], [x + 50, y]], c[2]); p.q([[x + 14, y], [x + 19, y - 10], [x + 27, y - 10], [x + 27, y]], "#8fb5b8"); p.q([[x + 30, y], [x + 30, y - 10], [x + 38, y - 10], [x + 45, y]], "#6d9498"); p.b(x, y, 60, 7, c[1]); p.b(x, y, 60, 1, c[0]); p.b(x + 57, y + 2, 3, 3, YEL[0]); p.b(x - 4, y + 7, 68, 1, "#a8d8d4"); p.c.globalAlpha = .3; p.b(x + 2, y + 8, 56, 5, c[1]); p.c.globalAlpha = 1; };
        car(50, 216, YEL); car(370, 220, RED);
        for (const x of [160, 480]) { p.b(x, 138, 3, 86, "#10181f"); p.b(x - 5, 140, 13, 31, "#10181f"); p.b(x - 5, 140, 1, 31, "#3d5c62"); p.e(x + 1.5, 146, 3.5, 3.5, x < 200 ? RED[1] : "#4a1a24"); p.e(x + 1.5, 155.5, 3.5, 3.5, "#4a3a1a"); p.e(x + 1.5, 165, 3.5, 3.5, x < 200 ? "#1a4a2c" : GRN[1]); glow(p, x + 1, x < 200 ? 146 : 165, 12, x < 200 ? RED[1] : GRN[1], .09); p.b(x - 4, 224, 11, 1, "#a8d8d4"); }
        p.b(268, 168, 3, 56, "#8fa3a3"); p.q([[258, 162], [269.5, 150], [281, 162], [269.5, 174]], YEL[1]); p.q([[263, 163], [270, 156], [275, 163]], INK); p.b(262, 164, 16, 1, INK); p.b(263, 224, 13, 1, "#a8d8d4");
        lamp(p, 330, 226, 88, "#ffc46b"); lamp(p, 590, 226, 88, "#ffc46b"); p.q([[216, 226], [222, 210], [228, 226]], ORG[1]); p.b(219, 216, 6, 3, "#fff"); p.b(212, 226, 20, 1, "#a8d8d4");
      }],
    ],
    live(p, W, t, cam) {
      const fx = mod(t * 22 - cam * .5, W + 260) - 60, fy = 214 + sin(t * 2); p.q([[fx, fy], [fx + 5, fy - 13], [fx + 14, fy]], "#4d6a78"); p.q([[fx, fy], [fx + 5, fy - 13], [fx + 7, fy]], "#86a3ad"); p.b(fx - 14, fy, 34, 1, "#c8f0ea"); p.b(fx - 26, fy + 2, 20, 1, "#86b8b8");
      for (let i = 0; i < 80; i++) { const v = 300 + i % 4 * 60, y = mod(rnd(i) * 300 + t * v, 300) - 20, x = mod(rnd(i + 7) * W - t * v * .22 - cam * (.5 + i % 3 * .25), W + 20) - 5; p.c.globalAlpha = i % 4 ? .28 : .6; p.b(x, y, 1, 7, "#c8e6ee"); p.b(x - 1, y + 7, 1, 5, "#c8e6ee"); }
      for (let i = 0; i < 18; i++) { const k = mod(t * 2 + rnd(i), 1), x = mod(rnd(i + floor(t * 2 + rnd(i)) * 3) * W, W), y = 198 + rnd(i * 3) * 66; p.c.globalAlpha = .7 * (1 - k); p.b(x - k * 6, y, 2, 1, "#d8fbff"); p.b(x + k * 6, y, 2, 1, "#d8fbff"); if (k < .3) p.b(x, y - 3, 1, 2, "#d8fbff"); } p.c.globalAlpha = 1;
    },
  },
  fireworks: {
    sick: "#c83414", water: 196, tint: "#0c1c48",
    layers: [
      [.02, p => { dusk(p.c, ["#040820", "#08123a", "#10245c", "#234684", "#5579b0", "#b5cbe6"], 206); stars(p, 120, 120, 31); glow(p, 84, 46, 34, "#dce8ff", .06); p.e(84, 46, 15, 15, "#eef4ff"); p.e(79, 42, 4, 3, "#c5d4ee"); p.e(89, 51, 5, 4, "#c5d4ee"); cloud(p, 250, 60, 120, "#16306a", "#2c4e8c"); cloud(p, 500, 84, 150, "#1c3a78", "#3a609c"); }],
      [.1, p => { row(p, 7, 200, 34, 92, 18, 40, ["#1b3468", "#152a58", "#3d6098"], ["#ffe6a8", "#9fc4ff"], { lit: .4, gap: 5, ww: 2, wh: 2 }); for (let x = 0; x < LW; x += 1) if (rnd(x) > .55) p.b(x, 198, 1, 2, "#dce8ff"); }],
      [.24, p => { // a stone suspension bridge, all the way along
        const ST = "#564c66", SD = "#3c3550", SL = "#8c809a", sag = u => 66 + 78 * (1 - (2 * u - 1) ** 2);
        for (let x = 0; x < LW; x++) { const u = (x + 160) % 320 / 320, y = sag(u); if (x % 8 === 0) p.b(x, y, 1, 152 - y, "#6b7fa8"); p.b(x, y, 1, 2, "#c5d4ee"); if (x % 16 === 4) { p.c.globalAlpha = .16; p.e(x + 1, y, 4, 4, YEL[1]); p.c.globalAlpha = 1; p.b(x, y - 1, 2, 2, YEL[0]); } }
        p.b(0, 152, LW, 7, "#2a2742"); p.b(0, 151, LW, 1, "#eef4ff"); for (let x = 0; x < LW; x += 8) { p.l(x, 159, x + 4, 154, 1, "#564c66"); p.l(x + 4, 154, x + 8, 159, 1, "#564c66"); } for (let x = 6; x < LW; x += 32) p.b(x, 149, 2, 2, x % 64 < 32 ? YEL[1] : RED[1]);
        for (const x of [160, 480]) {
          p.b(x - 23, 60, 46, 138, ST); p.b(x + 15, 60, 8, 138, SD); p.b(x - 23, 60, 1, 138, SL); p.b(x - 26, 56, 52, 6, SL); p.b(x - 26, 55, 52, 2, "#fff"); p.b(x - 26, 168, 52, 4, SL); p.b(x - 26, 190, 52, 8, SD);
          for (let y = 66; y < 196; y += 6) for (let i = 0; i < 5; i++) p.b(x - 21 + i * 9 + y % 4 * 2, y, 5, 1, SD);
          for (const k of [-10, 10]) { p.c.save(); p.c.globalCompositeOperation = "destination-out"; p.b(x + k - 6, 92, 12, 59, "#000"); p.q([[x + k - 6, 92], [x + k, 80], [x + k + 6, 92]], "#000"); p.c.restore(); p.b(x + k - 7, 92, 1, 59, SL); }
        }
      }],
      "water",
      [.72, p => {
        for (let x = 0; x < LW; x += 40) { p.b(x, 222, 2, 48, "#10183a"); p.b(x - 1, 219, 4, 3, "#eef4ff"); } for (const y of [224, 236]) { p.b(0, y, LW, 2, "#10183a"); p.b(0, y - 1, LW, 1, "#8fa6cf"); }
        for (const [x, k] of [[60, 1], [262, -1], [520, 1]]) { p.l(x, 268, x + 2, 206, 5, "#141030"); for (const [x0, y0, x1, y1, w] of [[1, 226, -17, 200, 3], [2, 216, 20, 188, 3], [-9, 212, -24, 208, 2], [12, 201, 26, 202, 2], [2, 208, -3, 180, 2], [-14, 204, -12, 188, 1], [17, 192, 14, 178, 1]]) { p.l(x + x0 * k, y0, x + x1 * k, y1, w, "#141030"); p.l(x + x0 * k, y0 - 2, x + x1 * k, y1 - 2, 1, "#dce8ff"); } }
        for (const x of [150, 420, 610]) { lamp(p, x, 270, 80, YEL[1]); p.b(x - 5, 188, 12, 2, "#fff"); }
        p.b(330, 206, 46, 64, "#3a1c3c"); p.b(330, 206, 2, 64, "#7a3a5c"); p.b(334, 218, 38, 20, "#ffb75c"); p.b(352, 218, 2, 20, "#3a1c3c"); for (let i = 0; i < 6; i++) p.b(327 + i * 9, 208, 9, 7, i % 2 ? "#fff" : PNK[1]); p.q([[325, 207], [330, 201], [376, 201], [381, 207]], "#eef4ff"); sign(p, "HOT COCOA", 333, 186, ORG[1]);
      }],
    ],
    live(p, W, t, cam, rumor) {
      // the fireworks exist only in the rumor: they fade as the district gets clean
      if (rumor > .03) for (let i = 0; i < 4; i++) { const u = t * .45 + i / 4, k = mod(u, 1), id = floor(u) * 5 + i, x = mod(rnd(id) * W - cam * .02, W), y = 28 + rnd(id + 2) * 62, r = 6 + 30 * sqrt(k); p.c.globalAlpha = rumor * (1 - k); for (let a = 0; a < 16; a++) for (const q of [1, .7]) p.b(round((x + cos(a / 16 * TAU) * r * q) / 2) * 2, round((y + sin(a / 16 * TAU) * r * q + k * k * 10) / 2) * 2, k < .6 ? 3 : 2, k < .6 ? 3 : 2, [RED[1], YEL[1], PNK[1], CYN[1]][(id + (q < 1 ? 1 : 0)) % 4]); }
      for (let i = 0; i < 70; i++) { const v = 14 + i % 4 * 9, d = i % 4 + 1; p.c.globalAlpha = .35 + d * .14; p.b(mod(rnd(i) * W + sin(t * .8 + i) * 8 - t * v * .4 - cam * d * .22, W), mod(rnd(i + 40) * 270 + t * v, 270), d > 3 ? 2 : 1, d > 3 ? 2 : 1, "#fff"); }
      p.c.globalAlpha = 1;
    },
  },
  title: {
    sick: "#d01048",
    layers: [
      [.02, p => { dusk(p.c, ["#07061a", "#0d0b2e", "#1b1354", "#3a1c7c", "#7a2c96", "#e0568f"], 240); stars(p, 150, 170, 21); glow(p, 250, 74, 62, "#c9b8ff", .06); p.e(250, 74, 36, 36, "#efe9ff"); p.e(240, 64, 8, 7, "#cfc4ee"); p.e(262, 82, 10, 8, "#cfc4ee"); p.e(264, 58, 4, 4, "#cfc4ee"); }],
      [.15, p => row(p, 61, 270, 60, 116, 24, 52, ["#3d1c74", "#301564", "#6a35a8"], ["#ff8ab0", "#b79cff"], { lit: .25, gap: 6, ww: 2, wh: 3 })],
      [.35, p => { row(p, 85, 270, 46, 92, 34, 66, ["#231550", "#1a0f40", "#54389c"], ["#ffd34d", "#3df5e6", "#ff4d8d"], { lit: .42 }); sign(p, "RUMORS", 60, 200, RED[1]); sign(p, "PROOF", 300, 206, CYN[1]); sign(p, "NEWS", 480, 196, PNK[1]); }],
      [.7, p => row(p, 122, 270, 14, 44, 50, 100, ["#100a2c", "#0b0722", "#3a2a78"], ["#ffd34d", "#3df5e6"], { lit: .3, gap: 10, ww: 5, wh: 4 })],
    ],
    live(p, W, t) { // stars joined by threads: the sky is a graph
      const at = i => [(i + .5) / 15 * W, 14 + rnd(i * 5.3 + 1) * 110], far = (a, b) => hypot(a[0] - b[0], a[1] - b[1]);
      for (let i = 1; i < 15; i++) { const [x0, y0] = at(i), [x1, y1] = [...Array(i).keys()].map(at).sort((a, b) => far(a, at(i)) - far(b, at(i)))[0], k = mod(t * .3 + rnd(i), 1); p.c.globalAlpha = .35; p.l(x0, y0, x1, y1, 1, CYN[1]); p.c.globalAlpha = 1; p.b(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, 2, 2, "#fff"); p.s(x0 - 1, y0 - 1, ".#./###/.#.", i % 3 ? CYN[1] : YEL[1]); }
    },
  },
};
PLACES.robots = PLACES.horns; // the same school
PLACES.goldfish = harbour(false); PLACES.breath = harbour(true);
const mod = (a, n) => ((a % n) + n) % n;

const built = {};
function build(id) {
  const place = PLACES[id], made = place.layers.map(l => {
    if (l === "water") return l;
    const clean = canvas(LW, LH), p = pen(clean.getContext("2d")); l[1](p);
    return { speed: l[0], live: l[2], clean, red: redden(clean, place) };
  });
  if (place.water) for (const l of made) { if (l === "water") break; l.wetClean = mirror(l.clean, place); l.wetRed = redden(l.wetClean, place); }
  return made;
}
function redden(src, { sick }) {
  const o = canvas(LW, LH), c = o.getContext("2d");
  c.drawImage(src, 0, 0); c.globalCompositeOperation = "color"; c.globalAlpha = .62; c.fillStyle = sick; c.fillRect(0, 0, LW, LH);
  c.globalCompositeOperation = "multiply"; c.globalAlpha = .75; c.fillStyle = "#c88a98"; c.fillRect(0, 0, LW, LH);
  c.globalAlpha = 1; c.globalCompositeOperation = "destination-in"; c.drawImage(src, 0, 0);
  return o;
}
function mirror(src, { water, tint }) {
  const o = canvas(LW, LH - water), c = o.getContext("2d");
  c.save(); c.scale(1, -1); c.drawImage(src, 0, -water * 1); c.restore();
  c.globalCompositeOperation = "source-atop"; c.globalAlpha = .58; c.fillStyle = tint; c.fillRect(0, 0, LW, LH);
  return o;
}

function sky(ctx, id, camX, t, rumor, W, H) {
  const place = PLACES[id], layers = built[id] || (built[id] = build(id)), p = pen(ctx);
  ctx.save(); ctx.imageSmoothingEnabled = false; ctx.translate(0, H - LH);
  const strip = (l, kind, sy, h, y, dx) => {
    for (const [img, a] of [[l[kind ? "wetClean" : "clean"], rumor < 1 ? 1 : 0], [l[kind ? "wetRed" : "red"], rumor]]) if (a) { ctx.globalAlpha = a; for (let x = dx - mod(round(camX * l.speed), LW) - (dx > 0 ? LW : 0); x < W; x += LW) if (x + LW > 0) ctx.drawImage(img, 0, sy, LW, h, x, y, LW, h); }
    ctx.globalAlpha = 1;
  };
  if (H > LH) { ctx.fillStyle = "#0d0b1e"; ctx.fillRect(0, LH - H, W, H - LH); }
  layers.forEach((l, i) => {
    if (l === "water") {
      strip(layers[0], 1, 0, LH - place.water, place.water, 0);
      for (const m of layers.slice(1, i)) for (let y = 0; y < LH - place.water; y += 4) strip(m, 1, y, min(4, LH - place.water - y), place.water + y, round(sin(y * .35 + t * 2.4) * (1 + y / 24)));
      ctx.globalAlpha = .7; for (let x = -mod(round(camX * .3), 40); x < W; x += 40) { p.b(x, place.water, 27, 1, "#d8fff8"); p.b(x + 30, place.water + 1, 7, 1, "#d8fff8"); }
      for (let k = 0; k < 34; k++) { const y = place.water + 2 + rnd(k) * 76, w = 4 + rnd(k + 3) * 14 * (y - 170) / 60; ctx.globalAlpha = .35; p.b(mod(rnd(k * 2) * W - camX * .5 + sin(t + k) * 6, W + 30) - 20, y, w, 1, "#d8fff8"); } ctx.globalAlpha = 1;
      return;
    }
    strip(l, 0, 0, LH, 0, 0);
    if (l.live) for (let x = -mod(round(camX * l.speed), LW); x < W; x += LW) { ctx.save(); ctx.translate(x, 0); l.live(p, t, rumor); ctx.restore(); }
    if (rumor > .05 && i && i < layers.length) { // torn strips that jump sideways four times a second
      const beat = floor(t * 4) + i * 31; for (let k = 0; k < rumor * 3; k++) if (rnd(beat + k * 7) < rumor * .6) { const y = 60 + floor(rnd(beat * 1.3 + k) * 130), h = 2 + floor(rnd(beat + k * 3) * 7); strip(l, 0, y, h, y, 4 + round(rnd(beat + k) * 12)); }
    }
  });
  if (id !== "title") { ctx.globalAlpha = .26; ctx.fillStyle = rumor > .5 ? "#14051a" : "#0b0a24"; ctx.fillRect(0, 130, W, 140); ctx.globalAlpha = .14; ctx.fillRect(0, 100, W, 30); ctx.globalAlpha = 1; } // quieter behind the players
  place.live(p, W, t, camX, rumor);
  if (rumor > .05) {
    const beat = floor(t * 4);
    for (let k = 0; k < 12 * rumor; k++) { const x = rnd(beat + k * 9) * W, y = 20 + rnd(beat * 2 + k) * 170; ctx.globalAlpha = .55 * rumor; p.b(x, y, 4 + rnd(k) * 22, 2, k % 3 ? RED[1] : CYN[1]); }
    for (let k = 0; k < 7; k++) { const u = mod(t * .25 + rnd(k), 1); ctx.globalAlpha = rumor * (1 - u) * .8; p.t(k % 2 ? "!!" : "?!", mod(rnd(k + floor(t * .25 + rnd(k))) * W, W), 190 - u * 110, RED[1], 1 + k % 2); }
  }
  ctx.restore();
}
// Tiles: top, body and accent colours of each district.
const LOOK = { horns: ["#8662ff", "#231b52", "#17123c", "#ff4d8d"], goldfish: ["#e0a86e", "#4a3350", "#36253f", "#3df5e6"], shark: ["#8fb5b8", "#2b3d48", "#1f2e38", "#ffc46b"], fireworks: ["#c5d4ee", "#2f2c48", "#221f38", "#ffd34d"], title: ["#8662ff", "#2b2260", "#1e1848", "#3df5e6"] };
const TILES = {
  fill(p, [top, mid, dark, acc], id) {
    p.b(0, 0, 16, 16, mid);
    if (id === "goldfish") { for (let y = 0; y < 16; y += 8) { p.b(0, y + 7, 16, 1, dark); p.b(y, y, 1, 7, dark); p.b(y + 3, y + 3, 5, 1, dark); } p.b(2, 2, 1, 1, top); }
    else if (id === "fireworks") { p.b(0, 7, 16, 1, dark); p.b(0, 15, 16, 1, dark); p.b(5, 0, 1, 7, dark); p.b(12, 8, 1, 7, dark); p.b(6, 0, 10, 1, "#413d60"); p.b(0, 0, 5, 1, "#413d60"); p.b(0, 8, 12, 1, "#413d60"); p.b(13, 8, 3, 1, "#413d60"); }
    else if (id === "shark") { p.b(0, 7, 16, 1, dark); p.b(0, 15, 16, 1, dark); p.b(7, 0, 1, 8, dark); p.b(15, 8, 1, 8, dark); p.b(0, 0, 7, 1, "#385060"); p.b(8, 0, 8, 1, "#385060"); p.b(0, 8, 15, 1, "#385060"); p.b(3, 4, 2, 1, dark); }
    else { p.b(15, 0, 1, 16, dark); p.b(0, 15, 16, 1, dark); p.b(0, 0, 15, 1, "#2f2668"); p.b(0, 0, 1, 15, "#2f2668"); p.b(3, 3, 1, 1, dark); p.b(12, 3, 1, 1, dark); p.b(3, 12, 1, 1, dark); p.b(12, 12, 1, 1, dark); }
  },
  ground(p, look, id) {
    const [top, mid, dark, acc] = look; TILES.fill(p, look, id);
    if (id === "goldfish") { p.b(0, 0, 16, 5, "#b87a56"); p.b(0, 0, 16, 1, "#ffd9a0"); p.b(7, 1, 1, 4, "#7a4a48"); p.b(15, 1, 1, 4, "#7a4a48"); p.b(2, 2, 1, 1, "#7a4a48"); p.b(10, 2, 1, 1, "#7a4a48"); p.b(0, 5, 16, 2, dark); }
    else if (id === "fireworks") { p.b(0, 0, 16, 4, "#dce8ff"); p.b(0, 0, 16, 1, "#fff"); p.b(0, 3, 3, 3, "#b5cbe6"); p.b(3, 4, 4, 1, "#b5cbe6"); p.b(7, 4, 5, 3, "#b5cbe6"); p.b(12, 4, 4, 1, "#b5cbe6"); }
    else if (id === "shark") { p.b(0, 0, 16, 5, "#587682"); p.b(0, 0, 16, 1, "#c8f0ea"); p.b(3, 2, 6, 1, "#8fb5b8"); p.b(11, 3, 3, 1, "#8fb5b8"); p.b(0, 5, 16, 2, dark); }
    else { p.b(0, 0, 16, 4, top); p.b(0, 0, 16, 1, "#d9c9ff"); p.b(0, 4, 16, 1, acc); p.b(0, 5, 16, 2, dark); }
  },
  platform(p, [top, mid, dark, acc]) { p.b(0, 0, 16, 5, top); p.b(0, 0, 16, 1, "#ffffff"); p.b(0, 4, 16, 2, dark); p.b(3, 2, 4, 1, acc); p.b(10, 2, 3, 1, acc); p.c.globalAlpha = .3; p.b(2, 6, 12, 1, acc); p.c.globalAlpha = .15; p.b(3, 7, 10, 1, acc); p.c.globalAlpha = 1; },
  spike(p) { for (let i = 0; i < 2; i++) { const x = i * 8; p.q([[x, 16], [x + 4, 3], [x + 8, 16]], INK); p.q([[x + 1, 16], [x + 4, 5], [x + 7, 16]], RED[1]); p.q([[x + 1, 16], [x + 4, 5], [x + 4, 16]], RED[0]); p.b(x + 3, 5, 2, 2, "#fff"); } p.b(0, 14, 16, 2, RED[2]); },
  crate(p) { p.b(0, 0, 16, 16, INK); p.b(1, 1, 14, 14, "#c98b4e"); p.b(1, 1, 14, 1, "#f2c98a"); p.b(3, 3, 10, 10, "#8a5a3e"); p.l(4, 4, 12, 12, 2, "#c98b4e"); p.b(1, 14, 14, 1, "#8a5a3e"); p.b(2, 2, 1, 1, INK); p.b(13, 2, 1, 1, INK); p.b(2, 13, 1, 1, INK); p.b(13, 13, 1, 1, INK); },
  ghost(p, look, id, f) { p.c.globalAlpha = .8; p.b(0, 0, 16, 5, VIO[1]); p.b(0, 0, 16, 1, "#fff"); p.b(0, 4, 16, 2, VIO[2]); p.c.globalAlpha = 1; for (let i = 0; i < 3; i++) p.b(2 + i * 5, 2, f === i ? 4 : 3, 1, f === i ? "#fff" : VIO[0]); p.c.clearRect((f * 5 + 2) % 16, 0, 1, 6); p.c.globalAlpha = .5; p.b((f * 7) % 13, 7 + f, 3, 1, VIO[1]); p.b((f * 5 + 6) % 14, 9, 2, 1, VIO[0]); },
};
const SAME = { robots: "horns", breath: "goldfish" }; // districts that share their tiles
function tile(ctx, id, kind, x, y, t) {
  id = SAME[id] || id;
  const f = kind === "ghost" ? floor(t * 6) % 4 : 0, key = "tile" + id + kind + f;
  if (!kept[key]) { const cv = canvas(16, 16); TILES[kind](pen(cv.getContext("2d")), LOOK[id], id, f); kept[key] = cv; }
  ctx.drawImage(kept[key], round(x), round(y));
}

return { draw, size, sky, tile };
})();
