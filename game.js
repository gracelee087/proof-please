"use strict";
/* Proof, Please!  Order of this file: screen and input, levels, hero, monsters, boss, trace, drawing, menus. */

// ---------------------------------------------------------------- screen, text, input
const W = 480, H = 270, T = 16, STEP = 1 / 120;
const C = { night: "#0d0b1e", panel: "#1b1838", text: "#f4f1ff", cyan: "#3df5e6", pink: "#ff4d8d", yellow: "#ffd34d", red: "#ff3344", green: "#5dff9b", dim: "#8f88c4" };
const $ = id => document.getElementById(id);
const stage = $("stage"), box = $("panel"), ctx = $("game").getContext("2d"), ux = $("ui").getContext("2d");
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, k) => a + (b - a) * k, rnd = (a, b) => a + Math.random() * (b - a);
const ease = k => (k = clamp(k, 0, 1)) * k * (3 - 2 * k);

let DATA, time = 0, scene = "load", freeze = 0, shake = 0, slow = 1, wipe = null;
const saved = JSON.parse(localStorage.getItem("proof2") || "{}");
const save = { done: [], best: {}, run: null, mute: false, ...saved };
const store = () => localStorage.setItem("proof2", JSON.stringify(save));
const has = power => save.done.includes({ lens: "robots", trail: "breath", rewind: "brain" }[power]);
const api = async (name, args = {}) => {
  const r = await fetch(`api/${name}?${new URLSearchParams(args)}`, { signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error(name);
  return r.json();
};

function resize() {
  const dpr = devicePixelRatio || 1;
  let k = Math.min(innerWidth / W, innerHeight / H) * dpr;
  if (Math.floor(k) / k > .88) k = Math.floor(k);    // whole steps keep every pixel the same size
  const w = W * k / dpr, h = H * k / dpr;
  Object.assign(stage.style, { width: w + "px", height: h + "px", left: (innerWidth - w) / 2 + "px", top: (innerHeight - h) / 2 + "px" });
  ux.canvas.width = Math.round(W * k); ux.canvas.height = Math.round(H * k);
}
addEventListener("resize", resize);
const touch = matchMedia("(pointer: coarse)").matches;

const CODES = { ArrowLeft: "left", KeyA: "left", ArrowRight: "right", KeyD: "right", ArrowUp: "jump", KeyW: "jump", Space: "jump", KeyZ: "jump", ArrowDown: "down", KeyS: "down", KeyX: "dash", KeyJ: "dash", ShiftLeft: "dash", KeyC: "scan", KeyK: "scan", KeyE: "scan", Escape: "pause", KeyP: "pause" };
let held = {}, tap = {};                              // tap remembers a press for a moment, so early presses still count
function press(k) { held[k] = true; tap[k] = .13; if (k === "pause" && scene === "play" && box.hidden && !wipe) pauseMenu(); }
addEventListener("keydown", e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  Sound.start();
  if (!box.hidden) return panelKey(e);
  if (e.code === "KeyM") return setMute(!save.mute);
  const k = CODES[e.code];
  if (!k) return;
  e.preventDefault();
  if (!e.repeat) press(k);
});
addEventListener("keyup", e => { if (CODES[e.code]) { held[CODES[e.code]] = false; e.preventDefault(); } });
addEventListener("pointerdown", () => Sound.start());
addEventListener("blur", () => { held = {}; if (scene === "play" && box.hidden && !wipe) pauseMenu(); });
for (const b of document.querySelectorAll("#touch button")) {
  const k = b.dataset.key, off = () => { held[k] = false; b.classList.remove("on"); };
  b.onpointerdown = e => { e.preventDefault(); Sound.start(); press(k); b.classList.add("on"); };
  b.onpointerup = b.onpointercancel = b.onpointerleave = off;
}
function setMute(on) { save.mute = on; store(); Sound.mute(on); }

// A panel stops the game and returns the value of the button that was chosen.
let openedAt = 0;
function panel(html, cls = "") {
  return new Promise(done => {
    box.className = cls; box.innerHTML = html; box.hidden = false; held = {}; tap = {};
    $("touch").hidden = true;
    openedAt = performance.now();
    for (const c of box.querySelectorAll("canvas")) Art.draw(c.getContext("2d"), c.dataset.art, c.dataset.state || "idle", 0, c.width / 2, c.height);
    box.onclick = e => {
      const b = e.target.closest("button");
      if (!b || performance.now() - openedAt < 350) return;   // stops a jump press from skipping a card
      box.hidden = true; box.onclick = null; $("touch").hidden = !touch;
      Sound.play("select"); done(b.value);
    };
    (box.querySelector("[autofocus]") || box.querySelector("button"))?.focus({ preventScroll: true });
  });
}
function panelKey(e) {
  const all = [...box.querySelectorAll("button:not(:disabled), a")], k = CODES[e.code], i = all.indexOf(document.activeElement);
  if (!k && e.code !== "Enter") return;
  e.preventDefault();
  if (e.repeat || performance.now() - openedAt < 350) return;   // a key still held from running must not move the choice
  if (k === "pause") return box.querySelector("[data-esc]")?.click();
  const dir = { ArrowLeft: -1, KeyA: -1, ArrowRight: 1, KeyD: 1, ArrowUp: "up", KeyW: "up", ArrowDown: "down", KeyS: "down" }[e.code];
  if (dir === 1 || dir === -1) all[(i + dir + all.length) % all.length]?.focus();
  else if (dir) {                                     // up and down: the nearest one in that direction
    const a = all[Math.max(i, 0)].getBoundingClientRect(), s = dir === "up" ? -1 : 1;
    const next = all.map(n => [n, n.getBoundingClientRect()]).filter(([, r]) => (r.top - a.top) * s > 4)
      .sort(([, p], [, q]) => Math.abs(p.top - a.top) * 4 + Math.abs(p.left - a.left) - Math.abs(q.top - a.top) * 4 - Math.abs(q.left - a.left))[0];
    next?.[0].focus();
  } else (all[i] || all[0])?.click();
}
/** No answer from the server? The player can try again, or go on without it (null). */
async function askServer(name, args) {
  for (;;) {
    try { return await api(name, args); } catch {
      if (await panel(`<div class="talk bad"><p>The game server did not answer.</p></div><button value="again" autofocus>Try again</button><button>Go on without it</button>`) !== "again") return null;
    }
  }
}
const icon = (name, w = 24, h = 24, state = "idle") => `<canvas width="${w}" height="${h}" data-art="${name}" data-state="${state}" style="image-rendering:pixelated;width:calc(${w}*var(--u))"></canvas>`;
const esc = s => s.replace(/[&<>"]/g, c => `&#${c.charCodeAt()};`);

// Text is drawn on the sharp upper canvas, in game pixels.
function font(size) { ux.font = `500 ${size}px Pixelify`; ux.letterSpacing = "0.15px"; }   // the spacing also stops "fi" from melting into one letter
function text(s, x, y, size = 8, color = C.text, align = "left", edge = true) {
  font(size); ux.textAlign = align; ux.textBaseline = "alphabetic";
  if (edge) { ux.lineJoin = "round"; ux.lineWidth = Math.max(2, size / 5); ux.strokeStyle = C.night; ux.strokeText(s, x, y); }
  ux.fillStyle = color; ux.fillText(s, x, y);
}
function wrap(s, size, max) {
  font(size);
  const lines = [""];
  for (const w of s.split(" ")) {
    const next = (lines.at(-1) + " " + w).trim();
    if (lines.at(-1) && ux.measureText(next).width > max) lines.push(w); else lines[lines.length - 1] = next;
  }
  return lines;
}
/** Speech box with its tail at x, y. */
function bubble(s, x, y, { max = 130, size = 8, color = C.cyan, foot = "", tail = true } = {}) {
  const lines = wrap(s, size, max), lh = size * 1.2;
  let w = Math.max(...lines.map(l => ux.measureText(l).width));
  if (foot) { font(6.5); w = Math.max(w, ux.measureText(foot).width); }
  w += 12;
  const h = lines.length * lh + 8 + (foot ? 8 : 0), bx = clamp(x - w / 2, 4, W - w - 4), by = clamp(y - h - 5, 4, H - h - 4);
  ux.fillStyle = C.panel; ux.strokeStyle = color; ux.lineWidth = 1.5;
  ux.fillRect(bx, by, w, h); ux.strokeRect(bx, by, w, h);
  if (tail) { ux.fillStyle = color; ux.beginPath(); ux.moveTo(x - 3, by + h); ux.lineTo(x + 3, by + h); ux.lineTo(x, by + h + 4); ux.fill(); }
  lines.forEach((l, i) => text(l, bx + w / 2, by + 3 + size + i * lh, size, C.text, "center", false));
  if (foot) text(foot, bx + w / 2, by + h - 4, 6.5, C.dim, "center", false);
}

// ---------------------------------------------------------------- level building blocks
// Tiles: 1 ground, 2 crate, 3 platform, 4 spike, 5 looks like a platform but is not there, 6 hidden until scanned, 7 closed gate
let lvl, hero, hoot = {}, cam, parts = [], pops = [], shots = [], toast = null, done, boss = null;

function build(kase) {
  const plan = LEVELS[kase.id], { w, h } = plan;
  lvl = { kase, w, h, tiles: new Uint8Array(w * h), lit: new Float32Array(w * h), mons: [], things: [], lifts: [], pads: [], rides: [], gates: [], hints: [], water: plan.water, tide: plan.tide || 0, rumor: 1, dark: 0, chase: null, start: [3, plan.row], clock: 0, postAt: {} };
  const set = (x, y, ww, hh, t) => { for (let j = y; j < y + hh; j++) for (let i = x; i < x + ww; i++) if (i >= 0 && i < w && j >= 0 && j < h) lvl.tiles[j * w + i] = t; };
  const at = (x, row) => ({ x: x * T + 8, y: row * T });
  const node = id => kase.nodes.find(n => n.id === id);
  plan.make({
    ground: (x, ww, y) => set(x, y, ww, h - y, 1), solid: (x, y, ww, hh) => set(x, y, ww, hh, 1), crate: (x, y, ww = 1, hh = 1) => set(x, y, ww, hh, 2),
    plat: (x, y, ww) => set(x, y, ww, 1, 3), spike: (x, y, ww) => set(x, y, ww, 1, 4), ghost: (x, y, ww) => set(x, y, ww, 1, 5), lens: (x, y, ww) => set(x, y, ww, 1, 6),
    mon: (type, x, row, more) => spawn(type, at(x, row), more),
    post: (id, x, row, more) => { lvl.postAt[id] = at(x, row); spawn(node(id).tactic, at(x, row), { node: node(id), ...more }); },
    card: (id, x, row) => lvl.things.push({ kind: "card", node: node(id), id, ...at(x, row) }),
    put: (kind, x, row) => lvl.things.push({ kind, ...at(x, row) }),
    sparks: (x, row, n, rise = 0) => { for (let i = 0; i < n; i++) lvl.things.push({ kind: "spark", x: (x + i) * T + 8, y: row * T - 5 - Math.sin(i / (n - 1) * Math.PI) * rise * T }); },
    gate: (x, row, need) => { lvl.gates.push({ x, row, need }); set(x, 0, 1, row, 7); },
    lift: (x, row, ww, dx, dy, secs) => lvl.lifts.push({ bx: x * T, by: row * T, x: x * T, y: row * T, w: ww * T, dx: dx * T, dy: dy * T, secs }),
    pad: (x, row) => lvl.pads.push({ ...at(x, row), t: 0 }),
    ride: (x1, y1, x2, y2) => lvl.rides.push({ x1: x1 * T, y1: y1 * T, x2: x2 * T, y2: y2 * T }),
    hint: (x, s) => lvl.hints.push({ x: x * T, s }),
    hype: (x, row) => { lvl.hype = at(x, row); },
    hoot: x => { lvl.hootX = x * T; },
    chase: (x1, x2) => { lvl.chase = { x1: x1 * T, x2: x2 * T, x: null }; },
    boss: (x, row) => { lvl.arena = { x: x * T, floor: row * T, gate: x }; }
  });
}

const LEVELS = {
  // Case 1: a straight run over school roofs. Teaches every move.
  robots: { w: 330, h: 22, row: 17, make(b) {
    b.ground(0, 27, 17); b.put("student1", 7, 17); b.crate(14, 16); b.crate(18, 15, 2, 2); b.sparks(11, 16, 9, 3.4);
    b.hint(1, touch ? "Run with the arrows. Tap JUMP. Tap it again in the air!" : "Run with the arrow keys. Jump with SPACE. Press SPACE again in the air to jump twice!");
    b.ground(30, 18, 17); b.sparks(26, 15, 5, 1.5); b.plat(34, 14, 4); b.plat(39, 11, 5); b.sparks(39, 11, 5); b.mon("rush", 45, 17);
    b.ground(48, 6, 15); b.ground(54, 7, 20); b.crate(54, 18, 1, 2); b.sparks(53, 13, 9, 1);
    b.hint(49, `Too wide? Jump, then press ${touch ? "DASH" : "X"} in the air to dash.`);
    b.ground(61, 6, 15); b.ground(67, 22, 17); b.post("r-post1", 82, 17); b.plat(75, 14, 5); b.card("r-seller", 77, 14);
    b.ground(89, 14, 15); b.gate(91, 15, ["r-post1", "r-seller"]); b.put("checkpoint", 94, 15);

    b.ground(103, 14, 18); b.spike(105, 17, 11); b.plat(104, 14, 3); b.plat(109, 12, 3); b.plat(113, 10, 3); b.sparks(105, 13, 8, 2);
    b.ground(117, 12, 9); b.card("r-forecast", 120, 9); b.mon("rush", 126, 9);
    b.ground(129, 20, 17); b.plat(130, 14, 3); b.plat(129, 11, 2); b.post("r-post2", 141, 17); b.sparks(133, 16, 6);
    b.ground(149, 12, 15); b.gate(151, 15, ["r-post2", "r-forecast"]); b.put("checkpoint", 153, 15);

    b.mon("ai-image", 158, 15, { look: "heart" });
    b.hint(154, `Not sure if something is real? Press ${touch ? "SCAN" : "C"} to scan it.`);
    b.ground(161, 12, 20); b.spike(161, 19, 12); b.lift(162, 15, 3, 7, 0, 5); b.sparks(163, 13, 9, 1);
    b.ground(173, 28, 15); b.post("r-post3", 186, 12); b.crate(178, 14); b.plat(191, 12, 4); b.card("r-study", 193, 12); b.hoot(195); b.gate(199, 15, ["r-post3", "r-study", "hoot"]);

    b.ground(201, 8, 15); b.put("checkpoint", 203, 15);
    b.ground(209, 40, 17); b.spike(218, 16, 4); b.mon("rush", 230, 17); b.mon("rage", 241, 17); b.card("r-update", 246, 17);
    b.plat(211, 14, 6); b.plat(223, 13, 9); b.plat(236, 13, 8); b.card("r-limits", 227, 13); b.mon("expert", 238, 9);
    b.plat(217, 11, 5); b.plat(231, 10, 5); b.plat(241, 10, 6); b.card("r-guess", 244, 10); b.sparks(217, 11, 5); b.sparks(231, 10, 5);
    b.ground(249, 48, 15); b.post("r-post4", 253, 15, { look: "student2" }); b.gate(258, 15, ["r-post4", "r-update", "r-limits", "r-guess"]);

    b.put("checkpoint", 260, 15); b.hype(272, 15); b.gate(285, 15, ["hype"]); b.put("terminal", 290, 15); b.gate(294, 15, ["trace"]);
    b.ground(297, 33, 17); b.solid(328, 0, 2, 22); b.plat(301, 13, 4); b.plat(321, 13, 4); b.boss(298, 17);
  } },

  // Case 2: harbor towers. Goes up and down, with bumpers, boats and platforms that only a scan can show.
  breath: { w: 320, h: 38, row: 30, water: 35, make(b) {
    b.ground(0, 16, 30); b.put("student2", 7, 30); b.solid(19, 30, 5, 3); b.sparks(16, 28, 9, 1); b.solid(27, 29, 5, 3);
    b.hint(24, "Your Source Lens finds hidden platforms. Scan, then jump.");
    b.lens(34, 28, 3); b.lens(39, 27, 3); b.sparks(34, 27, 7, 1);
    b.ground(43, 24, 28); b.mon("rage", 49, 28); b.pad(55, 28); b.sparks(54, 21, 4); b.plat(53, 21, 6); b.plat(60, 19, 4); b.plat(64, 16, 3); b.plat(57, 14, 5); b.card("b-hospital", 59, 14); b.plat(63, 12, 3); b.sparks(60, 19, 4);
    b.ground(67, 23, 11); b.post("b-post1", 79, 11); b.sparks(70, 10, 8); b.gate(87, 11, ["b-post1", "b-hospital"]);

    b.put("checkpoint", 88, 11); b.hint(86, "Some platforms are only words. Scan before you jump!");
    b.ghost(91, 10, 3); b.plat(91, 13, 3); b.ghost(96, 14, 3); b.plat(96, 11, 3); b.ghost(101, 9, 3); b.plat(101, 13, 3); b.sparks(91, 12, 12, 1);
    b.solid(106, 14, 31, 3); b.card("b-school", 109, 14); b.mon("ai-text", 103, 7);
    b.post("b-post3", 121, 7, { slots: [[[113, 11], [120, 11], [127, 11]], [[116, 8], [124, 8]]] });
    b.gate(133, 14, ["b-post3", "b-school"]);

    b.ground(137, 62, 30); b.put("checkpoint", 141, 30); b.sparks(138, 29, 5); b.mon("crowd", 151, 30);
    b.lift(158, 29, 3, 0, -8, 5); b.plat(162, 21, 5); b.card("b-msg", 164, 21); b.sparks(162, 21, 5); b.crate(168, 28, 2, 2);
    b.post("b-post2", 180, 30); b.plat(172, 27, 4); b.plat(177, 24, 4); b.card("b-study", 179, 24); b.hoot(188); b.gate(194, 30, ["b-post2", "b-msg", "b-study", "hoot"]);

    b.put("checkpoint", 196, 30); b.solid(203, 33, 3, 1); b.pad(204, 33); b.sparks(205, 28, 6, 2); b.solid(212, 29, 6, 2); b.card("b-nothosp", 215, 29);
    b.solid(221, 32, 3, 1); b.pad(222, 32); b.solid(228, 26, 9, 2); b.mon("rage", 234, 26); b.card("b-doctor", 231, 26); b.sparks(228, 26, 8);
    b.lens(239, 27, 3); b.lens(244, 29, 3); b.mon("ai-text", 243, 23); b.solid(249, 30, 8, 8); b.card("b-counters", 252, 30); b.gate(255, 30, ["b-nothosp", "b-doctor", "b-counters"]);

    b.ground(257, 63, 30); b.put("checkpoint", 257, 30); b.hype(269, 30); b.gate(281, 30, ["hype"]); b.put("terminal", 284, 30); b.gate(287, 30, ["trace"]);
    b.solid(319, 0, 1, 38); b.plat(292, 26, 4); b.plat(312, 26, 4); b.boss(289, 30);
  } },

  // Case 3: a street in a storm. The tide rises, threads are rides, and something big is behind you.
  brain: { w: 320, h: 24, row: 17, water: 23, tide: 5, make(b) {
    b.ground(0, 13, 17); b.put("student3", 7, 17); b.hint(8, "The water rises and falls. Get on the car roofs!");
    b.ground(13, 31, 20); b.crate(18, 17, 3, 3); b.crate(26, 17, 4, 3); b.crate(36, 17, 3, 3); b.sparks(18, 15, 20, 2); b.plat(30, 14, 4); b.plat(27, 11, 3); b.card("c-study", 28, 11); b.mon("ai-image", 37, 17, { look: "heart" });
    b.ground(44, 24, 17); b.post("c-post2", 60, 17); b.sparks(48, 16, 8); b.ground(68, 8, 15); b.gate(70, 15, ["c-post2", "c-study"]);

    b.put("checkpoint", 72, 15); b.hint(71, "Trail Vision! Jump onto a thread and ride it.");
    b.ride(76, 12.5, 93, 13); b.sparks(79, 12, 12); b.ground(94, 27, 17); b.post("c-post1", 106, 17, { homeX: 114 }); b.plat(100, 14, 4); b.plat(104, 11, 4); b.card("c-faq", 106, 11); b.hoot(109); b.gate(118, 17, ["c-post1", "c-faq", "hoot"]);

    b.put("checkpoint", 120, 17); b.ground(121, 11, 17); b.chase(126, 192); b.hint(120, "Uh, do not look behind you. RUN!");
    b.ground(135, 12, 17); b.crate(141, 15, 2, 2); b.sparks(137, 14, 8, 1); b.ground(147, 9, 15); b.plat(158, 13, 3); b.ground(163, 10, 17); b.spike(167, 16, 2); b.sparks(156, 12, 6, 1);
    b.ride(174, 14, 186, 14.5); b.ground(187, 16, 17); b.card("c-comment", 196, 17); b.gate(200, 17, ["c-comment"]);

    b.put("checkpoint", 202, 17); b.ground(203, 46, 17); b.card("c-learn", 208, 17); b.mon("rush", 228, 17); b.post("c-post4", 219, 17); b.plat(212, 14, 4); b.lens(217, 12, 3); b.plat(222, 10, 5); b.card("c-tutor", 224, 10); b.crate(230, 15, 2, 2); b.spike(232, 16, 3);
    b.mon("recycled", 238, 17, { homeX: 242 }); b.plat(236, 14, 4); b.lens(241, 12, 3); b.card("c-unsure", 242, 12); b.post("c-post3", 246, 17, { look: "checkpoint" }); b.gate(249, 17, ["c-post4", "c-post3", "c-learn", "c-tutor", "c-unsure"]);

    b.ground(249, 71, 17); b.put("checkpoint", 252, 17); b.hype(265, 17); b.gate(278, 17, ["hype"]); b.put("terminal", 282, 17); b.gate(286, 17, ["trace"]); b.solid(319, 0, 1, 24); b.plat(292, 13, 4); b.plat(312, 13, 4); b.boss(289, 17);
  } }
};

// ---------------------------------------------------------------- moving and hitting things
const tile = (x, y) => x < 0 || x >= lvl.w ? 1 : y < 0 ? (lvl.tiles[x] === 7 ? 7 : 0) : y >= lvl.h ? 0 : lvl.tiles[y * lvl.w + x];
const solid = t => t === 1 || t === 2 || t === 7;
const oneWay = (t, x, y) => t === 3 || (t === 6 && lvl.lit[y * lvl.w + x] > time);

function moveX(e, d) {
  e.x += d; e.wall = 0;
  const s = Math.sign(d), tx = Math.floor((e.x + s * e.w / 2) / T);
  for (let ty = Math.floor((e.y - e.h) / T); ty <= Math.floor((e.y - 1) / T); ty++)
    if (s && solid(tile(tx, ty))) { e.x = s > 0 ? tx * T - e.w / 2 - .01 : (tx + 1) * T + e.w / 2 + .01; e.vx = 0; e.wall = s; return; }
}
function moveY(e, d) {
  const old = e.y; e.y += d; e.ground = false;
  const a = Math.floor((e.x - e.w / 2) / T), b = Math.floor((e.x + e.w / 2) / T);
  if (d >= 0) {
    const ty = Math.floor(e.y / T);
    for (let tx = a; tx <= b; tx++) {
      const t = tile(tx, ty);
      if (solid(t) || (oneWay(t, tx, ty) && old <= ty * T + .5 && !(e.drop > 0))) { e.y = ty * T; e.vy = 0; e.ground = true; return; }
    }
  } else {
    const ty = Math.floor((e.y - e.h) / T), hits = [];
    for (let tx = a; tx <= b; tx++) if (solid(tile(tx, ty))) hits.push(tx);
    if (!hits.length) return;
    // brushing a corner slides you around it instead of stopping the jump
    if (e === hero && hits.length === 1 && a !== b) {
      const push = hits[0] === a ? (a + 1) * T + e.w / 2 + .01 - e.x : b * T - e.w / 2 - .01 - e.x;
      if (Math.abs(push) < 6) { e.x += push; return; }
    }
    e.y = (ty + 1) * T + e.h; e.vy = 0;
  }
}
const touching = (a, b, pad = 0) => Math.abs(a.x - b.x) < (a.w + b.w) / 2 + pad && a.y > b.y - b.h - pad && b.y > a.y - a.h - pad;

function burst(x, y, n, color, speed = 120, size = 2, g = 300) {
  for (let i = 0; i < n; i++) { const a = rnd(0, 7), v = rnd(.3, 1) * speed; parts.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 30, t: rnd(.25, .7), color, size, g }); }
}
const pop = (s, x, y, color = C.text, size = 9) => pops.push({ s, x, y, t: 1, color, size });
const shock = (x, y, color, r = 60) => parts.push({ ring: r, x, y, vx: 0, vy: 0, g: 0, t: .4, life: .4, color });
const jolt = (stop, amount) => { freeze = Math.max(freeze, stop); shake = Math.max(shake, amount); };
const say = (s, secs = 5) => { hoot.s = s; hoot.t = secs; };

function newHero(x, y) {
  hero = { x, y, w: 10, h: 24, vx: 0, vy: 0, face: 1, hp: 5, sparks: 0, hurts: 0, coyote: 0, dash: 0, dashCd: 0, air: true, inv: 0, stun: 0, scan: 0, throwT: 0, drop: 0, squash: 0, safe: { x, y }, trail: [], ride: null };
}

function stepHero(dt) {
  const h = hero;
  for (const k of ["coyote", "dash", "dashCd", "inv", "stun", "scan", "throwT", "drop"]) h[k] = Math.max(0, h[k] - dt);
  h.squash = lerp(h.squash, 0, 1 - Math.exp(-12 * dt));
  const dir = h.stun || h.win ? 0 : (held.right ? 1 : 0) - (held.left ? 1 : 0);
  if (dir && !h.dash) h.face = dir;

  // riding a thread back towards its start
  if (h.ride) {
    const r = h.ride, len = Math.hypot(r.x2 - r.x1, r.y2 - r.y1);
    h.k += 250 * dt / len; h.x = lerp(r.x1, r.x2, h.k); h.y = lerp(r.y1, r.y2, h.k) + 26;
    if (Math.random() < .4) burst(h.x, h.y - 26, 1, C.cyan, 60, 2, 0);
    if (h.k >= 1 || tap.jump) { tap.jump = 0; h.ride = null; h.rideCd = .3; h.vx = 190; h.vy = -250; h.air = true; Sound.play("jump"); }
    return;
  }
  h.rideCd = Math.max(0, (h.rideCd || 0) - dt);
  for (const r of lvl.rides) {
    const k = (h.x - r.x1) / (r.x2 - r.x1);
    if (has("trail") && !h.rideCd && !h.ground && k > -.04 && k < .85 && Math.abs(h.y - 26 - lerp(r.y1, r.y2, k)) < 9) { h.ride = r; h.k = Math.max(k, 0); h.dash = 0; h.vx = h.vy = 0; Sound.play("dash"); return; }
  }

  if (tap.dash > 0 && !h.dashCd && h.air && !h.stun && !h.win) {
    if (boss?.open && !dir) h.face = Math.sign(boss.x - h.x) || 1;   // a stunned boss is easy to aim at
    tap.dash = 0; h.dash = .17; h.dashCd = .38; h.air = false; h.vy = 0; h.squash = -.25;
    Sound.play("dash"); burst(h.x - h.face * 8, h.y - 10, 8, C.cyan, 90, 2, 0);
  }
  if (tap.scan > 0 && !h.scan && !h.stun && !boss) { tap.scan = 0; scan(); }

  if (h.dash) { h.vx = h.face * 330; h.vy = 0; h.trail.push({ x: h.x, y: h.y, face: h.face, t: .25 }); }
  else {
    const top = 132, power = (h.ground ? 1100 : 800) * dt;
    if (dir) h.vx += clamp(dir * top - h.vx, -power * (h.vx * dir < 0 ? 1.8 : 1), power * (h.vx * dir < 0 ? 1.8 : 1));
    else h.vx -= clamp(h.vx, -power, power);
    // Holding jump goes higher. Gravity is softer at the top, so you can aim.
    const g = h.vy < 0 ? (held.jump || h.flung ? 900 : 2100) : 1250;
    h.vy = Math.min(h.vy + g * (Math.abs(h.vy) < 45 && held.jump ? .55 : 1) * dt, 400);
  }
  if (h.vy >= 0) h.flung = false;

  const was = h.ground, fall = h.vy;
  if (tap.jump > 0 && !h.stun && !h.win && (h.ground || h.coyote)) {
    if (held.down && oneWay(tile(Math.floor(h.x / T), Math.floor(h.y / T)), Math.floor(h.x / T), Math.floor(h.y / T))) { h.drop = .18; }
    else { h.vy = -335; h.squash = -.25; h.dash = 0; Sound.play("jump"); burst(h.x, h.y, 5, "#b9b3dd", 50); }
    tap.jump = 0; h.coyote = 0; h.ground = false; h.lift = null;
  } else if (tap.jump > 0 && h.again && !h.stun && !h.win) {   // one more jump in the air
    tap.jump = 0; h.again = false; h.vy = -315; h.dash = 0; h.squash = -.25; Sound.play("jump"); burst(h.x, h.y, 10, C.cyan, 80);
  }
  moveX(h, h.vx * dt); moveY(h, h.vy * dt);
  // moving platforms carry you
  for (const l of lvl.lifts) if (h.vy >= 0 && !h.drop && Math.abs(h.x - l.x - l.w / 2) < l.w / 2 + 5 && h.y >= l.y - 1 && h.y - h.vy * dt <= l.y + 5) { h.y = l.y; h.vy = 0; h.ground = true; moveX(h, l.mx); h.y = l.y; }
  for (const p of lvl.pads) if (h.vy >= 0 && Math.abs(h.x - p.x) < 15 && h.y > p.y - 8 && h.y < p.y + 2) { h.vy = -490; h.flung = true; h.ground = false; h.air = true; p.t = .3; h.squash = -.4; Sound.play("jump"); burst(p.x, p.y, 10, C.pink); }

  if (h.ground) {
    if (!was && fall > 150) { h.squash = Math.min(.3, fall / 1200); Sound.play("land"); burst(h.x, h.y, 6, "#b9b3dd", 60); }
    h.coyote = .1; h.again = true; if (!h.dash) h.air = true;
    const tx = Math.floor(h.x / T), ty = Math.floor(h.y / T), firm = x => [1, 2, 3].includes(tile(x, ty)) && tile(x, ty - 1) !== 4;
    if (firm(tx) && firm(tx - 1) && firm(tx + 1) && h.y < highWater() && !lvl.chase?.x) h.safe = { x: tx * T + 8, y: h.y };
  }
  for (const s of h.trail) s.t -= dt;
  h.trail = h.trail.filter(s => s.t > 0);

  const spikeAt = [-4, 4].some(o => tile(Math.floor((h.x + o) / T), Math.floor((h.y - 3) / T)) === 4);
  if (spikeAt || h.y > waterLine() + 12 || h.y > lvl.h * T + 30) fall_();
}

const highWater = () => lvl.water ? (lvl.water - lvl.tide) * T : 1e9;
const waterLine = () => {
  if (!lvl.water) return 1e9;
  if (!lvl.tide) return lvl.water * T;
  const p = time % 10;                                 // 5 s low, then up, high for 2 s, down
  return lvl.water * T - lvl.tide * T * (p < 5 ? 0 : p < 6.5 ? ease((p - 5) / 1.5) : p < 8.5 ? 1 : 1 - ease((p - 8.5) / 1.5));
};

/** Spikes, water and holes cost a heart and put you back on the last safe spot. With Rewind they are free. */
function fall_() {
  if (wipe) return;
  Sound.play("hurt"); burst(hero.x, hero.y - 10, 20, C.red); shake = 6; hero.stun = 1;
  if (has("rewind")) pop("REWIND", hero.x, hero.y - 30, C.cyan); else { hero.hp--; hero.hurts++; }
  fadeTo(() => hero.hp > 0 ? backTo(hero.safe) : reborn());
}
function backTo(p) { Object.assign(hero, { x: p.x, y: p.y, vx: 0, vy: 0, stun: 0, dash: 0, ride: null, inv: 1.5 }); shots = []; if (lvl.chase) lvl.chase.x = null; snapCam(); }
function reborn() {
  hero.hp = 5; backTo(save.run.cp); hero.safe = { ...save.run.cp };
  for (const m of lvl.mons) if (m.type !== "boss" && !m.of) { m.x = m.home.x; m.y = m.home.y; m.st = "idle"; m.tm = 1; m.open = false; }
  if (boss) { hero.x = lvl.arena.x + 60; boss.script = talk(boss); boss.open = false; lvl.things = lvl.things.filter(t => t.kind !== "pack"); }
}
function hurt(from = hero.x) {
  const h = hero;
  if (h.inv || h.dash || h.win || wipe) return;
  h.hp--; h.hurts++; h.inv = 1.4; h.stun = .25; h.ride = null; h.vx = Math.sign(h.x - from || -h.face) * 170; h.vy = -190; h.ground = false;
  Sound.play("hurt"); jolt(.09, 7); burst(h.x, h.y - 12, 14, C.red);
  if (h.hp <= 0) fadeTo(reborn);
}
function fadeTo(fn) { wipe = { t: 0, fn }; }

function scan() {
  const r = has("lens") ? 130 : 85, x = hero.x, y = hero.y - 12;
  let found = false;
  hero.scan = .7; hero.scanning = .3; Sound.play("scan"); shock(x, y, C.cyan, r); lvl.flash = time + 2.6;
  for (let ty = Math.floor((y - r) / T); ty < (y + r) / T; ty++) for (let tx = Math.floor((x - r) / T); tx < (x + r) / T; tx++)
    if (tx >= 0 && tx < lvl.w && ty >= 0 && ty < lvl.h && Math.hypot(tx * T + 8 - x, ty * T + 8 - y) < r) { lvl.lit[ty * lvl.w + tx] = time + 7; found ||= tile(tx, ty) === 5 || tile(tx, ty) === 6; }
  for (const m of [...lvl.mons]) if (AI[m.type].scanned && Math.hypot(m.x - x, m.y - 12 - y) < r + 10) { AI[m.type].scanned(m); found = true; }
  const near = kind => lvl.things.some(o => o.kind.startsWith(kind) && Math.abs(o.x - x) < 110);
  if (near("student")) {
    if (!lvl.asked) { lvl.asked = time; Sound.play("right"); say("So nobody checked! Go right. Find the posts and where they came from.", 8); }
  } else if (!found && !near("terminal")) pop("Nothing to check here", x, y - 24, C.dim, 8);
}

// ---------------------------------------------------------------- monsters: each trick is beaten the way it is beaten in real life
const FLY = new Set(["expert", "ai-text"]);
function spawn(type, at, more = {}) {
  const m = { type, ...at, w: 18, h: 20, vx: 0, vy: 0, face: -1, home: { ...at }, st: "idle", tm: 1, open: false, flash: 0, cool: 0, hp: more.node ? 3 : 2, scale: 1, ...more };
  if (more.homeX) m.home.x = more.homeX * T + 8;
  m.max = m.hp; lvl.mons.push(m); AI[type].born?.(m);
  return m;
}
const ahead = (m, d) => { const x = Math.floor((m.x + d * 12) / T), y = Math.floor((m.y + 2) / T); return solid(tile(x, y)) || tile(x, y) === 3; };
const walk = (m, v, dt) => { if (v) m.face = Math.sign(v); if (m.ground && !ahead(m, Math.sign(v))) v = 0; m.vx = v; return v; };

const AI = {
  rush: {
    tip: "It charges. Jump over it, then dash into it when it is dizzy.",
    step(m, dt, dx, dy) {
      if (m.st === "idle") { walk(m, Math.sin(time + m.home.x) * 30, dt); if (m.tm <= 0 && Math.abs(dx) < 170 && Math.abs(dy) < 40) { m.st = "wind"; m.tm = .6; m.face = Math.sign(dx); pop("NOW!", m.x, m.y - 28, C.red); } }
      else if (m.st === "wind") { m.vx = 0; m.jitter = 2; if (m.tm <= 0) { m.st = "charge"; m.tm = 1.2; Sound.play("dash"); } }
      else if (m.st === "charge") {
        const v = walk(m, m.face * 265, dt); if (Math.random() < .3) burst(m.x, m.y, 1, C.red, 40);
        if (m.wall || !v || m.tm <= 0) { if (m.wall) { shake = Math.max(shake, 5); burst(m.x + m.face * 10, m.y - 8, 10, C.yellow); Sound.play("land"); } m.st = "dizzy"; m.open = true; m.tm = 2.4; m.wall = 0; }
      } else { m.vx *= .95; if (m.tm <= 0) { m.st = "idle"; m.open = false; m.tm = .5; } }
    },
    hit(m) { m.tm = .9; },
    look: m => m.open ? "stunned" : m.st === "idle" ? "move" : "attack"
  },

  rage: {
    tip: "Hitting it makes it angrier. Stop attacking and let it calm down.",
    born(m) { m.anger = 1; m.calm = 0; m.hp = m.max = m.node ? 2 : 1; },
    step(m, dt, dx) {
      m.scale = lerp(m.scale, m.open ? .85 : .8 + m.anger * .28, dt * 8); m.w = 18 * m.scale; m.h = 20 * m.scale;
      if (m.open) { m.vx *= .9; if (m.tm <= 0) { m.open = false; m.calm = 0; m.anger = 1; } return; }
      if (Math.abs(dx) < 220) m.calm += dt / (Math.abs(hero.vx) < 10 ? 2.6 : 4.2);
      if (m.ground) { m.vx *= .8; if (m.tm <= 0 && Math.abs(dx) < 220) { m.vy = -190 - m.anger * 22; m.vx = Math.sign(dx) * (45 + m.anger * 22); m.face = Math.sign(dx); m.tm = 1.15 - m.anger * .15; m.ground = false; } }
      if (m.calm >= 1) { m.open = true; m.tm = 4; m.vx = 0; pop("calm", m.x, m.y - 30, C.green); shock(m.x, m.y - 10, C.green, 30); }
    },
    blocked(m) { m.anger = Math.min(4, m.anger + 1); m.calm = 0; pop("ANGRIER!", m.x, m.y - 30, C.red); burst(m.x, m.y - 10, 12, C.red); },
    hit(m) { m.open = false; m.calm = 0; m.anger = 1; m.tm = .8; },
    look: m => m.open ? "stunned" : m.ground ? "move" : "attack"
  },

  expert: {
    tip: "No name, no proof. Scan it to take off the mask.",
    step(m, dt, dx, dy) {
      if (m.open) { if (m.tm <= 0) { m.open = false; m.tm = 1; } return; }
      m.x = m.home.x + Math.sin(time * .8) * 42; m.y += (m.home.y + Math.sin(time * 2) * 8 - m.y) * dt * 4; m.face = Math.sign(dx);
      if (m.tm <= 0 && Math.hypot(dx, dy) < 190) { m.tm = 2.1; m.st = "throw"; const d = Math.hypot(dx, dy); shoot(m.x, m.y - 12, dx / d * 105, dy / d * 105, "paper"); }
    },
    scanned(m) { if (!m.open) { m.open = true; m.tm = 3.6; m.vy = -80; pop("Who are you?", m.x, m.y - 30, C.cyan); burst(m.x, m.y - 14, 12, C.yellow); } },
    look: m => m.open ? "stunned" : m.tm > 1.7 ? "attack" : "move"
  },

  crowd: {
    tip: "Only one is the original. It always moves first. The copies follow.",
    born(m) { m.slots = [-2, -1, 0, 1, 2]; m.slot = 2; m.copies = m.slots.filter(s => s).map(s => spawn("copy", { x: m.x + s * 34, y: m.y }, { of: m, slot: s + 2, hp: 1, node: null, look: null })); m.beat = 0; m.phase = 0; },
    step(m, dt, dx) {
      // the group hops together, but the original starts a moment earlier
      if (Math.abs(dx) > 260 && m.ground) { m.vx = 0; return; }
      m.beat += dt; m.open = true; m.harm = true;
      if (m.ground && m.beat > 1.7) { m.beat = 0; m.vy = -200; m.ground = false; m.dir = Math.sign(dx) || 1; m.vx = m.dir * 38; }
      if (m.ground) m.vx = 0;
    },
    hit(m) {
      const c = m.copies.pop(); if (c) remove(c, C.pink);
      for (const x of m.copies) { const swap = x.x; if (Math.random() < .5) { x.x = m.x; m.x = swap; } }  // shuffle
      burst(m.x, m.y - 10, 20, C.pink); m.beat = 0;
    },
    scanned(m) { m.show = time + 2; },
    dead(m) { m.copies.forEach((c, i) => setTimeout(() => lvl.mons.includes(c) && remove(c, C.pink), 120 + i * 110)); },
    look: m => m.ground ? "move" : "attack"
  },
  copy: {
    step(m, dt) {
      const o = m.of, want = 1 + (m.slot % 5) * .04;
      if (o.vy < -190 && !m.due) m.due = .28 * want;
      if (m.due) { m.due -= dt; if (m.due <= 0) { m.due = 0; m.vy = -200; m.vx = o.dir * 38; m.ground = false; } }
      if (m.ground) m.vx = clamp((o.x + (m.slot - 2) * 34 - m.x) * .6, -22, 22);
      m.harm = true;
    },
    blocked(m) { pop("just a copy", m.x, m.y - 26, C.dim); burst(m.x, m.y - 10, 8, C.pink); },
    look: m => m.ground ? "move" : "attack"
  },

  recycled: {
    tip: "Hit it and it jumps back to where it started. Catch it there.",
    born(m) { m.hp = m.max = 2; m.marked = true; },
    step(m, dt, dx) {
      if (m.open) { m.vx = 0; if (m.tm <= 0) { m.open = false; m.tm = .6; } return; }
      const far = m.x - m.home.x;
      if (Math.abs(far) > 150) m.face = -Math.sign(far); else if (Math.abs(dx) < 200 && m.tm <= 0) { m.face = Math.sign(dx); m.tm = .7; }
      if (!walk(m, m.face * 88, dt) || m.wall) { m.face *= -1; m.wall = 0; }
      if (m.ground && Math.random() < dt * .7) { m.vy = -210; m.ground = false; }
    },
    blocked(m) {
      for (let k = 0; k < 1; k += .06) burst(lerp(m.x, m.home.x, k), m.y - 12, 1, C.cyan, 20, 2, 0);
      pop("BACK TO THE START", m.home.x, m.home.y - 34, C.cyan); m.x = m.home.x; m.y = m.home.y; m.open = true; m.tm = 2.3; m.vx = m.vy = 0; m.cool = .3; Sound.play("trace");
    },
    hit(m) { m.open = false; m.tm = .7; m.vy = -200; },
    look: m => m.open ? "stunned" : "move"
  },

  "ai-image": {
    tip: "Nobody took that picture. Scan anything you are not sure about.",
    born(m) { m.hidden = true; m.harmless = true; m.hp = m.max = 2; },
    step(m, dt, dx) {
      if (m.hidden) { m.vx = 0; if (touching(m, hero, -2)) { AI[m.type].show(m); hurt(m.x); } return; }
      m.open = true;
      if (m.tm > 1) { m.vx = 0; return; }             // confused for a moment after the scan
      m.harm = true; m.face = Math.sign(dx) || 1; if (Math.abs(dx) < 220) { if (!walk(m, m.face * 78, dt)) m.vx = 0; } else m.vx = 0;
      if (m.ground && m.tm <= 0) { m.vy = -215; m.ground = false; m.tm = .95; }
    },
    show(m) { m.hidden = m.harmless = false; m.tm = 2.2; burst(m.x, m.y - 12, 24, C.pink); Sound.play("wrong"); shake = 4; meet(m); },
    scanned(m) { if (m.hidden) { AI[m.type].show(m); pop("Taken by: nobody", m.x, m.y - 32, C.cyan); } },
    blocked(m) { if (m.hidden) AI[m.type].show(m); },
    look: m => m.tm > 1 ? "stunned" : m.ground ? "move" : "attack"
  },

  "ai-text": {
    tip: "Some of those platforms are not there. Scan before you jump.",
    born(m) { m.open = true; AI[m.type].type(m); },
    type(m) {                                         // writes new platforms: one real one on each floor, always within a jump
      let last;
      for (const row of m.slots || []) { const ok = row.filter(([x]) => !last || Math.abs(x - last) < 6), real = row.indexOf(ok[Math.floor(rnd(0, ok.length))]); last = row[real][0]; row.forEach(([x, y], i) => { for (let j = 0; j < 4; j++) { lvl.tiles[y * lvl.w + x + j] = i === real ? 3 : 5; lvl.lit[y * lvl.w + x + j] = 0; } burst((x + 2) * T, y * T, 8, C.cyan, 60, 2, 0); }); }
    },
    step(m, dt, dx, dy) {
      m.x = m.home.x + Math.sin(time * .9) * (m.slots ? 26 : 14); m.y = m.home.y + Math.sin(time * 1.7) * 7; m.face = Math.sign(dx);
      if (m.tm <= 0 && Math.hypot(dx, dy) < 200) { m.tm = 2; shoot(m.x, m.y + 14, rnd(-40, 40), 45, "word"); }
    },
    hit(m) { AI[m.type].type(m); pop("[source: trust me]", m.x, m.y - 30, C.cyan); },
    look: m => m.tm > 1.5 ? "attack" : "move"
  },

  cynic: {
    tip: "It turned off the lights. Scan to see what is real.",
    step(m, dt, dx, dy) {
      const near = Math.hypot(dx, dy) < 230;
      if (m.open) { m.vx = 0; if (m.tm <= 0) m.open = false; return; }
      if (near) lvl.dark = Math.min(1, lvl.dark + dt * 3);
      walk(m, near ? Math.sign(dx) * 52 : 0, dt);
      if (m.ground && near && m.tm <= 0) { m.tm = 1.6; m.vy = -230; m.vx *= 2; m.ground = false; }
    },
    scanned(m) { if (!m.open) { m.open = true; m.tm = 2.4; pop("Too bright!", m.x, m.y - 30, C.yellow); } },
    hit(m) { m.tm = Math.min(m.tm, 1); },
    look: m => m.open ? "stunned" : "move"
  },

  boss: { look: b => b.look, step: () => {}, hit() { shake = 8; }, dead: b => bossDown(b) }
};

function shoot(x, y, vx, vy, kind, more) { shots.push({ x, y, vx, vy, kind, w: 8, h: 8, t: 6, g: 0, ...more }); }

function strike(m) {                                   // the hero's dash, or a jump on the head, meets a monster
  if (m.cool > 0) return;
  const dir = hero.dash ? hero.face : Math.sign(m.x - hero.x);
  m.cool = .22;
  if (m.open) {
    m.hp--; m.flash = .12; m.vx = dir * 90; jolt(m.hp > 0 ? .07 : .13, m.hp > 0 ? 5 : 9); Sound.play("hit");
    burst(m.x, m.y - 12, 14, C.yellow, 170); shock(m.x, m.y - 12, C.text, 22);
    Object.assign(hero, { air: true, dashCd: m.cool, inv: Math.max(hero.inv, .35) });   // no dash until it can be hit again, or a quick second dash flies right through
    if (hero.dash) { hero.dash = 0; hero.vx = -dir * 70; hero.vy = -180; hero.flung = true; }
    if (m.hp <= 0) beat(m); else AI[m.type].hit?.(m);
  } else {
    jolt(.04, 3); Sound.play("land"); burst((m.x + hero.x) / 2, m.y - 12, 6, C.dim);
    hero.dash = 0; hero.vx = -dir * 200; hero.vy = -130; hero.inv = Math.max(hero.inv, .4); hero.air = true;
    AI[m.type].blocked?.(m);
  }
}
function remove(m, color) { lvl.mons = lvl.mons.filter(x => x !== m); burst(m.x, m.y - 12, 26, color, 190, 3); shock(m.x, m.y - 12, color, 40); Sound.play("hit"); }
function beat(m) {
  AI[m.type].dead?.(m);
  if (m.type === "boss") return;
  remove(m, C.green);
  parts.push({ sprite: m.type, x: m.x, y: m.y, vx: hero.face * 60, vy: -170, g: 500, t: .9, life: .9 });
  const t = DATA.tactics.find(t => t.id === m.type);
  toast = { title: `${t.name} beaten`, s: `${t.trick} ${t.counter}`, t: 6 };
  if (m.node) collect(m.node.id, m); else if (hero.hp < 5 && Math.random() < .5) lvl.things.push({ kind: "heart", x: m.x, y: m.home.y });
}
const met = new Set();
function meet(m) { if (AI[m.type].tip && !met.has(m.type)) { met.add(m.type); say(AI[m.type].tip, 7); } }

function stepMons(dt) {
  lvl.dark = Math.max(0, lvl.dark - dt * 1.2);
  for (const m of [...lvl.mons]) {
    const dx = hero.x - m.x, dy = hero.y - m.y;
    m.flash -= dt; m.cool -= dt; m.tm -= dt; m.jitter = 0;
    if (m.type !== "boss" && (Math.abs(dx) > 420 || Math.abs(dy) > 320)) continue;
    if (!m.hidden && Math.abs(dx) < 170 && Math.abs(dy) < 90) meet(m);
    AI[m.type].step(m, dt, dx, dy);
    if (m.type !== "boss" && !(FLY.has(m.type) && !(m.type === "expert" && m.open))) {
      m.vy = Math.min(m.vy + 700 * dt, 380); moveX(m, m.vx * dt); moveY(m, m.vy * dt);
      if (m.y > lvl.h * T) { m.x = m.home.x; m.y = m.home.y - 4; m.vy = 0; }
    }
    if (m.hidden || hero.win) continue;
    if (touching(m, hero, hero.dash ? 5 : -3)) {
      if (hero.dash) strike(m);
      else if (hero.vy > 60 && hero.y < m.y - m.h * .45 && m.type !== "boss") { strike(m); hero.vy = -250; hero.flung = true; }
      else if ((m.harm || !m.open) && !m.harmless && m.cool <= 0) hurt(m.x);
    }
  }
}

// ---------------------------------------------------------------- collecting: cards, gates, HOOT
function collect(id, from) {
  done.add(id); save.run.done = [...done]; store();
  if (from) parts.push({ fly: "card-post", x: from.x, y: from.y - 10, t: .8, life: .8, vx: 0, vy: 0, g: 0 });
  const posts = lvl.kase.nodes.filter(n => n.kind === "post");
  lvl.rumorGoal = 1 - .5 * posts.filter(n => done.has(n.id)).length / posts.length;
  openGates();
}
function openGates(quiet) {
  for (const g of lvl.gates) if (!g.open && g.need.every(id => done.has(id))) {
    g.open = true;
    for (let y = 0; y < g.row; y++) lvl.tiles[y * lvl.w + g.x] = 0;
    if (!quiet) { pop("OPEN", g.x * T + 8, g.row * T - 50, C.green, 12); burst(g.x * T + 8, g.row * T - 20, 30, C.green); shake = Math.max(shake, 4); Sound.play("right"); }
  }
}
// Everything is made up for the game. Every card says so, so that nobody takes a fictional study for a real one.
const madeUp = n => n.url?.startsWith("papers/") ? "Fictional study created for this game" : n.url?.startsWith("news/") ? "Fictional article created for this game" : "Made up for this game";
const sourceLink = n => `<small class="fictional">${madeUp(n)}${n.person ? `. ${esc(n.person.name)} is a fictional person` : ""}.</small>` + (n.url ? `<a href="${esc(n.url)}" target="_blank" rel="noopener">${n.url.startsWith("news/") ? "Open the article" : "Open the study"} (PDF)</a>${n.via ? `<small>Reported by ${esc(n.via)}, a fictional newspaper</small>` : ""}` : "");
const cardHtml = n => `<div class="card">${icon("card-" + n.kind, 24, 28)}<h2>${esc(n.who)}, ${n.year}</h2><p>${esc(n.text)}</p>${n.quote ? `<q>${esc(n.quote)}</q>` : ""}${sourceLink(n)}</div>`;

async function takeCard(t) {
  lvl.things = lvl.things.filter(x => x !== t);
  Sound.play("card"); burst(t.x, t.y - 10, 24, C.green); shock(t.x, t.y - 10, C.green, 40);
  scene = "wait";                                     // the game stands still between the questions
  await firstQuestion();
  if (lvl.kase.search.card === t.id) await findSource();
  const study = DATA.reads?.[t.id], unread = study && !done.has("read-" + study);
  const pick = await panel(`<small>SOURCE CARD FOUND</small>${cardHtml(t.node)}<div class="row">${unread ? `<button value="read" autofocus>Read the study itself</button><button>Take it</button>` : `<button autofocus>Take it</button>`}</div>`);
  if (pick === "read") await readPaper(study);
  await questions(t.id);
  scene = "play";
  collect(t.id, null);
}

/** Step 1 comes after talking to the student, or at the first card for everybody who ran past. */
async function firstQuestion() {
  if (done.has("ask") || !lvl.kase.questions.some(q => q.at === "ask")) return;
  const before = scene;
  scene = "wait"; await questions("ask"); scene = before; collect("ask");
}
const stepName = nr => `STEP ${nr} OF 5: ${DATA.steps[nr - 1].name}`;

/** Good search words bring up the right study. Bad ones do not. */
async function findSource() {
  const s = lvl.kase.search;
  for (let note = s.task; ;) {
    const i = await panel(`<small>${s.paper ? stepName(2) : "FIND THE SOURCE"}</small><div class="talk"><p>${esc(note)}</p></div>${s.options.map((o, i) => `<button value="${i}">${esc(o)}</button>`).join("")}`);
    if (!s.paper) { Sound.play(+i === s.answer ? "right" : "wrong"); note = s.results[i]; if (+i !== s.answer) continue; await panel(`<div class="talk good"><p>${esc(note)}</p></div><button autofocus>Ask them</button>`); return; }
    const found = (await askServer("papers", { shelf: lvl.kase.id, words: s.options[i] }))?.papers;
    if (!found) return;                               // no library: just take the card
    const id = await panel(`<small>STUDIES FOR “${esc(s.options[i].toUpperCase())}”</small><p class="small fictional">Fictional studies created for this game.</p><p>${esc(s.pick)}</p><div class="papers">${found.map(p => `<button value="${p.id}">${esc(p.title)} <small>${p.year}, ${esc(p.journal)}</small></button>`).join("")}</div>
      <div class="row"><button value="back" data-esc>Not here. Try other words</button></div>`);
    Sound.play(id === s.paper ? "right" : "wrong");
    if (id === s.paper) return checkPaper(id);
    note = id === "back" ? "Use words a scientist would use. What was tested, and how?" : "Not that one. Read the titles again, or try other words.";
  }
}

/** Step 3: the record of the study, from the graph. */
async function checkPaper(id) {
  const p = await askServer("paper", { id });
  if (!p) return;
  const more = (list, what) => `${list.length} other ${list.length > 1 ? "studies" : "study"} in this game ${what}, for example “${esc(list[0])}”.`;
  await panel(`<small>${stepName(3)}</small><h2>${esc(p.title)}</h2><p class="small fictional">Fictional study created for this game. Its people, places and journal are made up too.</p><div class="record"><b>Who?</b><span>${esc(p.author)}${p.authors > 1 ? ` and ${p.authors - 1} others` : ""}</span>
    ${p.place ? `<b>From?</b><span>${esc(p.place.name)}.${p.place.others.length ? ` ${more(p.place.others, "come from there too")}` : ""}</span>` : ""}
    <b>Where?</b><span>${esc(p.journal)}, ${p.year}. A journal, where other experts usually check a study first.</span>
    ${p.topic ? `<b>About?</b><span>${esc(p.topic.name)}. ${more(p.topic.others, p.topic.others.length > 1 ? "are about this too" : "is about this too")}</span>` : ""}
    ${p.used_by.length ? `<b>Used by?</b><span>${p.used_by.map(esc).join("<br>")}</span>` : ""}</div><button autofocus>Read it</button>`);
  await readPaper(id);
}

const SIDE = { SUPPORTS: ["YES", "good"], REFUTES: ["NO", "bad"], UNSURE: ["NOT SURE", ""] };
const sideTag = s => `<b class="side ${SIDE[s][1]}">${SIDE[s][0]}</b>`;

/** Step 4: open the study itself, at the sentence the evidence comes from, and read before and after it. */
async function readPaper(id) {
  for (let nr = ""; ;) {
    const r = await askServer("read", { paper: id, nr });
    if (!r) return;
    let text = esc(r.text);
    if (r.home && r.quote) text = text.replace(esc(r.quote), `<mark>${esc(r.quote)}</mark>`);
    const go = await panel(`<small>READ THE STUDY</small><h2>${esc(r.title)}</h2>
      <p class="small">${r.home ? "The marked sentence is the evidence. Read what comes before and after it." : r.part === "abstract" ? "Still the summary at the top of the study." : "Now you are in the study itself, not in a post about it."}</p>
      <div class="talk reading"><span class="small">${r.part === "abstract" ? "SUMMARY" : "FULL TEXT"} · PIECE ${r.nr + 1}</span><p>${text}</p></div>
      <p class="small fictional">Fictional study created for this game. <a href="${esc(r.pdf)}" target="_blank" rel="noopener">Open the whole study (PDF)</a></p>
      <div class="row">${r.before != null ? `<button value="${r.before}">◀ Before</button>` : ""}${r.after != null ? `<button value="${r.after}">After ▶</button>` : ""}<button value="done" autofocus>I read it</button></div>`);
    if (go === "done") break;
    nr = go;
  }
  done.add("read-" + id); save.run.done = [...done]; store();
  await crossCheck(id);
}

/** After one study: what do the other studies on the same idea say? */
async function crossCheck(id) {
  const r = await askServer("crosscheck", { paper: id });
  if (!r) return;
  const shown = r.others.slice(0, 4);
  const pick = await panel(`<small>CROSS-CHECK</small><h2>One study is not the end</h2>
    <p class="small">The idea: “${esc(r.idea)}”</p>
    <div class="list sides"><div>${sideTag(r.side)}<span><b>This study:</b> ${esc(r.found)}</span></div>
    ${shown.map(o => `<div>${sideTag(o.side)}<span>${esc(o.found)} <small>(${o.year})</small> <button class="mini" value="${esc(o.id)}">${o.full ? "Read it" : "Read the summary"}</button></span></div>`).join("")}</div>
    <p class="small">All of these are fictional studies created for this game. ${r.others.length > shown.length ? `And ${r.others.length - shown.length} more. ` : ""}${r.others.some(o => o.side !== r.side) ? "Other studies do not all agree. Compare them before you decide." : "Other studies point the same way. That makes it stronger, but keep checking."}</p>
    <button autofocus>Got it</button>`);
  if (pick) await readPaper(pick);                    // another study: read that one too
}

/** Questions at a card, or after the trace. The help gets smaller from case to case. */
async function questions(at) {
  const k = lvl.kase;
  for (const [i, q] of k.questions.entries()) {
    if (q.at != at) continue;                         // no card: after the trace
    const card = k.nodes.find(n => n.id === q.card), help = at ? "" : k.nr === 1 ? `<p class="small">Your card says: ${esc(card.text)}</p>` : k.nr === 2 ? `<p class="small">Think of this card: ${esc(card.who)}</p>` : "";
    const answer = await panel(`<small>${q.step ? stepName(q.step) : at ? "THINK" : "YOU DECIDE"}</small><h2>${at ? esc(q.ask) : `“${esc(q.ask)}”`}</h2>${help}<div class="${q.options.join("").length > 70 ? "list" : "row"}">${q.options.map(o => `<button value="${esc(o)}">${esc(o)}</button>`).join("")}</div>`);
    const r = await askServer("judge", { case: k.id, nr: i, answer });
    if (!r) continue;
    Sound.play(r.ok ? "right" : "wrong");
    if (r.ok) hero.hp = Math.min(5, hero.hp + 1);
    await panel(`<div class="talk ${r.ok ? "good" : "bad"}"><h2>${r.ok ? "Right!" : `Not quite: ${esc(r.answer)}`}</h2><p>${esc(r.why)}</p></div><button autofocus>Go on</button>`);
  }
}

async function hootMoment() {
  const h = lvl.kase.hoot, card = lvl.kase.nodes.find(n => n.id === h.card);
  hoot.glitch = true; Sound.play("wrong");
  const pick = await panel(`<div class="talk bad">${icon("hoot", 16, 16, "glitch")}<h2>HOOT, your AI helper, says:</h2><p>“${esc(h.says)}”</p></div><div class="row"><button value="trust">TRUST</button><button value="check" autofocus>CHECK</button></div>`);
  if (pick === "check") await panel(`<small>YOU OPEN THE SOURCE</small>${cardHtml(card)}<button autofocus>So HOOT was...</button>`);
  const good = pick === "check" || h.right;
  Sound.play(good ? "right" : "wrong");
  await panel(`<div class="talk ${good ? "good" : "bad"}">${icon("hoot", 16, 16, "talk")}<h2>${pick === "check" ? "Good check! +1 heart" : h.right ? "Lucky! You did not check" : "HOOT sounded so sure. -1 heart"}</h2><p>${esc(h.fix)}</p></div><button autofocus>Go on</button>`);
  hero.hp = clamp(hero.hp + (pick === "check" ? 1 : h.right ? 0 : -1), 1, 5); hoot.glitch = false;
  say(h.right ? "See? Sometimes I am right. Checking tells you when." : pick === "check" ? "Thanks. I can sound sure and still be wrong." : "Sorry! Next time, check me too.");
  collect("hoot");
}

function stepThings(dt) {
  const h = hero;
  for (const t of [...lvl.things]) {
    const dx = h.x - t.x, dy = h.y - 12 - (t.y - 8), d = Math.hypot(dx, dy);
    if (t.kind === "spark") {
      if (d < 34) { t.x += dx * dt * 9; t.y += dy * dt * 9; }        // sparks fly to you
      if (d < 12) {
        lvl.things.splice(lvl.things.indexOf(t), 1); h.sparks++; burst(t.x, t.y - 5, 4, C.yellow, 60);
        if (h.sparks % 30 === 0 && h.hp < 5) { h.hp++; pop("+1 heart", h.x, h.y - 34, C.pink); Sound.play("right"); }
      }
    } else if (d < 18 && box.hidden) {
      if (t.kind === "card") { takeCard(t); return; }
      if (t.kind === "heart") { lvl.things.splice(lvl.things.indexOf(t), 1); h.hp = Math.min(5, h.hp + 1); Sound.play("right"); burst(t.x, t.y - 8, 12, C.pink); }
      if (t.kind === "pack") { lvl.things.splice(lvl.things.indexOf(t), 1); chooseCard(); return; }
    }
    if (t.kind === "checkpoint" && !t.on && Math.abs(dx) < 14 && Math.abs(dy) < 40) {
      lvl.things.forEach(o => { o.on = false; }); t.on = true;
      if (save.run.cp.x !== t.x) { h.hp = 5; pop("CHECKPOINT", t.x, t.y - 40, C.green, 11); Sound.play("right"); burst(t.x, t.y - 20, 24, C.green); }
      save.run.cp = { x: t.x, y: t.y }; store();
    }
    if (t.kind === "terminal" && !done.has("trace") && Math.abs(dx) < 22 && Math.abs(dy) < 40 && h.scanning > 0) { startTrace(); return; }
  }
  h.scanning = Math.max(0, (h.scanning || 0) - dt);
  if (lvl.asked && time > lvl.asked + 2.5) firstQuestion();
  for (const n of lvl.hints) if (!n.used && h.x > n.x && h.x < n.x + 200) { n.used = true; say(n.s, 8); }
  if (!done.has("hoot") && h.x > lvl.hootX && done.has(lvl.kase.hoot.card) && h.ground && Math.abs(h.x - lvl.hootX) < 300 && box.hidden) hootMoment();
  for (const g of lvl.gates) if (!g.open && Math.abs(h.x - g.x * T) < 60 && Math.abs(h.y - g.row * T) < 60) {
    const left = lvl.kase.nodes.filter(n => missing(g).includes(n.id)), k = left.filter(n => n.kind === "post").length, c = left.length - k;
    if (k + c) say(`Locked. Still needed: ${[k && `${k} monster${k > 1 ? "s" : ""}`, c && `${c} card${c > 1 ? "s" : ""}`].filter(Boolean).join(" and ")}. Follow the arrow.`, 1);
  }
  if (lvl.arena && !boss && !done.has("boss") && done.has("trace") && h.x > lvl.arena.x + 40) startBoss();
}
const missing = g => g.need.filter(id => !done.has(id));
function nextGoal() {                                  // what the arrow points at: whatever the next gate still needs
  const g = lvl.gates.find(g => !g.open);
  if (!g) return null;
  for (const id of missing(g)) {
    const t = lvl.things.find(t => t.id === id) || lvl.mons.find(m => m.node?.id === id) || (id === "trace" && lvl.things.find(t => t.kind === "terminal")) || (id === "hype" && lvl.hype) || (id === "hoot" && done.has(lvl.kase.hoot.card) && { x: lvl.hootX + 10, y: hero.y });
    if (t) return t;
  }
}

function stepWorld(dt) {
  for (const l of lvl.lifts) { const k = .5 - .5 * Math.cos(time * 2 * Math.PI / l.secs), x = l.bx + l.dx * k; l.mx = x - l.x; l.x = x; l.y = l.by + l.dy * k; }
  for (const p of lvl.pads) p.t = Math.max(0, p.t - dt);
  for (const s of shots) {
    s.vy += s.g * dt; s.x += s.vx * dt; s.y += s.vy * dt; s.t -= dt;
    if (s.bounce && s.y > lvl.arena.floor) { s.y = lvl.arena.floor; s.vy = -Math.abs(s.vy) * .92; }
    const wall = !s.ghost && solid(tile(Math.floor(s.x / T), Math.floor((s.y - 4) / T)));
    if (wall && !s.bounce) { s.t = 0; burst(s.x, s.y, 4, C.dim, 60); }
    if (touching(s, hero, -1)) { if (hero.dash && !s.wave) { s.t = 0; burst(s.x, s.y, 8, C.cyan); Sound.play("hit"); } else if (!hero.dash) { hurt(s.x); } }
  }
  shots = shots.filter(s => s.t > 0);
  const c = lvl.chase;
  if (c && !wipe) {
    if (c.x === null) { if (hero.x > c.x1 && hero.x < c.x2) { c.x = hero.x - 260; Sound.play("boss"); shake = 8; hero.safe = { ...save.run.cp }; } }
    else {
      c.x += (hero.x - c.x > 175 ? 175 : 106) * dt; shake = Math.max(shake, 1.2);
      if (hero.x > c.x2) { c.x -= 1000; lvl.chase = null; pop("SAFE!", hero.x, hero.y - 40, C.green, 12); Sound.play("right"); }
      else if (hero.x < c.x + 6) { hero.hp--; hero.hurts++; Sound.play("hurt"); shake = 9; fadeTo(() => hero.hp > 0 ? backTo(save.run.cp) : reborn()); }
    }
  }
  if (lvl.rumorGoal !== undefined) lvl.rumor = lerp(lvl.rumor, lvl.rumorGoal, dt * 1.5);
  if (!toast) hoot.t -= dt;                            // HOOT waits for its turn
  hoot.x = lerp(hoot.x, hero.x - hero.face * 22, dt * 4); hoot.y = lerp(hoot.y, hero.y - 34 + Math.sin(time * 3) * 4, dt * 4);
  if (toast && (toast.t -= dt) < 0) toast = null;
}

function camGoal() {
  if (boss && lvl.arena) return { x: lvl.arena.x, y: lvl.arena.floor - 222 };
  const ask = lvl.hype.heads && !done.has("hype"), x = ask ? lvl.hype.x - W / 2 : hero.x - W / 2 + cam.look, y = hero.y - 180;
  return { x: clamp(x, 0, lvl.w * T - W), y: clamp(y, 0, lvl.h * T - H) };
}
function snapCam() { cam.look = hero.face * 45; Object.assign(cam, camGoal()); }
function stepCam(dt) {
  cam.look = lerp(cam.look, lvl.chase?.x ? 0 : hero.face * 45 + hero.vx * .12, 1 - Math.exp(-2.2 * dt));
  const g = camGoal(), k = 1 - Math.exp(-dt * (boss ? 3 : 9));
  cam.x = lerp(cam.x, g.x, k); cam.y = lerp(cam.y, g.y, 1 - Math.exp(-dt * (hero.vy > 250 ? 12 : 5)));
}

// ---------------------------------------------------------------- the Hype Gate: which headline stays closest to the source?
function stepHype(dt) {
  const q = lvl.hype, k = lvl.kase.hype;
  if (done.has("hype") || !done.has(k.card) || (!q.heads && Math.abs(hero.x - q.x) > 110)) return;
  q.heads ??= k.headlines.map((s, i) => ({ s, i, w: 116, h: 36 }));
  if (!q.told) { q.told = true; say("Step 4: read. Jump, then dash into the headline that stays closest to the study.", 9); Sound.play("boss"); }
  for (const c of q.heads) {
    c.x = q.x + (c.i - 1) * 142 + Math.sin(time * .9 + c.i * 2) * 8; c.y = q.y - 38 + (q.won ? 4 : Math.sin(time * 1.7 + c.i * 2) * 7);
    if (!hero.dash || q.won || c.off || !touching(c, hero)) continue;
    hero.vy = -150; jolt(.12, 9); burst(hero.x, hero.y - 14, 34, c.i === k.closest ? C.green : C.red, 200);
    if (c.i === k.closest) { hero.dash = 0; q.won = time; q.t = 6.5; Sound.play("right"); pop("CLOSEST!", c.x, c.y - 44, C.green, 13); }
    else { c.off = true; hero.dash = hero.inv = 0; Sound.play("wrong"); pop("That changed the story!", c.x, c.y - 44, C.red, 11); hurt(c.x); }
  }
  if (!q.won) return;
  if (q.t > 4 && q.t - dt <= 4) say("It says what the study found, and no more.", 8);
  if ((q.t -= dt) < 0) collect("hype");
}
function drawHype(cx, cy) {
  const q = lvl.hype, k = lvl.kase.hype;
  if (!q.heads || done.has("hype")) return;
  bubble(`The source: ${k.source}`, W / 2, 4, { max: 270, size: 10, color: C.green, tail: false, foot: "headlines made up for this game" });
  for (const c of q.heads) {
    const x = c.x - cx, y = c.y - cy, right = q.won && c.i === k.closest, col = right ? C.green : c.off || q.won ? "#8f88c4" : "#fff6dc";
    ux.fillStyle = C.night; ux.fillRect(x - c.w / 2 - 2, y - c.h - 2, c.w + 4, c.h + 4); ux.fillStyle = col; ux.fillRect(x - c.w / 2, y - c.h, c.w, c.h);
    const lines = wrap(c.s, 8.5, c.w - 8);
    lines.forEach((l, i) => text(l, x, y - c.h / 2 + 3 + (i - (lines.length - 1) / 2) * 10, 8.5, C.night, "center", false));
  }
}

// ---------------------------------------------------------------- boss: each move is a small script that runs frame by frame
function* wait(s) { while (s > 0) s -= yield; }
function* glide(b, x, y, secs, arc = 0) {
  const x0 = b.x, y0 = b.y;
  for (let t = 0; t < secs;) { t += yield; const k = Math.min(1, t / secs), e = arc ? k : ease(k); b.x = lerp(x0, x, e); b.y = lerp(y0, y, e) - Math.sin(k * Math.PI) * arc; }
}
const inArena = (x, edge = 50) => clamp(x, lvl.arena.x + edge, lvl.arena.x + W - edge);
const turn = b => { b.face = Math.sign(hero.x - b.x) || 1; };

function startBoss() {
  const a = lvl.arena;
  for (let y = 0; y < a.floor / T; y++) lvl.tiles[y * lvl.w + a.gate - 1] = 7;
  boss = spawn("boss", { x: a.x + 350, y: a.floor - 280 }, { w: 46, h: 56, hp: 3, look: "idle", round: lvl.kase.boss.claims.filter((_, i) => done.has("round" + i)).length });
  Sound.music("boss"); Sound.play("boss");
  hero.safe = { x: a.x + 60, y: a.floor }; shots = []; hoot.t = 0;
  boss.script = enter(boss);
}
function* enter(b) {
  yield* glide(b, b.x, lvl.arena.floor, .7);
  shake = 12; burst(b.x, b.y, 40, C.red, 200);
  toast = { title: lvl.kase.boss.name, s: "Catch the card pack. Throw the card that proves it wrong.", t: 5, boss: true };
  yield* wait(1.6); yield* talk(b);
}
function* talk(b) {
  b.open = false; b.moves = 0; b.card = null; b.jitter = 0; b.look = "talk"; turn(b);
  yield* glide(b, inArena(b.x), lvl.arena.floor, .3);
  b.claim = lvl.kase.boss.claims[b.round]; b.shout = 1; Sound.play("boss"); shake = 4;
  yield* wait(2.4);
}
const MOVES = {
  *stomp(b) {
    for (let i = 0; i < 2; i++) {
      b.look = "attack"; turn(b); b.jitter = 2; yield* wait(.55); b.jitter = 0;
      yield* glide(b, inArena(hero.x), lvl.arena.floor, .75, 110);
      shake = 9; Sound.play("land"); burst(b.x, b.y, 24, C.yellow, 180);
      for (const d of [-1, 1]) shoot(b.x + d * 20, b.y, d * 165, 0, "wave", { w: 10, h: 14, wave: true, ghost: true, t: 2.6 });
      b.look = "idle"; yield* wait(.7);
    }
  },
  *rain(b) {
    b.look = "talk"; turn(b);
    for (let i = 0; i < 11; i++) { shoot(inArena(i % 3 ? lvl.arena.x + rnd(20, 460) : hero.x, 15), lvl.arena.floor - 215, 0, 8, "paper", { g: 170, w: 10, h: 12 }); yield* wait(.24); }
    yield* wait(1);
  },
  *charge(b) {
    const a = lvl.arena, side = b.x > a.x + W / 2 ? -1 : 1;
    yield* glide(b, side < 0 ? a.x + W - 40 : a.x + 40, a.floor, .5);
    b.face = side; b.look = "attack"; pop("JUMP!", b.x, b.y - 80, C.yellow, 11); b.jitter = 3; yield* wait(.85); b.jitter = 0; Sound.play("dash");
    yield* glide(b, side < 0 ? a.x + 40 : a.x + W - 40, a.floor, 1.05);
    shake = 8; burst(b.x, b.y - 20, 20, C.yellow); b.look = "idle"; yield* wait(.6);
  },
  *bubbles(b) {
    b.look = "attack"; turn(b);
    for (let i = 0; i < 5; i++) { shoot(b.x + b.face * 30, b.y - 50, b.face * rnd(60, 130), rnd(-160, -40), "bubble", { g: 420, bounce: true, w: 12, h: 12, t: 4.5 }); Sound.play("jump"); yield* wait(.42); }
    yield* wait(1);
  },
  *swoop(b) {
    const a = lvl.arena, side = b.x > a.x + W / 2 ? -1 : 1;
    b.look = "attack"; yield* glide(b, side < 0 ? a.x + W - 50 : a.x + 50, a.floor - 120, .7);
    b.face = side; b.jitter = 2; yield* wait(.5); b.jitter = 0;
    yield* glide(b, side < 0 ? a.x + 50 : a.x + W - 50, a.floor - 110, 1.35, -108);
    yield* glide(b, b.x, a.floor, .4); b.look = "idle"; shake = 5; yield* wait(.5);
  },
  *dive(b) {
    const floor = lvl.arena.floor;
    for (let i = 0; i < 2; i++) {
      b.look = "attack"; yield* glide(b, b.x, floor + 74, .45); Sound.play("land");
      for (let t = 0; t < 1.5;) { const dt = yield; t += dt; b.x += clamp(hero.x - b.x, -135 * dt, 135 * dt); if (Math.random() < .3) burst(b.x, floor, 2, C.cyan, 70); }
      pop("!", b.x, floor - 20, C.red, 16); shake = 4; yield* wait(.5);
      yield* glide(b, b.x, floor - 30, .22); shake = 9; burst(b.x, floor, 34, C.cyan, 220); Sound.play("hit");
      for (const d of [-1, 1]) shoot(b.x + d * 24, floor - 40, d * 80, -190, "bubble", { g: 420, ghost: true });
      yield* glide(b, b.x, floor, .25); b.look = "idle"; yield* wait(.6);
    }
  },
  *photos(b) {
    b.look = "attack"; turn(b);
    for (let i = 0; i < 4; i++) {
      const aim = Math.atan2(hero.y - 12 - (b.y - 50), hero.x - b.x);
      for (const s of [-.28, 0, .28]) shoot(b.x, b.y - 50, Math.cos(aim + s) * 125, Math.sin(aim + s) * 125, "photo", { w: 10, h: 10, t: 4 });
      Sound.play("card"); yield* wait(.75);
    }
    yield* wait(.6);
  }
};
const STYLE = { robots: ["stomp", "rain", "charge"], breath: ["bubbles", "swoop", "stomp"], brain: ["dive", "photos", "charge"] };

function stepBoss(dt) {
  if (!boss) return;
  boss.shout = Math.max(0, (boss.shout || 0) - dt);
  if (!boss.script.next(dt).done) return;
  if (boss.moves === 2 && !lvl.things.some(t => t.kind === "pack")) {
    const x = inArena(hero.x < boss.x ? hero.x + 90 : hero.x - 90, 60), y = lvl.arena.floor - 2;
    lvl.things.push({ kind: "pack", x, y }); shock(x, y - 8, C.green, 50); pop("CARD PACK!", x, y - 38, C.green, 10); Sound.play("card");
  }
  const list = STYLE[lvl.kase.id];
  boss.script = MOVES[list[(boss.round + boss.moves++) % list.length]](boss);
}

async function chooseCard() {
  const cards = lvl.kase.nodes.filter(n => n.kind !== "post" && done.has(n.id));
  const id = await panel(`<h2>“${esc(boss.claim)}”</h2><small>Which card proves this wrong?</small><div class="hand">${cards.map(n => `<button value="${n.id}">${icon("card-" + n.kind, 16, 20)}<b>${esc(n.who)}, ${n.year}</b>${esc(n.text)}</button>`).join("")}</div>`);
  const reply = { wait: true };
  api("check", { case: lvl.kase.id, round: boss.round, card: id }).catch(() => ({ lost: true })).then(r => Object.assign(reply, r, { wait: false }));
  hero.throwT = .4; hero.face = Math.sign(boss.x - hero.x) || 1; hero.inv = Math.max(hero.inv, 1); shots = []; Sound.play("dash");
  boss.script = thrown(boss, cards.find(n => n.id === id).kind, reply);
}
function* thrown(b, kind, reply) {
  const x0 = hero.x, y0 = hero.y - 10;
  b.jitter = 0; b.look = "idle"; b.card = { kind, x: x0, y: y0 };
  for (let t = 0; t < .5 || reply.wait;) { t += yield; const k = Math.min(1, t / .5); b.card.x = lerp(x0, b.x, k); b.card.y = lerp(y0, b.y - 45, k) - Math.sin(k * 3.14) * 40; }
  if (reply.ok) {
    b.card = b.claim = null; b.look = "stunned"; jolt(.16, 12); Sound.play("right"); burst(b.x, b.y - 45, 60, C.green, 260, 3); shock(b.x, b.y - 45, C.green, 110);
    toast = { title: "PROOF!", s: reply.why, t: 8 };
    yield* glide(b, inArena(b.x, 90), lvl.arena.floor, .35);
    b.hp = 3; b.open = true; say("It is stunned. Dash into it three times!", 4);
    while (b.open) yield;
    return;
  }
  b.look = "attack"; Sound.play("wrong"); pop(reply.lost ? "No answer. Try again." : "That does not answer it!", inArena(b.x, 100), b.y - 100, C.red, 11);
  if (!reply.lost) {
    const { x, y } = b.card;
    for (let t = 0; t < .3;) { t += yield; b.card.x = lerp(x, hero.x, t / .3); b.card.y = lerp(y, hero.y - 12, t / .3); }
    hero.inv = hero.dash = 0; hurt(b.x);
  }
  b.card = null; yield* wait(.9); yield* talk(b);
}
function bossDown(b) {
  b.open = false; done.add("round" + b.round); save.run.done = [...done]; store(); b.round++;
  const left = 1 - b.round / lvl.kase.boss.claims.length;
  toast = null; lvl.rumorGoal = .5 * left; b.look = "beaten";
  b.script = left ? reel(b) : explode(b);
}
function* reel(b) {
  burst(b.x, b.y - 40, 40, C.pink, 240, 3);
  yield* glide(b, inArena(b.x + (b.x > hero.x ? 120 : -120)), lvl.arena.floor, .6, 50);
  yield* wait(.5); yield* talk(b);
}
function* explode(b) {
  done.add("boss"); shots = []; slow = .3; hero.win = true; b.claim = null;
  for (let i = 0; i < 9; i++) {
    burst(b.x + rnd(-35, 35), b.y - rnd(0, 80), 22, [C.yellow, C.pink, C.cyan][i % 3], 240, 3); shock(b.x + rnd(-30, 30), b.y - rnd(10, 70), C.text, 50);
    shake = 9; Sound.play("hit"); if (i === 4) slow = 1; yield* wait(i < 4 ? .1 : .16);
  }
  burst(b.x, b.y - 40, 120, C.green, 360, 3); shock(b.x, b.y - 40, C.green, 300); shake = 16;
  b.gone = true; lvl.mons = lvl.mons.filter(m => m !== b);
  Sound.music("win"); Sound.play("win");
  yield* wait(3.2); caseClosed(); yield* wait(1e9);
}

/** After the boss: every claim leads to an idea, and the idea leads to the studies of the game. */
async function proofBoard() {
  const r = await askServer("chain", { case: lvl.kase.id });
  const rows = (r?.claims ?? []).filter(c => c.about);
  if (!rows.length) return;
  const count = a => [["SUPPORTS", a.yes], ["REFUTES", a.no], ["UNSURE", a.unsure]].filter(x => x[1]).map(([s, n]) => `${n} ${sideTag(s)}`).join(", ");
  await panel(`<small>THE EVIDENCE CHAIN</small><h2>Why the boss was wrong</h2>
    <p class="small">Follow each claim to the idea behind it, and the idea to the studies. They are fictional studies created for this game.</p>
    <div class="list sides chain">${rows.map(c => `<div><span>“${esc(c.claim)}”<br>${c.about.says === "CLAIMS" ? "This says:" : "This denies:"} <b>${esc(c.about.idea)}</b><br>The studies say: ${count(c.about)}</span></div>`).join("")}</div>
    <button autofocus>Got it</button>`);
}

async function caseClosed() {
  scene = "wait"; await questions("cite"); await proofBoard(); scene = "play";
  const k = lvl.kase, grade = hero.hurts < 3 ? "S" : hero.hurts < 8 ? "A" : "B", first = !save.done.includes(k.id);
  if (first) save.done.push(k.id);
  if (!save.best[k.id] || "SAB".indexOf(grade) < "SAB".indexOf(save.best[k.id])) save.best[k.id] = grade;
  save.run = null; store();
  const m = Math.floor(lvl.clock / 60), s = String(Math.floor(lvl.clock % 60)).padStart(2, "0");
  await panel(`<h1>CASE CLOSED</h1><p>${esc(k.truth)}</p><div class="row">${icon("student" + k.nr, 24, 32, "happy")}<div class="talk good"><small>NEW POWER</small><h2>${esc(k.power.name)}</h2><p>${esc(k.power.rule)}</p></div></div>
    <p>Grade ${grade} &nbsp; Time ${m}:${s} &nbsp; Sparks ${hero.sparks}</p><button autofocus>Back to the city</button>`);
  fadeTo(() => save.done.length === 3 && first ? ending() : cityMap());
}

// ---------------------------------------------------------------- the trace: threads race from every post back to where it started
let tv = null;
const LANE = [C.pink, C.cyan, C.yellow, C.green], HOP = .85;

/** Tree layout: y = how many copies away from a start, x = a free column for every branch. Both 0 to 1. */
function layout(ids, from) {
  const depth = {}, x = {}, d = id => depth[id] ??= Math.max(0, ...from(id).map(o => 1 + d(o)));
  let slot = 0;
  const place = id => {
    x[id] = -1;                                       // seen
    const kids = [];
    for (const k of ids) if (from(k).includes(id) && !(k in x)) kids.push(place(k));
    return x[id] = kids.length ? kids.reduce((a, b) => a + b) / kids.length : slot++;
  };
  for (const id of ids) if (!from(id).length) place(id);
  const deep = Math.max(...ids.map(d));
  return Object.fromEntries(ids.map(id => [id, { x: (x[id] + .5) / slot, y: d(id) / deep }]));
}

async function startTrace(back = endTrace) {
  scene = "wait"; Sound.play("trace");
  let map; const trails = [];
  try {
    map = await api("map", { case: lvl.kase.id });
    for (const p of map.nodes.filter(n => n.kind === "post")) trails.push(...(await api("trace", { node: p.id })).paths);
  } catch {
    if (back === endTrace) { scene = "play"; say("The trail map did not load. Scan again."); } else back();
    return;
  }
  const by = Object.fromEntries(map.nodes.map(n => [n.id, n])), from = id => map.edges.filter(e => e.type === "COPIED_FROM" && e.a === id).map(e => e.b);
  const ids = map.nodes.filter(n => n.kind !== "clue").map(n => n.id), pos = layout(ids, from), posts = ids.filter(id => by[id].kind === "post");
  for (const id of ids) pos[id] = { x: 30 + pos[id].x * 420, y: 40 + pos[id].y * 158 };
  // fact-checks take the nearest free spot beside the thing they check
  const checks = map.edges.filter(e => e.type === "CHECKS");
  for (const e of checks) {
    const free = [], t = pos[e.b], far = p => Math.hypot(p.x - t.x, (p.y - t.y) * 2);
    for (let x = 44; x <= 436; x += 14) for (const y of [40, 80, 119]) if (Object.values(pos).every(p => Math.abs(p.x - x) > 98 || Math.abs(p.y - y) > 36)) free.push({ x, y });
    pos[e.a] = free.sort((a, b) => far(a) - far(b))[0];
  }
  const z = W / (lvl.w * T), pin = id => ({ x: lvl.postAt[id].x * z, y: 262 - (lvl.h * T - lvl.postAt[id].y) * z }), seen = {};
  const threads = trails.map(path => {
    const lane = posts.indexOf(path[0].id), start = 2.6 + lane * .22;
    path.forEach((n, j) => { seen[n.id] = Math.min(seen[n.id] ?? 1e9, start + .5 + j * HOP); });
    return { color: LANE[lane % 4], off: (lane - (posts.length - 1) / 2) * 2.4, start, pts: [pin(path[0].id), ...path.map(n => pos[n.id])] };
  });
  const roots = [...new Set(trails.map(p => p.at(-1).id))], end = .5 + Math.max(...threads.map(t => t.start + .5 + (t.pts.length - 2) * HOP));
  checks.forEach((e, i) => { seen[e.a] = end + 1.6 + i * .35; });

  // the sentence under the graph is built from the paths, so it is true for every case
  const n = (k, word) => `${k} ${word}${k === 1 ? "" : "s"}`, groups = {};
  for (const p of posts) { const r = [...new Set(trails.filter(t => t[0].id === p).map(t => t.at(-1).id))].sort(); (groups[r] ??= { r, posts: 0 }).posts++; }
  const under = roots.length === 1 ? `Every thread ends at one ${by[roots[0]].kind}: ${by[roots[0]].who.split(",")[0]}, ${by[roots[0]].year}.`
    : Object.values(groups).map(g => `${n(g.posts, "post")} ${g.posts === 1 ? "leads" : "lead"} to ${n(g.r.length, by[g.r[0]].kind)}.`).join(" ");

  const guess = back === endTrace && await panel(`<small>BEFORE YOU TRACE</small><h2>${n(posts.length, "post")} spread this rumor. How many starting points are there?</h2><div class="row">${[1, 2, 3, 4].map(i => `<button value="${i}">${i}</button>`).join("")}</div>`);
  const pic = document.createElement("canvas"); pic.width = lvl.w * T; pic.height = lvl.h * T;
  const c = pic.getContext("2d");
  for (let y = 0; y < lvl.h; y++) for (let x = 0; x < lvl.w; x++) drawTile(c, x, y);
  tv = { t: 0, by, pos, seen, threads, roots, checks, end, z, pic, posts, under, back, guess, keep: { ...cam }, hit: {}, sparks: [], cam: { x: 240, y: 135, z: 1 },
    big: `${n(posts.length, "post")}. ${n(roots.length, "starting point")}.`, year: Math.max(...posts.map(p => by[p].year)) };
  scene = "trace"; parts = []; pops = [];
}
async function endTrace() { scene = "wait"; await questions(); scene = "play"; collect("trace"); say("Now you have the whole trail. The boss is next!"); }

/** Where a thread is after k hops, and how many hops it has made. */
function onThread(th, k) {
  const i = Math.min(Math.floor(k), th.pts.length - 2), f = k - i, a = th.pts[i], b = th.pts[i + 1];
  return { x: lerp(a.x, b.x, ease(f)) + th.off * Math.min(1, Math.sin(f * Math.PI) * 2 + (i ? .6 : 0)), y: lerp(a.y, b.y, f) };
}
const hops = th => clamp(tv.t < th.start + .5 ? (tv.t - th.start) / .5 : 1 + (tv.t - th.start - .5) / HOP, 0, th.pts.length - 1);

function stepTrace(dt) {
  const v = tv; v.t += dt;
  for (const id in v.seen) if (v.t >= v.seen[id] && !v.hit[id]) {
    v.hit[id] = v.t; const root = v.roots.includes(id);
    Sound.play(root ? "right" : "card"); shake = root ? 7 : 2;
    for (let i = 0; i < (root ? 50 : 14); i++) { const a = rnd(0, 7), s = rnd(20, root ? 170 : 80); v.sparks.push({ x: v.pos[id].x, y: v.pos[id].y - 8, vx: Math.cos(a) * s, vy: Math.sin(a) * s, t: rnd(.3, .9), c: root ? C.yellow : C.text }); }
  }
  for (const s of v.sparks) { s.x += s.vx * dt; s.y += s.vy * dt; s.vx *= .98; s.vy *= .98; s.t -= dt; }
  v.sparks = v.sparks.filter(s => s.t > 0);

  // the camera chases the racing threads, then pulls back for the verdict
  const live = v.threads.map(t => [t, hops(t)]).filter(([t, k]) => k > 0 && k < t.pts.length - 1).map(([t, k]) => onThread(t, k)), over = v.t > v.end - .5;
  const mean = k => live.reduce((a, p) => a + p[k], 0) / live.length;
  const goal = over || !live.length ? { x: 240, y: over ? 148 : 135, z: 1 } : { x: clamp(mean("x"), 150, 330), y: mean("y"), z: 1.6 };
  for (const c of "xyz") v.cam[c] = lerp(v.cam[c], goal[c], 1 - Math.exp(-dt * (over ? 4 : 2.4)));
  const oldest = Math.min(v.year, ...Object.keys(v.hit).filter(id => v.by[id].kind !== "clue").map(id => v.by[id].year));
  v.year = Math.max(oldest, v.year - dt * 9);
  if (!v.slam && v.t > v.end + .3) { v.slam = v.t; shake = 14; Sound.play("win"); }
  if (v.t > v.end + 3.4 && (tap.jump > 0 || tap.dash > 0 || tap.scan > 0)) { tap = {}; fadeTo(() => { tv = null; v.back(); }); }
}
addEventListener("pointerdown", () => { if (scene === "trace") tap.jump = .13; });

function drawTrace() {
  const v = tv, t = v.t, j = shake / 2, c = { x: v.cam.x + rnd(-j, j), y: v.cam.y + rnd(-j, j), z: v.cam.z }, X = x => (x - c.x) * c.z + W / 2, Y = y => (y - c.y) * c.z + H / 2;
  // 1. the camera pulls out until the whole district is a thin strip
  const out = ease((t - .2) / 2.1), s = Math.exp(Math.log(v.z) * out), dim = ease((t - 1.2) / 1.4);
  Art.sky(ctx, lvl.kase.id, v.keep.x, time, lvl.rumor, W, H);
  ctx.fillStyle = `rgba(9,7,24,${.82 * dim})`; ctx.fillRect(0, 0, W, H);
  if (dim > 0) for (let i = 0; i < 70; i++) { ctx.fillStyle = Math.sin(time * 2 + i * 7) > .4 ? "#6f67b5" : "#2d2858"; ctx.fillRect((i * 97.3 + t * (4 + i % 5) * 2) % W | 0, i * 53.7 % 240 | 0, i % 9 ? 1 : 2, i % 9 ? 1 : 2); }
  ctx.save(); ctx.imageSmoothingEnabled = out > .3;
  if (out < 1) { const k = (s - v.z) / (1 - v.z); ctx.drawImage(v.pic, lerp(0, -v.keep.x, k), lerp(262 - v.pic.height * v.z, -v.keep.y, k), v.pic.width * s, v.pic.height * s); }
  else { ctx.globalAlpha = clamp(1 - (t - v.end) * 1.5, 0, 1); ctx.drawImage(v.pic, X(0), Y(262 - v.pic.height * v.z), W * c.z, v.pic.height * v.z * c.z); }
  ctx.restore();

  // 2. threads of light
  ctx.save(); ctx.globalCompositeOperation = "lighter";
  for (const th of v.threads) {
    if (t < 2.2) continue;
    const p0 = th.pts[0], k = hops(th), big = Math.sin(time * 14) > 0 ? 5 : 3;
    ctx.fillStyle = th.color;
    if (t < v.end) { ctx.globalAlpha = 1; ctx.fillRect(X(p0.x) - 2 | 0, Y(p0.y) - 2 | 0, big, big); }
    for (let q = t > v.end ? 1 : 0; q < k; q += .03 / c.z) {
      const p = onThread(th, q), x = X(p.x) | 0, y = Y(p.y - 9) | 0;
      ctx.globalAlpha = .13; ctx.fillRect(x - 2, y - 2, 6, 6);
      ctx.globalAlpha = Math.sin(q * 9 - t * 9) > .82 ? 1 : .7; ctx.fillRect(x, y, 2, 2);
    }
    if (k > 0 && k < th.pts.length - 1) {
      const p = onThread(th, k), x = X(p.x) | 0, y = Y(p.y - 9) | 0;
      ctx.globalAlpha = .25; ctx.fillRect(x - 7, y - 7, 16, 16); ctx.globalAlpha = .6; ctx.fillRect(x - 3, y - 3, 8, 8); ctx.globalAlpha = 1; ctx.fillStyle = "#fff"; ctx.fillRect(x - 1, y - 1, 4, 4);
      if (Math.random() < .5) v.sparks.push({ x: p.x, y: p.y - 9, vx: rnd(-25, 25), vy: rnd(0, 40), t: .5, c: th.color });
    }
  }
  ctx.fillStyle = C.green; ctx.globalAlpha = .9;
  for (const e of v.checks) if (v.hit[e.a]) {
    const a = v.pos[e.a], b = v.pos[e.b], k = ease((t - v.hit[e.a]) / .5);
    for (let q = 0; q < k; q += .025) if ((q * 80 + t * 20 | 0) % 8 < 5) ctx.fillRect(X(lerp(a.x, b.x, q)) | 0, Y(lerp(a.y, b.y, q) - 9) | 0, 2, 2);
  }
  ctx.restore();
  for (const s of v.sparks) { ctx.globalAlpha = Math.min(1, s.t * 3); ctx.fillStyle = s.c; ctx.fillRect(X(s.x) | 0, Y(s.y) | 0, 2, 2); }
  ctx.globalAlpha = 1;

  // 3. the cards. Starting points shine.
  for (const id in v.hit) {
    const n = v.by[id], age = t - v.hit[id], root = v.roots.includes(id), x = X(v.pos[id].x), y = Y(v.pos[id].y);
    if (root) {
      ctx.strokeStyle = C.yellow;
      for (let i = 0; i < 3; i++) { const r = (t * 26 + i * 18) % 54; ctx.globalAlpha = .6 * (1 - r / 54); ctx.strokeRect(Math.round(x - r * c.z) + .5, Math.round(y - (9 + r * .6) * c.z) + .5, Math.round(r * 2 * c.z), Math.round(r * 1.2 * c.z)); }
      ctx.globalAlpha = 1; ctx.fillStyle = C.yellow; ctx.fillRect(x - 11 * c.z | 0, y - 22 * c.z | 0, 22 * c.z, 24 * c.z);
    }
    Art.draw(ctx, "card-" + n.kind, "idle", time, x, y, { scale: c.z * (1 + Math.max(0, .9 - age * 3.2)), flash: age < .08 });
    text(n.who.split(",")[0], x, y + 9 * c.z, 7 * c.z, root ? C.yellow : n.kind === "clue" ? C.green : C.text, "center");
    text(String(n.year), x, y + 16.5 * c.z, 7 * c.z, "#c4bef0", "center");
  }

  // 4. the clock runs backwards, then the verdict slams down
  if (t > 2 && !v.slam) { text("GOING BACK", 12, 18, 8, C.dim); text(String(Math.round(v.year)), 12, 44, 28, C.cyan); }
  if (!v.slam) return;
  const k = clamp((t - v.slam) / .18, 0, 1);
  ux.fillStyle = "#0d0b1ee8"; ux.fillRect(0, 222, W, 48); ux.fillStyle = C.yellow; ux.fillRect(0, 222, W * k, 1.5);
  ux.save(); ux.translate(W / 2, 244); ux.scale(3 - 2 * k, 3 - 2 * k); text(v.big, 0, 0, 23, C.yellow, "center"); ux.restore();
  if (v.guess) text(`Your guess: ${v.guess}${+v.guess === v.roots.length ? ". Right!" : ""}`, W - 8, 236, 8, +v.guess === v.roots.length ? C.green : C.dim, "right");
  if (t > v.slam + .7) text(v.under, W / 2, 256, 8.5, C.text, "center");
  text("Everything here is made up for this game: posts, studies, news, people and places.", 8, 267, 6.5, C.dim);
  if (t > v.slam + 3) text(touch ? "Tap to go on" : "SPACE to go on", W - 8, 267, 7, Math.sin(time * 5) > 0 ? C.cyan : C.dim, "right");
}

// ---------------------------------------------------------------- drawing the level
const TILE = { 2: "crate", 3: "platform", 4: "spike", 6: "platform" };
function drawTile(c, x, y) {
  const k = tile(x, y), lit = lvl.lit[y * lvl.w + x] - time, px = x * T, py = y * T;
  if (!k || k === 7) return;
  if (k === 6 && lit <= 0) {                           // hidden: only two faint dots
    c.fillStyle = C.cyan; c.globalAlpha = .35 + .25 * Math.sin(time * 3 + x); c.fillRect(px + 3, py + 2, 2, 2); c.fillRect(px + 11, py + 2, 2, 2); c.globalAlpha = 1;
  } else if (!(k === 6 && lit < 1.5 && Math.sin(time * 25) > 0))       // blinks before it goes away
    Art.tile(c, lvl.kase.id, k === 1 ? (tile(x, y - 1) === 1 ? "fill" : "ground") : k === 5 ? (lit > 0 ? "ghost" : "platform") : TILE[k], px, py, time);
}
const dark = document.createElement("canvas").getContext("2d"); dark.canvas.width = W; dark.canvas.height = H;

function drawPlay() {
  const s = shake, cx = Math.round(cam.x + rnd(-s, s)), cy = Math.round(cam.y + rnd(-s, s)), x0 = Math.floor(cx / T), y0 = Math.floor(cy / T), t = time, h = hero;
  const near = (o, m = 60) => o.x > cx - m && o.x < cx + W + m;
  Art.sky(ctx, lvl.kase.id, cx, t, lvl.rumor, W, H);
  ctx.save(); ctx.translate(-cx, -cy);

  // the boss is behind the ground, so the rocket can dive into it
  if (boss && !boss.gone) Art.draw(ctx, "boss-" + lvl.kase.id, boss.look, t, boss.x + rnd(-1, 1) * (boss.jitter || 0), boss.y, { flip: boss.face < 0, flash: boss.flash > 0 });
  for (let y = Math.max(0, y0); y <= Math.min(lvl.h - 1, y0 + 17); y++) for (let x = Math.max(0, x0); x <= Math.min(lvl.w - 1, x0 + 30); x++) drawTile(ctx, x, y);
  for (const g of lvl.gates) if (near({ x: g.x * T })) {
    const x = g.x * T + 8, y = g.row * T;
    if (!g.open) { ctx.fillStyle = C.red; ctx.globalAlpha = .25 + .1 * Math.sin(t * 9); ctx.fillRect(x - 5, 0, 10, y); ctx.globalAlpha = .9; ctx.fillRect(x - 1, 0, 2, y); ctx.globalAlpha = 1; }
    Art.draw(ctx, "gate", "idle", t, x, y, { alpha: g.open ? .25 : 1 });
  }
  if (boss) { ctx.fillStyle = C.red; ctx.fillRect((lvl.arena.gate - 1) * T + 7, 0, 3, lvl.arena.floor); }
  for (const r of lvl.rides) {
    const n = Math.hypot(r.x2 - r.x1, r.y2 - r.y1) / 5;
    for (let i = 0; i < n; i++) { const k = i / n, on = Math.floor(i - t * 30) % 9 === 0; ctx.fillStyle = on ? C.text : C.cyan; ctx.globalAlpha = on ? 1 : .6; ctx.fillRect(lerp(r.x1, r.x2, k) | 0, lerp(r.y1, r.y2, k) | 0, on ? 3 : 4, on ? 3 : 1); }
    ctx.globalAlpha = 1;
  }
  for (const l of lvl.lifts) { for (let i = 0; i < l.w; i += T) Art.tile(ctx, lvl.kase.id, "platform", Math.round(l.x) + i, Math.round(l.y), t); ctx.fillStyle = C.yellow; ctx.fillRect(l.x + 4 | 0, l.y + 7 | 0, l.w - 8, 2); }
  for (const p of lvl.pads) { const d = p.t ? 5 : 0; ctx.fillStyle = "#7a2350"; ctx.fillRect(p.x - 8, p.y - 4 - d, 16, 4 + d); ctx.fillStyle = C.pink; ctx.fillRect(p.x - 13, p.y - 8 - d, 26, 4); ctx.fillStyle = C.yellow; ctx.fillRect(p.x - 9, p.y - 8 - d, 18, 1); }

  for (const o of lvl.things) if (near(o)) {
    const bob = Math.sin(t * 3 + o.x) * 2;
    if (o.kind === "spark") { const w = Math.ceil(Math.abs(Math.sin(t * 4 + o.x * .05)) * 4 + 1); ctx.fillStyle = C.yellow; ctx.fillRect(o.x - w / 2 | 0, o.y - 8 | 0, w, 6); ctx.fillStyle = "#fff"; ctx.fillRect(o.x | 0, o.y - 7 | 0, 1, 2); }
    else if (o.kind === "card" || o.kind === "pack") {
      ctx.fillStyle = C.green; ctx.globalAlpha = .13 + .05 * Math.sin(t * 4); ctx.fillRect(o.x - 12 | 0, o.y - 90, 24, 90); ctx.fillRect(o.x - 6 | 0, o.y - 90, 12, 90); ctx.globalAlpha = 1;
      Art.draw(ctx, o.node ? "card-" + o.node.kind : "card-clue", "idle", t, o.x, o.y - 6 + bob);
    } else Art.draw(ctx, o.kind, o.kind.startsWith("student") ? "worried" : "idle", t, o.x, o.y + (o.kind === "heart" ? bob - 4 : 0), { alpha: o.kind === "checkpoint" && !o.on ? .6 : 1 });
  }
  for (const m of lvl.mons) if (m.type !== "boss" && near(m)) drawMon(m, t);
  if (boss?.open) for (let i = 0; i < 3; i++) { ctx.fillStyle = i < boss.hp ? C.yellow : "#4b4590"; ctx.fillRect(boss.x - 17 + i * 12, boss.y - 106, 9, 5); }

  for (const g of h.trail) Art.draw(ctx, "hero", "dash", t, g.x, g.y, { flip: g.face < 0, alpha: g.t * 1.6 });
  if (h.win || !h.inv || Math.sin(t * 40) < .2) {
    const st = h.win ? "win" : h.stun ? "hurt" : h.throwT ? "throw" : h.dash ? "dash" : h.scan > .4 ? "scan" : h.ride ? "jump" : !h.ground ? (h.vy < 0 ? "jump" : "fall") : Math.abs(h.vx) > 15 ? "run" : "idle";
    ctx.save(); ctx.translate(Math.round(h.x), Math.round(h.y)); ctx.scale(1 + h.squash, 1 - h.squash); Art.draw(ctx, "hero", st, h.throwT ? .4 - h.throwT : t, 0, 0, { flip: h.face < 0 }); ctx.restore();
  }
  Art.draw(ctx, "hoot", hoot.glitch ? "glitch" : hoot.t > 0 ? "talk" : "fly", t, hoot.x, hoot.y, { flip: h.face < 0 });
  shots.forEach(drawShot);
  if (boss?.card) Art.draw(ctx, "card-" + boss.card.kind, "idle", t, boss.card.x, boss.card.y);
  drawParts(cx, cy);

  const c = lvl.chase;
  if (c && c.x !== null) {                             // the wave, with something big in it
    for (let y = 0; y < H + 16; y += 4) { const e = c.x - 8 + Math.sin(y * .05 + t * 9) * 9 | 0; ctx.fillStyle = "#14508acc"; ctx.fillRect(cx - 20, cy + y, Math.max(0, e - cx + 20), 4); ctx.fillStyle = "#cfeeff"; ctx.fillRect(e, cy + y, 4 + Math.random() * 5, 4); }
    Art.draw(ctx, "boss-brain", "attack", t, c.x - 42, h.y + 30 + Math.sin(t * 5) * 8, { scale: 1.3 });
  }
  const w = waterLine();
  if (w < cy + H) for (let x = cx - cx % 4 - 4; x < cx + W; x += 4) { const y = w + Math.sin(x * .05 + t * 2) * 2 | 0; ctx.fillStyle = "#123a7acc"; ctx.fillRect(x, y, 4, cy + H - y); ctx.fillStyle = C.cyan; ctx.fillRect(x, y, 4, 1); }
  ctx.restore();

  if (lvl.dark > 0) {                                  // lights off: only a small circle, or a big one after a scan
    dark.globalCompositeOperation = "source-over"; dark.clearRect(0, 0, W, H); dark.fillStyle = `rgba(5,4,14,${.97 * lvl.dark})`; dark.fillRect(0, 0, W, H);
    dark.globalCompositeOperation = "destination-out";
    const r = lvl.flash > t ? 190 : 46 + Math.sin(t * 7) * 2;
    for (const [q, a] of [[1, .35], [.8, .6], [.6, 1]]) { dark.fillStyle = `rgba(0,0,0,${a})`; dark.beginPath(); dark.arc(h.x - cx, h.y - 14 - cy, r * q, 0, 7); dark.fill(); }
    ctx.drawImage(dark.canvas, 0, 0);
    ctx.fillStyle = C.red;
    for (const m of lvl.mons) if (m.type === "cynic" && !m.open) for (const o of [-5, 3]) ctx.fillRect(m.x - cx + o | 0, m.y - cy - 15 | 0, 3, 3);
  }
  drawHud(cx, cy);
}

function drawMon(m, t) {
  if (m.marked) { ctx.strokeStyle = C.cyan; ctx.globalAlpha = .5 + .3 * Math.sin(t * 4); ctx.strokeRect((m.home.x | 0) - 14.5, (m.home.y | 0) - 28.5, 29, 28); ctx.globalAlpha = 1; }
  if (m.show > t) { ctx.strokeStyle = C.yellow; for (const c of m.copies) { ctx.beginPath(); ctx.moveTo(c.x, c.y - 10); ctx.lineTo(m.x, m.y - 10); ctx.stroke(); } ctx.strokeRect((m.x | 0) - 13.5, (m.y | 0) - 26.5, 27, 27); }
  if (m.hidden) return Art.draw(ctx, m.look, m.look.startsWith("student") ? "worried" : "idle", t, m.x, m.y + (m.look === "heart" ? Math.sin(t * 3 + m.x) * 2 - 4 : 0), { alpha: m.look === "checkpoint" ? .6 : 1 });
  Art.draw(ctx, m.type === "copy" ? "crowd" : m.type, m.of?.show > t ? "hidden" : AI[m.type].look(m), t, m.x + rnd(-1, 1) * (m.jitter || 0), m.y, { flip: m.face < 0, scale: m.scale, flash: m.flash > 0 });
  if (m.type === "rage" && !m.open && m.calm > .05) { ctx.fillStyle = C.night; ctx.fillRect(m.x - 12, m.y - m.h - 14, 24, 4); ctx.fillStyle = C.green; ctx.fillRect(m.x - 11, m.y - m.h - 13, 22 * Math.min(1, m.calm), 2); }
  if (m.open && m.type !== "crowd") for (let i = 0; i < m.max; i++) { ctx.fillStyle = i < m.hp ? C.yellow : "#4b4590"; ctx.fillRect(m.x - m.max * 3 + i * 6, m.y - m.h - 13, 4, 3); }
}

function drawShot(b) {
  const x = b.x | 0, y = b.y | 0, r = (c, dx, dy, w, h) => { ctx.fillStyle = c; ctx.fillRect(x + dx, y + dy, w, h); };
  if (b.kind === "wave") [6, 12, 15, 9].forEach((h, i) => { h += Math.sin(time * 30 + i) * 2; r(C.yellow, i * 4 - 8, -h, 4, h); });
  else if (b.kind === "bubble") { r(C.cyan, -4, -12, 8, 12); r(C.cyan, -6, -10, 12, 8); r(C.night, -3, -9, 6, 6); r("#fff", -3, -10, 2, 2); }
  else if (b.kind === "photo") { r(C.pink, -5, -10, 10, 11); r(C.night, -3, -8, 6, 6); }
  else { r("#fff", -5, -10, 10, 11); r(C.red, -3, -8, 6, 1); r(C.red, -3, -5, 5, 1); }
}

function drawParts(cx, cy) {
  for (const p of parts) {
    if (p.ring) { const k = 1 - p.t / p.life; ctx.strokeStyle = p.color; ctx.globalAlpha = 1 - k; ctx.lineWidth = 3 - 2 * k; ctx.beginPath(); ctx.arc(p.x, p.y, p.ring * Math.sqrt(k), 0, 7); ctx.stroke(); ctx.lineWidth = 1; }
    else if (p.sprite) { ctx.save(); ctx.translate(p.x, p.y - 12); ctx.rotate((p.life - p.t) * 9); Art.draw(ctx, p.sprite, "beaten", p.life - p.t, 0, 12, { alpha: Math.min(1, p.t * 3) }); ctx.restore(); }
    else if (p.fly) { const k = ease(1 - p.t / p.life); Art.draw(ctx, p.fly, "idle", time, lerp(p.x, cx + W - 45, k), lerp(p.y, cy + 40, k) - Math.sin(k * 3.1) * 50); }
    else { ctx.globalAlpha = Math.min(1, p.t * 4); ctx.fillStyle = p.color; ctx.fillRect(p.x | 0, p.y | 0, p.size, p.size); }
    ctx.globalAlpha = 1;
  }
}

function drawHud(cx, cy) {
  for (let i = 0; i < 5; i++) Art.draw(ctx, "heart", "idle", hero.hp === 1 ? time * 3 : time, 14 + i * 15, 20, { alpha: i < hero.hp ? 1 : .2 });
  ctx.fillStyle = C.yellow; ctx.fillRect(9, 26, 4, 6); text(String(hero.sparks), 17, 32.5, 8, C.yellow);

  // the rumor map fills in as you find things. Its lines stay secret until the trace.
  const { nodes, pos } = lvl.graph;
  if (done.has("trace")) for (const n of nodes) for (const f of n.from || []) { ctx.strokeStyle = done.has(n.id) && done.has(f) ? C.cyan : "#4b4590"; ctx.beginPath(); ctx.moveTo(pos[n.id].x, pos[n.id].y); ctx.lineTo(pos[f].x, pos[f].y); ctx.stroke(); }
  for (const n of nodes) { ctx.fillStyle = !done.has(n.id) ? "#4b4590" : n.kind === "post" ? C.pink : n.kind === "clue" ? C.green : C.yellow; ctx.fillRect(pos[n.id].x - 2 | 0, pos[n.id].y - 2 | 0, 4, 4); }

  drawHype(cx, cy);
  for (const p of pops) text(p.s, p.x - cx, p.y - cy - (1 - p.t) * 18, p.size, p.color, "center");
  const npc = lvl.things.find(o => o.kind.startsWith("student")), term = lvl.things.find(o => o.kind === "terminal");
  if (Math.abs(npc.x - hero.x) < 110) lvl.asked
    ? bubble("Um... nobody. I just saw it in a post!", npc.x - cx, npc.y - cy - 36, { color: C.cyan })
    : bubble(lvl.kase.rumor, npc.x - cx, npc.y - cy - 36, { color: C.red });
  if (!lvl.asked && Math.abs(npc.x - hero.x) < 110) text(`${touch ? "SCAN" : "Press C"}: “Who says so?”`, npc.x - cx, npc.y - cy + 22, 11, C.yellow, "center");
  for (const m of lvl.mons) if (AI[m.type].scanned && !m.hidden && !m.open && Math.abs(m.x - hero.x) < 110) text(touch ? "SCAN" : "C", m.x - cx, m.y - cy - m.h - 16, 10, C.yellow, "center");
  if (!done.has("trace") && Math.abs(term.x - hero.x) < 90) bubble(`${touch ? "SCAN" : "Press C"} to trace the rumor`, term.x - cx, term.y - cy - 40, { color: C.yellow, size: 9 });

  const m = lvl.mons.find(m => m.node && !m.hidden && Math.hypot(m.x - hero.x, m.y - hero.y) < 220);
  if (m) bubble(`${m.node.who}: ${m.node.text}`, W / 2, 10, { max: 230, color: C.red, foot: "made up for this game", tail: false });
  if (boss?.claim) bubble(boss.claim, W / 2, 12, { max: 260, size: boss.shout ? 13 : 10, color: C.red, tail: false });
  const message = (title, s, t, col) => {
    const lines = wrap(s, 8.5, 330), h = lines.length * 10 + 15, y = H - 2 - h;
    ux.globalAlpha = clamp(t * 3, 0, 1); ux.fillStyle = "#1b1838f2"; ux.fillRect(60, y, 360, h); ux.fillStyle = col; ux.fillRect(60, y, 3, h);
    text(title, 70, y + 10, 8.5, col); lines.forEach((l, i) => text(l, 70, y + 20 + i * 10, 8.5, C.text, "left", false)); ux.globalAlpha = 1;
  };
  if (toast) message(toast.title, toast.s, toast.t, toast.boss ? C.red : C.green);
  else if (hoot.t > 0) message("HOOT", hoot.s, hoot.t, C.cyan);
  const goal = !boss && nextGoal();                    // arrow at the edge of the screen
  if (goal && (goal.x < cx + 10 || goal.x > cx + W - 10 || goal.y < cy || goal.y - 20 > cy + H)) {
    const gx = clamp(goal.x - cx, 14, W - 14), gy = clamp(goal.y - cy - 10, 60, H - 30), a = Math.atan2(goal.y - cy - 10 - gy, goal.x - cx - gx), b = Math.sin(time * 6) * 2;
    ux.save(); ux.translate(gx, gy); ux.rotate(a); ux.fillStyle = C.yellow; ux.beginPath(); ux.moveTo(7 + b, 0); ux.lineTo(-2 + b, -6); ux.lineTo(-2 + b, 6); ux.fill(); ux.restore();
  }
  if (!touch && !toast && hoot.t <= 0) text("SPACE jump   X dash   C scan   ESC pause", W - 8, H - 5, 7, C.dim, "right");
}

// ---------------------------------------------------------------- title, map, pause, ending
const links = `<p class="small fictional">Every study, article, person and place in this game is made up. The skills are real.</p><div class="row small"><a href="lab.html">Ask the Lab</a></div>`;
const keys = touch ? "Use the buttons on the screen" : "<kbd>←</kbd> <kbd>→</kbd> run &nbsp; <kbd>SPACE</kbd> jump &nbsp; <kbd>X</kbd> dash &nbsp; <kbd>C</kbd> scan";

async function title() {
  scene = "title"; Sound.music("title");
  const old = save.done.length || save.run;
  const go = await panel(`<div class="row"><button autofocus>${old ? "Continue" : "Start"}</button>${old ? `<button value="new">New game</button>` : ""}</div><div class="row small">${keys}</div>${links}`, "clear title");
  if (go === "new") { Object.assign(save, { done: [], best: {}, run: null }); store(); }
  fadeTo(cityMap);
}

async function cityMap() {
  scene = "map"; boss = null; Sound.music("title");
  const next = DATA.cases.findIndex(c => !save.done.includes(c.id));
  const id = await panel(`<div class="districts">${DATA.cases.map((c, i) => {
    const clean = save.done.includes(c.id), locked = !clean && i !== next;
    return `<button value="${c.id}" class="${clean ? "clean" : ""}" ${locked ? "disabled" : ""} ${i === Math.max(next, 0) ? "autofocus" : ""}><span>${locked ? "LOCKED" : esc(c.title)}<br><small>${clean ? `Clean. Grade ${save.best[c.id]}` : locked ? "Clean the one before" : save.run?.id === c.id ? "Continue" : "Infected"}</small></span></button>`;
  }).join("")}</div><button value="title" data-esc>Back</button>`, "clear map");
  const k = DATA.cases.find(c => c.id === id);
  if (!k) return fadeTo(title);
  if (save.done.includes(id)) {
    const what = await panel(`<h2>${esc(k.title)}</h2><button value="play" autofocus>Play again</button><button value="trace">Watch the trace</button><button value="read">Read the sources</button><button value="map" data-esc>Back</button>`);
    if (what === "trace") { build(k); lvl.rumor = 0; cam = { x: 0, y: lvl.h * T - H }; return startTrace(cityMap); }
    if (what === "read") await panel(`<h2>The sources, all made up for this game</h2><div class="sources">${k.nodes.filter(n => n.url).map(n => `<a href="${esc(n.url)}" target="_blank" rel="noopener">${esc(n.who)}, ${n.year}</a>`).join("")}</div><small>The posts were made up for this game.</small><button data-esc autofocus>Back</button>`);
    if (what !== "play") return cityMap();
  }
  const go = panel(`<small>${esc(k.district.toUpperCase())}</small><h1>${esc(k.title)}</h1><div class="talk bad"><p>“${esc(k.rumor)}”</p></div><p>${esc(k.brief)}</p><button autofocus>Go</button>`);
  // Draw the boss once behind the briefing, so the fight does not stutter.
  for (const st of ["idle", "talk", "attack", "stunned", "beaten"]) for (const flip of [false, true]) for (let i = 0; i < 16; i++) Art.draw(ctx, "boss-" + k.id, st, i / 16, 0, 0, { flip });
  await go;
  fadeTo(() => play(k));
}

function play(k) {
  if (save.run?.id !== k.id) save.run = { id: k.id, done: [], cp: null };
  boss = toast = null; shots = []; parts = []; pops = []; slow = 1;
  build(k); done = new Set(save.run.done);
  lvl.mons = lvl.mons.filter(m => !done.has(m.node?.id)); lvl.things = lvl.things.filter(t => !done.has(t.id));
  const cp = save.run.cp ||= { x: lvl.start[0] * T, y: lvl.start[1] * T };
  newHero(cp.x, cp.y); hoot = { x: cp.x - 20, y: cp.y - 40, t: 0 }; cam = {}; snapCam(); openGates(true);
  const nodes = k.nodes, pos = layout(nodes.filter(n => n.kind !== "clue").map(n => n.id), id => nodes.find(n => n.id === id).from);
  nodes.filter(n => n.kind === "clue").forEach((n, i) => { pos[n.id] = { x: 1.12, y: i * .3 }; });
  for (const id in pos) pos[id] = { x: W - 88 + pos[id].x * 70, y: 10 + pos[id].y * 34 };
  lvl.graph = { nodes, pos };
  scene = "play"; $("touch").hidden = !touch; Sound.music(k.id);
}

async function pauseMenu() {
  const a = await panel(`<h1>PAUSED</h1><button autofocus data-esc>Keep playing</button><button value="back">Back to checkpoint</button><button value="sound">Sound: ${save.mute ? "off" : "on"}</button><button value="map">City map</button>
    <p class="small">${keys}${touch ? "" : " &nbsp; <kbd>↓</kbd> + <kbd>SPACE</kbd> drop down &nbsp; <kbd>M</kbd> sound"}</p>`);
  if (a === "back") fadeTo(reborn);
  if (a === "sound") { setMute(!save.mute); pauseMenu(); }
  if (a === "map") fadeTo(cityMap);
}

async function ending() {
  scene = "end"; Sound.music("win");
  await panel(`<button autofocus>City map</button>${links}`, "clear title");
  fadeTo(cityMap);
}

function drawMenu() {
  const t = time, end = scene === "end";
  if (scene === "map") {
    const next = DATA.cases.findIndex(c => !save.done.includes(c.id));
    ctx.fillStyle = C.night; ctx.fillRect(0, 0, W, H);
    DATA.cases.forEach((c, i) => {
      const x = 18 + i * 152, ok = save.done.includes(c.id);
      ctx.save(); ctx.beginPath(); ctx.rect(x, 40, 140, 176); ctx.clip(); ctx.translate(x - 160, 0); Art.sky(ctx, c.id, t * 12, t, ok ? 0 : 1, W, H); ctx.restore();
      if (!ok && i !== next) { ctx.fillStyle = "#0d0b1ed9"; ctx.fillRect(x, 40, 140, 176); }
      else Art.draw(ctx, ok ? "student" + c.nr : "boss-" + c.id, ok ? "happy" : "talk", t, x + 70, 185);
    });
    return text("Pick a district", W / 2, 25, 15, C.text, "center");
  }
  Art.sky(ctx, "title", t * 24, t, end ? 0 : 1 - save.done.length / 3, W, H);
  const g = Math.sin(t * 1.7) > .96 ? rnd(-5, 5) : 0, y = 78 + Math.sin(t * 1.5) * 2, s = end ? "City clean!" : "Proof, Please!";
  if (g) { text(s, W / 2 + g, y, 50, C.red, "center"); text(s, W / 2 - g, y, 50, C.cyan, "center"); }
  text(s, W / 2, y, 50, C.yellow, "center");
  text(end ? "Three rumors traced. Next time, you know what to do." : "Rumors infect the city. Trace them to the start.", W / 2, 100, 10, C.text, "center");
  if (end) for (let i = 1; i <= 3; i++) Art.draw(ctx, "student" + i, "happy", t + i, 130 + i * 55, 200);
  Art.draw(ctx, "hero", end ? "win" : "run", t, end ? 130 : 225, 195, { scale: end ? 1 : 2 });
  Art.draw(ctx, "hoot", "fly", t, end ? 345 : 275, 160 + Math.sin(t * 3) * 5, { scale: end ? 1 : 2 });
}

// ---------------------------------------------------------------- the loop
function step(dt) {
  if (wipe) { wipe.t += dt; if (wipe.t > .28 && wipe.fn) { const f = wipe.fn; wipe.fn = null; f(); } if (wipe.t > .6) wipe = null; return; }
  if (!box.hidden) return;
  if (freeze > 0) { freeze -= dt; return; }
  if (scene === "trace") stepTrace(dt);
  if (scene === "play") {
    const d = dt * slow;
    lvl.clock += d; stepWorld(d); stepHero(d); stepMons(d); stepBoss(d); stepThings(d); stepHype(d); stepCam(dt);
    for (const p of parts) { p.t -= d; p.vy += p.g * d; p.x += p.vx * d; p.y += p.vy * d; }
    for (const p of pops) p.t -= d * .9;
    parts = parts.filter(p => p.t > 0); pops = pops.filter(p => p.t > 0);
  }
  shake = Math.max(0, shake - dt * 26);
  for (const k in tap) tap[k] -= dt;
}
let last = 0, owed = 0;
function frame(now) {
  requestAnimationFrame(frame);
  const dt = Math.min(.05, (now - last) / 1000); last = now; owed += dt;
  if (scene !== "wait" && (box.hidden || scene !== "play")) time += dt;      // the tide and the platforms wait while you read
  for (; owed >= STEP; owed -= STEP) step(STEP);
  if (scene === "wait") return;
  ux.setTransform(ux.canvas.width / W, 0, 0, ux.canvas.height / H, 0, 0); ux.clearRect(0, 0, W, H);
  ctx.imageSmoothingEnabled = false;
  if (scene === "play") drawPlay(); else if (scene === "trace") drawTrace(); else drawMenu();
  if (wipe) {                                          // blocks close over the screen and open again
    const k = wipe.t < .28 ? wipe.t / .28 : 1 - (wipe.t - .28) / .32;
    ux.fillStyle = C.night;
    for (let y = 0; y < 9; y++) for (let x = 0; x < 16; x++) { const s = clamp(k * 2.2 - (x + y) / 24, 0, 1) * 31; ux.fillRect(x * 30 + 15 - s / 2, y * 30 + 15 - s / 2, s, s); }
  }
}
(async () => {
  resize(); Sound.mute(save.mute);
  await document.fonts.load("10px Pixelify", "ab1");
  try { DATA = await api("cases"); } catch { box.hidden = false; box.textContent = "The game server is not running. Start it and reload this page."; return; }
  title(); requestAnimationFrame(frame);
})();
