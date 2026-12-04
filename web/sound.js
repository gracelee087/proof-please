// All music and effects are made by code: no sound files.
// Each song is worked out once into a buffer that loops without a gap; effects are played live.
const Sound = (() => {
const NOTE = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const hz = n => { const [, l, sharp, o] = /([A-G])(#?)(\d)/.exec(n); return 440 * 2 ** ((NOTE[l] + (sharp ? 1 : 0) + o * 12 - 57) / 12); };

// Song: one chord per bar (notes low to high), 16 steps per bar.
// lead: one bar of eight notes per string; "-" holds, "." rests. drums: k kick, s snare, h hat, o open hat.
const CHORD = { Am: "A2 C4 E4 A4", F: "F2 C4 F4 A4", C: "C3 C4 E4 G4", G: "G2 B3 D4 G4", Dm: "D3 D4 F4 A4", E: "E2 B3 E4 G#4", Em: "E2 B3 E4 G4", Cj: "C3 B3 E4 G4", A7: "A2 C#4 G4 A4", Dj: "D3 C4 F4 A4", G7: "G2 B3 F4 G4", Fj: "F2 C4 E4 A4", Bb: "A#2 D4 F4 A#4", B7: "B2 A3 D#4 F#4" };
const SONGS = {
  title: { bpm: 96, swing: 0, chords: "Fj G Em Am Fj G Cj Cj", bass: "x.....x.x.......", arp: 1, duty: .25, drums: ["k...h...s...h..h", "k..kh...s...h..."],
    lead: ["A4 - C5 - E5 - - D5", "D5 - B4 - G4 - - .", "G4 - B4 - E5 - D5 B4", "C5 - - - A4 - - .", "A4 - C5 - E5 - G5 -", "F5 - E5 - D5 - B4 -", "C5 - - E5 - - G5 -", "E5 - - - . . . ."] },
  robots: { bpm: 144, swing: 0, chords: "Am F C G Am F Dm E Am F C G Dm F E E", bass: "x.xxx.x.x.xxx.xo", arp: 1, duty: .125, drums: ["k.h.s.hkk.h.s.h.", "k.h.s.hkk.hks.ho"],
    lead: ["E5 E5 . E5 . C5 E5 -", "F5 - E5 C5 A4 - . A4", "G4 C5 E5 G5 - E5 C5 -", "D5 - B4 - G4 - B4 D5", "E5 E5 . E5 . C5 E5 -", "A5 - G5 F5 E5 - C5 -", "D5 F5 A5 - F5 D5 A4 -", "G#4 B4 E5 - - - . .", "A5 - E5 - C5 - E5 A5", "A5 G5 F5 - C5 - F5 -", "G5 - E5 - C5 - E5 G5", "G5 F5 D5 - B4 - - .", "F5 - D5 F5 A5 - F5 -", "A5 - F5 A5 C6 - A5 -", "B5 - G#5 - E5 - G#5 -", "B5 A5 G#5 F5 E5 D5 B4 G#4"] },
  breath: { bpm: 116, swing: .3, chords: "Cj A7 Dj G7 Cj A7 Dj G7 Fj Em Dj Cj Fj A7 Dj G7", bass: "x...f...x..of...", arp: 0, duty: .5, drums: ["k..hs..hk.khs..h", "k..hs..hk..hs.ss"],
    lead: ["G4 . E5 - . D5 C5 .", "C#5 - E5 - . . A4 .", "F5 . D5 - A4 . D5 -", "B4 - D5 - . G4 A4 B4", "C5 . G5 - . E5 C5 .", "C#5 - A4 C#5 E5 - G5 -", "F5 E5 D5 - . A4 C5 -", "B4 - - G4 . . . .", "A5 - . G5 E5 - C5 -", "G5 - . E5 B4 - . .", "F5 - . D5 A4 - C5 -", "E5 - - - . G4 C5 E5", "A5 - . A5 G5 E5 C5 -", "C#5 E5 G5 - A5 - . .", "D5 F5 A5 - C6 - A5 -", "B5 - G5 - F5 - D5 -"] },
  fireworks: { bpm: 126, swing: 0, chords: "Em Em C B7 Em Em Am B7 C G Am Em C Am B7 B7", bass: "x..x..x.x..x..oo", arp: 1, duty: .25, drums: ["k...s..k..k.s.h.", "k...s..k..k.s.ss"],
    lead: ["E5 - - B4 - - G4 -", "F#4 - G4 - B4 - - .", "E5 - - C5 - - G4 -", "A4 - F#4 - D#4 - - .", "E5 - - G5 - - F#5 -", "E5 - B4 - G4 - - .", "C5 - - A4 - - E5 -", "D#5 - - - F#5 - - .", "G5 - - E5 - C5 - -", "D5 - - B4 - G4 - -", "C5 - - A4 - E4 - -", "G4 - B4 - E5 - - .", "G5 - F#5 E5 - - C5 -", "E5 - D5 C5 - - A4 -", "B4 - D#5 - F#5 - A5 -", "G5 - F#5 - D#5 - B4 -"] },
  boss: { bpm: 164, swing: 0, chords: "Dm Dm Bb A7 Dm Dm F A7", bass: "x.x.xxx.x.x.xxoo", arp: 1, duty: .125, drums: ["k.hks.hkk.hks.hh", "k.hks.hkkkhksss."],
    lead: ["D5 - D5 F5 - D5 A5 -", "G5 F5 E5 F5 D5 - A4 -", "D5 - D5 F5 - A#5 A5 -", "G5 - E5 - C#5 - A4 -", "D5 - D5 F5 - D5 A5 -", "C6 A#5 A5 G5 F5 - D5 -", "C6 - A5 - F5 - A5 C6", "C#6 - A5 - G5 E5 C#5 A4"] },
  win: { bpm: 132, swing: 0, chords: "C G Am F C G F C", bass: "x...x.x.x...x.xo", arp: 1, duty: .25, drums: ["k.h.s.h.k.h.s.h.", "k.h.s.h.k.hks.ss"],
    lead: ["C5 E5 G5 - C6 - - G5", "B5 - G5 - D5 - G5 -", "A5 - E5 A5 C6 - - A5", "A5 G5 F5 - C5 - F5 -", "G5 - E5 G5 C6 - E6 -", "D6 - B5 - G5 - B5 -", "A5 C6 - A5 F5 - A5 -", "G5 - C6 - - - . ."] },
};

const shapes = new WeakMap();
function pulse(ac, duty) { // a square wave with a narrower pulse: the classic game console sound
  if (!shapes.has(ac)) shapes.set(ac, {});
  const mine = shapes.get(ac);
  return mine[duty] || (mine[duty] = ac.createPeriodicWave(new Float32Array(32), Float32Array.from({ length: 32 }, (_, n) => n ? 2 / (n * Math.PI) * Math.sin(n * Math.PI * duty) : 0)));
}
function tone(ac, out, { at, f, to = f, len, vol, duty, type = "triangle" }) {
  const o = ac.createOscillator(), g = ac.createGain();
  if (duty) o.setPeriodicWave(pulse(ac, duty)); else o.type = type;
  o.frequency.setValueAtTime(f, at); if (to !== f) o.frequency.exponentialRampToValueAtTime(to, at + len);
  g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(vol, at + .005); g.gain.setTargetAtTime(vol * .6, at + .005, .06); g.gain.setTargetAtTime(0, at + len * .8, len * .06);
  o.connect(g).connect(out); o.start(at); o.stop(at + len * 1.3);
}
const hiss = new WeakMap();
function noise(ac, out, { at, len, vol, f, to = f, type = "highpass", q = .7 }) {
  if (!hiss.has(ac)) { const b = ac.createBuffer(1, ac.sampleRate, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; hiss.set(ac, b); }
  const s = ac.createBufferSource(), k = ac.createBiquadFilter(), g = ac.createGain();
  s.buffer = hiss.get(ac); s.loop = true; k.type = type; k.Q.value = q;
  k.frequency.setValueAtTime(f, at); if (to !== f) k.frequency.exponentialRampToValueAtTime(to, at + len);
  g.gain.setValueAtTime(vol, at); g.gain.exponentialRampToValueAtTime(.001, at + len);
  s.connect(k).connect(g).connect(out); s.start(at, Math.random() * .5); s.stop(at + len);
}
// Song notes are added straight into the samples. A tail that passes the end wraps to the start: that is the gapless loop.
const RATE = 32000;
const step01 = (p, d) => p < d ? (p /= d, p + p - p * p - 1) : p > 1 - d ? (p = (p - 1) / d, p * p + p + p + 1) : 0; // rounds the corners of a pulse
function note(buf, { at, f, to = f, len, vol, duty, sine }) {
  const n = buf.length, from = Math.round(at * RATE), count = Math.floor(len * 1.2 * RATE);
  let p = 0;
  for (let i = 0; i < count; i++) {
    const s = i / RATE, d = f * (to / f) ** Math.min(1, s / len) / RATE;
    p += d; if (p >= 1) p--;
    const wave = duty ? (p < duty ? 1 : -1) + step01(p, d) - step01((p - duty + 1) % 1, d) + 1 - 2 * duty : sine ? Math.sin(p * 6.2832) : 4 * Math.abs(p - .5) - 1;
    buf[(from + i) % n] += wave * vol * Math.min(1, s / .004) * (.6 + .4 * Math.exp(-s / .06)) * Math.min(1, (count - i) / (len * .35 * RATE));
  }
}
function tick(buf, { at, len, vol, dark }) { // noise; dark 0 is a hi-hat, nearer 1 is a snare
  const n = buf.length, from = Math.round(at * RATE), count = Math.floor(len * RATE);
  let low = 0;
  for (let i = 0; i < count; i++) { const v = Math.random() * 2 - 1; low += (v - low) * (1 - dark); buf[(from + i) % n] += (dark ? low * 1.4 : v - low * .5) * vol * (1 - i / count) ** 2; }
}
const DRUM = {
  k: (b, at) => note(b, { at, f: 150, to: 42, len: .13, vol: .42, sine: 1 }),
  s: (b, at) => { tick(b, { at, len: .14, vol: .2, dark: .35 }); note(b, { at, f: 220, to: 130, len: .07, vol: .14 }); },
  h: (b, at) => tick(b, { at, len: .035, vol: .07, dark: 0 }),
  o: (b, at) => tick(b, { at, len: .14, vol: .06, dark: 0 }),
};

async function song(name) {
  const s = SONGS[name], chords = s.chords.split(" "), step = 15 / s.bpm, n = Math.round(chords.length * 16 * step * RATE);
  const mid = new Float32Array(n), side = new Float32Array(n), lead = new Float32Array(n);
  for (const [bar, chord] of chords.entries()) {
    const [low, ...high] = CHORD[chord].split(" ").map(hz), at = i => (bar * 16 + i + (i % 4 === 2 ? s.swing : 0)) * step;
    [...s.bass].forEach((b, i) => b !== "." && note(mid, { at: at(i), f: low * { x: 1, f: 1.5, o: 2 }[b], len: step * (s.bass[i + 1] === "." ? 1.7 : .9), vol: .27 }));
    if (s.arp) for (let i = 0; i < 16; i++) note(side, { at: at(i), f: high[i % 3] * (i % 6 > 2 ? 2 : 1), len: step * .7, vol: .035, duty: .5 });
    else for (const i of [4, 7, 12]) high.forEach(f => note(side, { at: at(i), f, len: step * 1.2, vol: .05, duty: .25 }));
    [...s.drums[bar % 4 === 3 ? 1 : 0]].forEach((d, i) => DRUM[d]?.(mid, at(i)));
    const notes = s.lead[bar].split(" ");
    notes.forEach((l, i) => { if (l === "-" || l === ".") return; let k = 1; while (notes[i + k] === "-") k++; note(lead, { at: at(i * 2), f: hz(l), len: step * 2 * k * .92, vol: .12, duty: s.duty }); });
    await new Promise(r => setTimeout(r)); // let the game draw in between
  }
  const out = new AudioBuffer({ numberOfChannels: 2, length: n, sampleRate: RATE }), L = out.getChannelData(0), R = out.getChannelData(1), gap = Math.round(step * 3 * RATE);
  for (let i = 0; i < n; i++) {
    const e1 = lead[(i - gap + n) % n] * .3, e2 = lead[(i - gap * 2 + n) % n] * .12;
    L[i] = mid[i] + lead[i] + side[i] * .6 + e1 * .4 + e2; R[i] = mid[i] + lead[i] * .85 + side[i] * 1.2 + e1 + e2 * .4;
  }
  return out;
}

const run = (ac, o, at, notes, gap, opt) => notes.split(" ").forEach((n, i) => tone(ac, o, { at: at + i * gap, f: hz(n), len: gap * 1.5, vol: .16, duty: .25, ...opt }));
const FX = {
  jump: (ac, o, at) => tone(ac, o, { at, f: 260, to: 620, len: .14, vol: .15, duty: .25 }),
  land: (ac, o, at) => { tone(ac, o, { at, f: 130, to: 60, len: .08, vol: .28, type: "sine" }); noise(ac, o, { at, len: .06, vol: .08, f: 900, type: "lowpass" }); },
  dash: (ac, o, at) => { noise(ac, o, { at, len: .22, vol: .3, f: 700, to: 5200, type: "bandpass", q: 1.5 }); tone(ac, o, { at, f: 500, to: 160, len: .16, vol: .08, duty: .125 }); },
  scan: (ac, o, at) => { for (let i = 0; i < 5; i++) tone(ac, o, { at: at + i * .06, f: 700 + i * 190, to: 900 + i * 190, len: .07, vol: .09, type: "sine" }); },
  hit: (ac, o, at) => { noise(ac, o, { at, len: .12, vol: .3, f: 2600, to: 500, type: "lowpass" }); tone(ac, o, { at, f: 340, to: 90, len: .13, vol: .2, duty: .5 }); },
  hurt: (ac, o, at) => { tone(ac, o, { at, f: 420, to: 110, len: .3, vol: .18, duty: .125 }); tone(ac, o, { at: at + .04, f: 300, to: 80, len: .3, vol: .12, duty: .5 }); },
  card: (ac, o, at) => run(ac, o, at, "B5 E6 G#6", .06),
  right: (ac, o, at) => run(ac, o, at, "G5 C6 E6 G6", .075),
  wrong: (ac, o, at) => run(ac, o, at, "D#4 D4 C4", .13, { duty: .5, vol: .13 }),
  trace: (ac, o, at) => { for (let i = 0; i < 16; i++) tone(ac, o, { at: at + i * .07, f: hz(["E6", "B5", "G5", "E5"][i % 4]) / 2 ** Math.floor(i / 8), len: .1, vol: .1 - i * .003, duty: .25 }); tone(ac, o, { at: at + 1.12, f: hz("E3"), len: .7, vol: .26 }); run(ac, o, at + 1.12, "E5 B5 E6", .02, { len: .6, vol: .07 }); },
  boss: (ac, o, at) => { tone(ac, o, { at, f: 55, to: 41, len: 1, vol: .3, type: "sawtooth" }); tone(ac, o, { at, f: 78, to: 58, len: 1, vol: .18, duty: .5 }); noise(ac, o, { at, len: .9, vol: .22, f: 1800, to: 120, type: "lowpass" }); },
  win: (ac, o, at) => { run(ac, o, at, "C5 E5 G5 C6 G5 C6", .11); for (const n of ["C6", "E6", "G6"]) tone(ac, o, { at: at + .66, f: hz(n), len: .7, vol: .08, duty: .25 }); },
  select: (ac, o, at) => run(ac, o, at, "E5 A5", .045, { vol: .1 }),
};

let ctx, master, tunes, fx, wanted, playing, quiet = false;
const songs = {};
async function music(name) {
  wanted = name;
  if (!ctx) return; // start() plays it after the first key press
  const buffer = await (songs[name] || (songs[name] = song(name)));
  if (wanted !== name || playing?.name === name) return;
  const now = ctx.currentTime, gain = ctx.createGain(), src = ctx.createBufferSource();
  if (playing) { playing.gain.gain.setTargetAtTime(0, now, .12); playing.src.stop(now + .8); }
  src.buffer = buffer; src.loop = true; gain.gain.value = 1; src.connect(gain).connect(tunes); src.start();
  playing = { name, gain, src };
}
return {
  start() {
    if (ctx) { if (ctx.state === "suspended") ctx.resume(); return; }
    ctx = new AudioContext(); master = ctx.createGain(); tunes = ctx.createGain(); fx = ctx.createGain();
    const soft = ctx.createDynamicsCompressor(); soft.threshold.value = -10; soft.ratio.value = 8;
    master.gain.value = quiet ? 0 : .8; tunes.gain.value = .38; fx.gain.value = 1.8;
    tunes.connect(master); fx.connect(master); master.connect(soft).connect(ctx.destination);
    if (wanted) music(wanted);
  },
  music,
  play(name) { if (ctx && !quiet) FX[name](ctx, fx, ctx.currentTime + .005); },
  mute(on) { quiet = on; if (ctx) master.gain.setTargetAtTime(on ? 0 : .8, ctx.currentTime, .02); },
};
})();
