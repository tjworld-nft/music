// 舞台の進行：針・回転・レコードの交換・カメラ
import { Stage } from './stage.js';
import { dress, arm as mkArm, armAt, ARM } from './show.js';
import { Deck, beatMap } from './deck.js';
import { SONGS } from './songs.js';
import { castOf } from './cast.js';
import { wallCanvas } from './wall.js';
import { TAU, clamp, mix, ease, hex } from './math.js';
const V = window.TJV || '1', ROOT = document.documentElement, $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
const BASE = ROOT.dataset.base || './', reduce = matchMedia('(prefers-reduced-motion: reduce)');
const sec = $('#stage'), cv = $('#cv');
const F = TAU / 16, clock = () => performance.now() / 1000;
const spring = (v, to, k) => v + (to - v) * k;

const App = window.TJ = {
  i: +(sec?.dataset.song || 1) - 1, A: 0, w: 0, wT: 0, shutter: true, playing: false, drag: null, dirty: true, vis: true, cam: null, armA: 0, armUp: 1, armTo: null, swap: null, story: 0, off: 0, err: 0, rs: innerWidth < 700 ? .8 : .85,
  deck: new Deck(), map: null,
};
const song = () => SONGS[App.i]; Object.assign(App, { put: (...a) => put(...a), kick: () => kick() });

// ---------------- 壁の大きな文字
let fontOK; const font = () => fontOK ??= document.fonts.load('100px "Dela Gothic One"', '魚歌アカテガニ').catch(() => {});
async function wall(S) {
  await font(); const tall = App.dock ? 'dock' : cv.clientWidth / cv.clientHeight < .82, st = App.st, t = S.wall.join(''), c = App.dock ? wallCanvas(t, { W: 1800, H: 640, tall: 1.9 }) : tall ? wallCanvas(t, { W: 1536, H: t.length < 3 ? 520 : 600, tall: 2.3, arch: .10 }) : wallCanvas(t, { W: 2048, H: t.length < 3 ? 570 : 620, tall: 1.8, open: true, arch: t.length < 3 ? .46 : .30, gap: .125, at: .5 + App.lay.hero.sx / 2 });
  App.wallC = c; App.wallV = (App.wallV || 0) + 1; App.wallTall = tall; st.setWall(c, wallRect(), S.pal.wall); App.dirty = true;
}
function wallRect() { const c = App.wallC, L = App.lay, W = L.wallW, H = W * c.height / c.width; return [L.wallX - W / 2, L.wallTop - H, W, H]; }

// ---------------- カメラ：画面の形ごとの置き方
const VIEW = [0, 1, 0, 2, 0, 1, 0, 2, 1, 0, 2, 1, 0, 2, 1, 0, 1, 2, 0];
function layout() {
  const w = cv.clientWidth, h = cv.clientHeight, asp = w / h, tall = asp < .82; let L;
  if (App.dock) { const c = dockCam(), W = 2 * (c.dist + c.tz + 4.2) * Math.tan(c.fov / 2) * .92, a = -c.el + Math.atan((.92 - c.sy) * Math.tan(c.fov / 2)); App.lay = { hero: c, story: [c, c, c, c, c], needle: c, wallW: W, wallX: 0, wallTop: c.ty + Math.sin(c.el) * c.dist + Math.tan(a) * (Math.cos(c.el) * c.dist + c.tz + 4.2), tall: 'dock' }; return; }
  if (tall) { const sq = clamp((asp - .47) / .1), d = clamp((6.7 + .5 * sq) / asp, 11.2, 16.5); L = { hero: { az: 0, el: .20, dist: d, ty: .50, tx: 0, tz: 0, fov: .46, focus: -1.9, ap: 9, sx: 0, sy: .185 - .13 * sq }, wallW: 2 * (d + 4.2) * Math.tan(.23) * asp * .94, wallX: 0, wallTop: 0 }; }
  else { const d = clamp(11.9 * 1.6 / Math.max(asp, 1.25), 11, 15); L = { hero: { az: 0, el: .215, dist: d, ty: .98, tx: 0, tz: 0, fov: .42, focus: -1.9, ap: 9, sx: asp > 1.2 ? .165 : .06, sy: -.02 }, wallW: 0, wallX: 0, wallTop: 0 }; L.wallW = 2 * (d + 4.2) * Math.tan(.21) * asp * .94; L.wallX = -L.hero.sx * (d + 4.2) * Math.tan(.21) * asp; }
  // 曲ごとに見る高さを変える（0 ふつう・1 上から・2 低い所から）
  const vw = VIEW[App.i] || 0, hc = L.hero, d0 = hc.dist; if (vw === 1) Object.assign(hc, tall ? { el: .32, ty: .50 } : { el: .37, ty: .74, dist: hc.dist * 1.03, sy: -.04 }); if (vw === 2) Object.assign(hc, tall ? { el: .10, ty: .60 } : { el: .085, ty: 1.10, dist: hc.dist * .93, sy: -.06 }); if (!tall) { const q = (hc.dist + 4.2) / (d0 + 4.2); L.wallW *= q; L.wallX *= q; }
  // 壁の上のはしを、画面の上から決まった所に合わせる
  const c = L.hero, top = tall ? Math.min(.845, 1 - 148 / h) : .80, ang = Math.atan((top - c.sy) * Math.tan(c.fov / 2)), ey = c.ty + Math.sin(c.el) * c.dist, ez = Math.cos(c.el) * c.dist, slope = Math.tan(-c.el + ang); L.wallTop = ey + slope * (ez + 4.2); L.tall = tall;
  const nx = ARM.x + ARM.L * Math.cos(IN0 * Math.PI / 180), nz = ARM.z + ARM.L * Math.sin(IN0 * Math.PI / 180);
  L.needle = { az: tall ? .62 : .50, el: tall ? .13 : .12, dist: tall ? 4.5 : 3.5, tx: nx - (tall ? .12 : .34), ty: tall ? .42 : .50, tz: nz - .1, fov: .42, focus: 0, ap: 5, sx: 0, sy: tall ? .06 : 0 };
  const X = (a, b) => tall ? a : b; L.story = [c,
    { az: 0, el: .045, dist: X(7.6, 5.6), ty: X(1.02, 1.02), tx: 0, tz: 1.1, fov: .42, focus: 0, ap: X(9, 12), sx: X(0, .42), sy: X(.34, 0) }, // 目の高さで、ぐっと寄る
    { az: 0, el: X(.10, .12), dist: X(28, 21), ty: X(.86, .84), tx: 0, tz: 1.1, fov: X(.17, .14), focus: 0, ap: 0, sx: X(0, .40), sy: X(.34, -.05) }, // 真横から、一列に
    { az: X(-.30, -.34), el: .10, dist: X(11.6, 9.2), ty: X(1.0, 1.0), tx: 0, tz: 0, fov: .42, focus: -1.8, ap: 10, sx: X(0, .42), sy: X(.30, 0) }, // 低い所から、ショーを見る
    { az: 0, el: X(1.22, 1.16), dist: X(28.5, 15.2), ty: .3, tx: 0, tz: 0, fov: .42, focus: 0, ap: 0, sx: X(0, .36), sy: X(.33, 0) }]; // 真上から、数をかぞえる
  App.lay = L;
}
function camTarget() { const L = App.lay, s = App.dock ? 0 : clamp(App.story, 0, 4), i = Math.min(3, Math.floor(s)), f = ease(s - i), a = L.story[i], b = L.story[i + 1], o = {}; for (const k in a) o[k] = mix(a[k], b[k], f); const p = App.dock ? [0, 0] : App.ptr || [0, 0]; o.az += p[0] * .10; o.el += p[1] * .035; if (App.cine > 0 && s < .5) { const e = ease(App.cine); for (const k in L.needle) o[k] = mix(o[k], L.needle[k], e); } return o; }

// ---------------- 引っこし：下の一覧で押すと、ジャケットや写真の中でそのまま回る
const pin = cv?.parentNode;
function dock(el, kind) { if (App.dock === el) return; App.dock = el || null; App.dockKind = kind; ROOT.classList.toggle('is-dock', !!el); dockIO.disconnect(); if (el) { el.append(cv); dockIO.observe(el); App.vis = true; } else { pin.insertBefore(cv, pin.querySelector('.hud')); App.vis = App.stageVis; } App.lay = null; size(true); st0(); }
const dockIO = new IntersectionObserver(es => { if (App.dock) { App.vis = es[es.length - 1].isIntersecting; if (App.vis) { App.dirty = true; kick(); } } });
const st0 = () => { if (App.st && App.lay) { Object.assign(App.st.cam, camTarget()); App.dirty = true; kick(); } };
const slot = n => { const b = $('.box .sleeve[data-song="' + n + '"]'); return b && $('.jk', b); };
function dockCam() { const S = song(), c = castOf(S).cast[0], ic = S.icon; return App.dockKind === 'pic' ? { az: ic.az || 0, el: ic.el, dist: ic.dist * 1.12, ty: (c.y ?? .42) + ic.dy, tx: 0, tz: c.r || 2.18, fov: .42, focus: 0, ap: 6, sx: 0, sy: 0 } : { az: 0, el: .13, dist: 6.0, ty: .98, tx: 0, tz: 1.0, fov: .46, focus: -.9, ap: 6, sx: 0, sy: -.02 }; }

// ---------------- 針（トーンアーム）
const IN0 = armAt(2.90), IN1 = armAt(2.60), REST = IN0 - 17, PEEK = () => App.lay?.tall ? IN0 + 37 : IN0 + 8; // PEEK：針を落とす前、盤の上からのぞきこむ
function poseArm() { const g = App.armG, B = g.M.bi, u = App.armUp, h = clamp((u - 1) / 2), l = App.look || [0, 0, 0]; App.st.repose(g, P => { P.r[B.arm] = [0, -App.armA * Math.PI / 180, mix(-.044, .113, u)]; P.s[B.head] = 1.36; P.r[B.head] = [l[2] * h, l[0] * h, (-.62 + l[1]) * h]; P.s[B.eye] = [1, 1 - .92 * (App.blink || 0), 1]; }); }
const idle = () => [PEEK(), App.lay?.tall ? 2.2 : 3.3];

// ---------------- 曲をかける
async function put(i, { play = App.playing, anim = true, dir = 1 } = {}) {
  i = (i + SONGS.length) % SONGS.length; const tok = App.tok = (App.tok || 0) + 1, S = SONGS[i], st = App.st; if (App.playing) { App.deck.needle(false); } App.lock = false; if (play && App.map) App.wT = App.map.rps; App.armTo = [REST, 1];
  App.i = i; ui(S); if (!st) { turn(); App.map = beatMap(S.beat); if (play) start(); return; }
  const D = castOf(S); App.count = 0; $$('[data-n]').forEach(b => b.setAttribute('aria-pressed', +b.dataset.n === (D.cast[0].n || 17))); let go; try { go = await dress(st, D, { dir: BASE + 'm/', v: V }); } catch (e) { console.warn(e); go = () => st.setPal(S.pal); } if (tok !== App.tok) return;
  const swapIn = async () => { go(); st.setWave(S.bars); App.map = beatMap(S.beat); if (!App.dock && App.lay) layout(); await wall(S); };
  if (!anim || App.dock || reduce.matches) { App.swapping = false; await swapIn(); st.off = [0, 0, 0]; if (App.dock) { layout(); st.wallR = wallRect(); st0(); requestAnimationFrame(() => cv.style.opacity = ''); } App.dirty = true; }
  else { App.swapping = true; await tween(.34, t => { const e = t * t; st.off = [-dir * 9.5 * e, .9 * Math.sin(t * Math.PI / 2), 0]; App.w = mix(App.w, .4, .1); App.wa = 1 - t; }); if (tok !== App.tok) return; await swapIn(); await tween(.62, t => { const e = 1 - (1 - t) ** 3, b = t > .72 ? Math.sin((t - .72) / .28 * Math.PI) * .10 : 0; st.off = [dir * 9.5 * (1 - e), .9 * (1 - ease(clamp(t / .8))) + b, 0]; App.wa = clamp(t * 1.6); }); st.off = [0, 0, 0]; App.swapping = false; }
  if (tok !== App.tok) return; turn(); prefetch(i + 1); if (play) start(); else App.armTo = idle();
}
// 生き物の数を変える（15＝うしろへ・16＝その場で・17＝前へ）
async function count(n) { App.count = n; $$('[data-n]').forEach(b => b.setAttribute('aria-pressed', +b.dataset.n === n)); const st = App.st; if (!st) return; const go = await dress(st, { ...castOf(song()), count: n }, { dir: BASE + 'm/', v: V }); go(); st.setWave(song().bars); App.wallV++; App.dirty = true; kick(); }
function prefetch(i) { const S = SONGS[(i + SONGS.length) % SONGS.length]; const c = castOf(S); for (const x of [...c.cast, ...c.deco]) App.st?.load(x.m, BASE + 'm/' + x.m + '.bin?v=' + V).catch(() => {}); if (App.deck.ctx) App.deck.fetch(S.no, BASE + S.audio + '?v=' + V).catch(() => {}); }
const tw = new Set(); function tween(d, f) { return new Promise(r => { const t0 = clock(); if (!App.st) { f(1); return r(); } const o = { step() { const t = clamp((clock() - t0) / d); f(t); App.dirty = true; if (t >= 1) { tw.delete(o); r(); } } }; tw.add(o); if (!App.vis || document.hidden) { f(1); tw.delete(o); r(); } kick(); }); }
// 針が落ちる時だけ、カメラが針に寄る（寄る .5秒 → 落ちる → 引く 1秒）
function cine() { if (reduce.matches || !App.st || App.dock || App.story > .3 || !App.vis) return; const t = App.cineTok = {}; App.cineOn = true; ROOT.classList.add('is-cine'); const set = (d, a, b, e) => tween(d, q => { if (App.cineTok === t) App.cine = mix(a, b, e(q)); }); const from = App.cine || 0; set(.42, from, 1, q => 1 - (1 - q) ** 3).then(() => wait(.62)).then(() => { if (App.cineTok === t) setTimeout(() => App.cineTok === t && ROOT.classList.remove('is-cine'), 420); }).then(() => set(1.05, 1, 0, q => q * q * (3 - 2 * q))).then(() => { if (App.cineTok === t) { App.cineOn = false; App.cine = 0; ROOT.classList.remove('is-cine'); } }); }
async function start() {
  const S = song(), d = App.deck, tok = App.tok; App.playing = true; App.ended = false; App.lock = false; ROOT.classList.add('is-playing'); label(); App.wT = App.map ? App.map.rps : .9; kick(); d.loading = S.no; App.armTo = [IN0, 1];
  try { const ok = d.id === S.no && d.now() < d.dur - .5 ? true : await d.load(S.no, BASE + S.audio + '?v=' + V, 0); if (!ok || tok !== App.tok || !App.playing) return; }
  catch (e) { console.warn(e); if (tok !== App.tok) return; App.playing = false; App.wT = 0; App.armTo = idle(); ROOT.classList.remove('is-playing'); label(); toast('音を読みこめませんでした。もう一度、押してみてください。', true); return; }
  cine(); media(S); toast('再生中：' + S.title); d.motor(true, .3); await wait(App.st ? .62 : 0); if (tok !== App.tok || !App.playing) return;
  const pos = d.now(), prog = pos / d.dur; App.armTo = [mix(IN0, IN1, prog), 0]; await wait(.2); if (tok !== App.tok || !App.playing) return; d.needle(true);
  // いまの盤の向きに、いちばん近い「拍の頭」を合わせる
  const a = App.map.turn(d.now()), n = Math.round(App.A - a); App.off = n; App.err = App.A - (a + n); App.tt = null; App.lock = true; hit(tok);
}
/** 針がふれた瞬間：白い波がみぞを走り、近い子から順にとびはねる */
function hit(tok) { const st = App.st; if (!st || reduce.matches) return; const r = App.armA * Math.PI / 180, x = ARM.x + ARM.L * Math.cos(r), z = ARM.z + ARM.L * Math.sin(r); tween(1.2, t => { if (tok !== App.tok) { st.hit = [0, 0, -1, 0]; return; } const s = t * 1.2; st.hit = t < 1 ? [x, z, s, .30] : [0, 0, -1, 0]; if (!App.swapping) st.off = t < 1 ? [0, -.10 * Math.exp(-6 * s) * Math.sin(15 * s), 0] : [0, 0, 0]; }); }
function stop(end) { App.cineTok = null; App.cineOn = false; ROOT.classList.remove('is-cine'); if (App.cine > 0) { const f = App.cine; tween(.6, q => App.cine = mix(f, 0, q)); } const d = App.deck; App.playing = false; App.lock = false; App.w = App.deck.rate * (App.map?.rps || 1); App.wT = 0; ROOT.classList.remove('is-playing'); d.motor(false, .38); setTimeout(() => { if (!App.playing) { d.needle(false); App.armTo = idle(); } }, 500); setTimeout(() => { if (!App.playing) d.ctx?.suspend(); }, 2600); label(); if (navigator.mediaSession) navigator.mediaSession.playbackState = 'paused'; kick(); }
const wait = s => new Promise(r => setTimeout(r, s * 1000));
/** おまかせ：19枚をぱらぱらめくる（1枚ごとにTJが1コマ進むので、めくるとおどる）→ 止まった1曲をかける */
async function any(b) {
  if (App.rolling) return; App.rolling = true; App.deck.start().catch(() => {});
  const N = SONGS.length, jk = $('.jk', b), sp = $('p span', b.parentNode), was = [...jk.childNodes], txt = sp.textContent; let n; do n = Math.floor(Math.random() * N); while (n === App.i);
  const q = $('.box .sleeve[data-song="' + (n + 1) + '"]');
  if (!reduce.matches) {
    const im = $$('.box .sleeve[data-song] img').map(g => { const o = new Image(); o.src = g.currentSrc || g.src; o.alt = ''; return o; });
    await Promise.race([Promise.all(im.map(o => o.decode().catch(() => {}))), wait(1.5)]);
    for (let k = 26; k >= 0; k--) { const j = (n - k + N * 2) % N; jk.replaceChildren(im[j]); sp.textContent = SONGS[j].name; await wait(k > 7 ? .083 : .083 + (8 - k) ** 2 * .006); }
    await wait(.35);
  }
  q.scrollIntoView({ block: 'center', behavior: reduce.matches ? 'auto' : 'smooth' }); q.click(); await wait(1.2); jk.replaceChildren(...was); sp.textContent = txt; App.rolling = false;
}
function toggle() { App.deck.start().catch(() => {}); App.playing ? stop() : start(); App.touched = true; }

// ---------------- 毎コマ
let raf = 0, last = 0; function kick() { if (!raf && !App.hold && App.vis && !document.hidden) { last = clock() - .016; raf = requestAnimationFrame(frame); } /* 1コマ目の進みを0にしない（0だと「止まった」とまちがえて、そこで終わる） */ }
function frame() {
  raf = 0; const st = App.st, t = clock(), dt = Math.min(.05, t - last); last = t; for (const o of [...tw]) o.step(); const d = App.deck; let moving = false; if (!st) { hud(); return; } if (App.life > 0 && !App.playing) { App.life -= dt; if (App.life <= 0 && App.wT < .1) App.wT = 0; }
  // 角度
  if (App.drag) { moving = true; }
  else if (App.lock && App.map) { const m = d.now(); App.tt = App.tt == null || Math.abs(m - App.tt) > .12 || d.on === false ? m : App.tt + dt * d.rate + (m - App.tt) * .06; const a = App.map.turn(App.tt) + App.off; App.err *= Math.exp(-dt * 3.2); const nA = a + App.err; App.w = dt > 0 ? mix(App.w, (nA - App.A) / dt, .25) : App.w; App.A = nA; moving = true; atEnd(); }
  else { const k = App.wT > App.w ? 2.4 : App.free ? .55 : 1.5; App.w += (App.wT - App.w) * (1 - Math.exp(-dt * k)); if (Math.abs(App.w) < .004 && !App.wT) App.w = 0; App.A += App.w * dt; moving = App.w !== 0 || !!App.wT; }
  // 針：内がわへ行き来する間は、人形の上を高くまたぐ。落とす前は、盤をのぞきこんで待つ
  if (App.armG) {
    let [ta, tu] = App.armTo || [REST, 1]; if (!App.playing && App.story > .3 && App.lay?.tall) { ta = REST; tu = 1; } if (App.playing && App.lock) ta = mix(IN0, IN1, Math.round(clamp(d.now() / d.dur) * 5) / 5); const oa = App.armA, ou = App.armUp, inn = q => q > IN1 + 1, far = Math.abs(ta - oa) > 1.5, high = far && (inn(oa) || inn(ta)); const up = high ? 3.3 : far ? Math.max(1, Math.min(ou, 1)) : tu;
    App.armUp += clamp(up - ou, -dt * (ou > 1.05 ? 9 : 6), dt * 8); if (!far || App.armUp > (high ? 2.7 : .6)) { const v = ta - oa; App.armA += clamp(v * (far ? .22 : .2) * dt * 60, -dt * 130, dt * 130); }
    let mv = Math.abs(oa - App.armA) > .02 || Math.abs(ou - App.armUp) > .002; if (App.armUp > 1.5 && App.life > 0) { const k = App.touched ? 0 : 1, b = (t - 1) % 3.9; App.blink = b < .16 ? Math.sin(b / .16 * Math.PI) : 0; App.look = [.42 * Math.sin(t * .9) * Math.sin(t * .37), .10 * Math.sin(t * 1.7), .12 * Math.sin(t * .6)]; mv = true; } else if (App.blink) { App.blink = 0; mv = true; }
    if (mv) { poseArm(); App.dirty = true; } if (far || mv) moving = true;
  }
  // カメラ
  const c = camTarget(), k = 1 - Math.exp(-dt * (App.cineOn ? 9 : 5.5)); let cm = 0; for (const q in c) { const n = spring(st.cam[q], c[q], k); cm = Math.max(cm, Math.abs(n - st.cam[q]) / (q === 'ap' ? 100 : 1), Math.abs(c[q] - n) > 1e-2 ? 1e-3 : 0); st.cam[q] = Math.abs(c[q] - n) < 1e-4 ? c[q] : n; } if (cm > 2e-4) { App.dirty = true; moving = true; }
  // シャッター：速く回っている間だけ、1/16回転ごとの絵を見せる
  const sp = App.lock && !App.drag ? App.map.rps * Math.abs(d.rate) : Math.abs(App.w), on = App.shutter && sp > (App.isOn ? .22 : .30) && (!!App.dock || !(App.story > .25 && App.story < 2.55)); let ang = App.A * TAU; if (on) ang = Math.floor(App.A * 16 + 1e-3) * F; App.isOn = on; ang += Math.PI / 2; if (reduce.matches && !App.drag && !App.free) ang = Math.PI / 2 + Math.round(App.A - .5) * 0; if (Math.abs(ang - App.lastA) > 1e-5) App.dirty = true;
  st.bare = App.dock ? App.dockKind === 'jk' : !!App.lay?.tall; /* スマホでは傘を外す（題字がかくれるため） */ const ht = App.dock ? 0 : ease(clamp((App.story - 3.15) / .7)) * 7; if (st.hat !== ht) { st.hat = ht; App.dirty = true; }
  const wo = (App.swapping ? App.wa ?? 1 : 1) * (App.dock ? (App.dockKind === 'pic' ? 0 : 1) : Math.min(1 - clamp(App.story * 1.9), 1 - clamp((App.cine || 0) * 2.4))); if (st.wallOn !== wo) { st.wallOn = wo; App.dirty = true; }
  if (App.dirty) { App.dirty = false; App.lastA = ang; App.frames = (App.frames || 0) + 1;
    const steady = on && cm <= 2e-4 && !tw.size && !App.drag; App.steady = steady ? (App.steady || 0) + 1 : 0;
    if (steady) { const c = st.cam, key = [App.i, App.armA.toFixed(2), App.armUp.toFixed(2), st.wallOn, App.wallV, ...Object.values(c).map(v => v.toFixed(4))].join(); if (st.play(ang, ((Math.floor(App.A * 16) % 16) + 16) % 16, key, App.steady > 6 ? (cv.clientWidth < 700 ? 1.1e8 : 2.1e8) : 0)) App.hits = (App.hits || 0) + 1; }
    else st.render(ang, on ? Math.floor(App.A * 16) : t * 8, null, App.rs); }
  if (App.rs < 1 && !moving && !App.crisp) { App.crisp = 1; st.render(App.lastA, 0); } if (moving) App.crisp = 0;
  hud(); perf(dt, moving); if (moving || tw.size || App.drag) raf = App.vis && !document.hidden ? requestAnimationFrame(frame) : 0;
}
// 動いている間だけ、重ければ粗く描く（止まったら、くっきり描き直す）
let slow = .016; function perf(dt, moving) { if (!moving || App.steady || dt >= .05 && slow < .02) return; slow = mix(slow, dt, .10); if (slow > .024 && App.rs > .5) { App.rs = Math.max(.5, App.rs - .12); slow = .018; } else if (slow < .0175 && App.rs < 1) { App.up = (App.up || 0) + 1; if (App.up > 240) { App.up = 0; App.rs = Math.min(1, App.rs + .1); } } }
function size(force) { const st = App.st; if (!st || !cv.clientWidth) return; const w = cv.clientWidth, h = cv.clientHeight; App.dpr ??= Math.min(devicePixelRatio || 1, w < 700 ? 2 : 1.6, Math.sqrt(3.2e6 / (w * h))); st.resize(w, h, App.dock ? Math.min(2, devicePixelRatio || 1) : App.dpr); const was = App.wallTall; layout(); if (App.wallC) { if (was !== App.lay.tall) wall(song()); else st.wallR = wallRect(); } App.dirty = true; kick(); }

// ---------------- 盤をつかんで回す
function discAngle(e) { const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * 2 - 1, y = 1 - (e.clientY - r.top) / r.height * 2, M = App.st.IVP, un = z => { const w = M[3] * x + M[7] * y + M[11] * z + M[15]; return [0, 1, 2].map(i => (M[i] * x + M[4 + i] * y + M[8 + i] * z + M[12 + i]) / w); }, a = un(-1), b = un(1), t = (.25 - a[1]) / (b[1] - a[1]), p = [a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t]; return t > 0 && t < 1 ? [Math.atan2(p[1], p[0]), Math.hypot(...p)] : null; }
function grab() {
  const down = e => { App.moved = false; if (e.button || !App.map) return; const h = discAngle(e); if (!h || h[1] > 3.2) return; App.touched = true; App.drag = { th: h[0], A: App.A, t: clock(), v: 0, x: e.clientX, y: e.clientY, live: e.pointerType === 'mouse', id: e.pointerId, r: h[1] }; if (App.drag.live) { try { cv.setPointerCapture(e.pointerId); } catch {} cv.classList.add('grab'); scr(); } kick(); };
  const scr = () => { if (App.playing && App.lock) App.deck.scratch(clamp(App.map.time(App.A - App.off), 0, App.deck.dur)); };
  const move = e => { const g = App.drag; if (!g) return; if (Math.hypot(e.clientX - g.x, e.clientY - g.y) > 7) App.moved = true; if (!g.live) { const dx = Math.abs(e.clientX - g.x), dy = Math.abs(e.clientY - g.y); if (dy > 8 && dy > dx) { App.drag = null; return; } if (dx < 7) return; g.live = true; cv.classList.add('grab'); try { cv.setPointerCapture(e.pointerId); } catch {} }
    const h = discAngle(e); let da; if (h && h[1] > .25) { da = h[0] - g.th; da -= Math.round(da / TAU) * TAU; g.th = h[0]; if (Math.abs(da) > 1) da = 0; } else da = 0; const t = clock(), d = da / TAU; App.A += d; g.v = mix(g.v, d / Math.max(.004, t - g.t), .35); g.t = t; App.w = g.v; scr(); App.dirty = true; kick(); };
  const up = () => { const g = App.drag; if (!g) return; App.drag = null; cv.classList.remove('grab'); if (!g.live) { return; } if (App.playing) { App.deck.motor(true, .12); const a = App.map.turn(App.deck.now()) + App.off; App.err = App.A - a; App.tt = null; } else { App.w = clock() - g.t > .12 ? 0 : clamp(g.v, -3, 3); App.wT = 0; App.free = true; if (Math.abs(App.w) > .3) say('spin'); } kick(); };
  cv.addEventListener('pointerdown', down); cv.addEventListener('pointermove', e => { if (App.drag) move(e); else if (e.pointerType === 'mouse' && !reduce.matches) { App.ptr = [e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight * 2 - 1)]; kick(); } }); cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', () => { App.drag = null; cv.classList.remove('grab'); if (App.playing) App.deck.motor(true, .12); });
}

// ---------------- 画面の文字・ボタン
function poster(S) { const s = $('.poster source'), i = $('.poster img'); if (!i) return; s.srcset = BASE + 'image/stage/' + S.slug + '-tall.webp?v=' + V; i.src = BASE + 'image/stage/' + S.slug + '-wide.webp?v=' + V; }
function ui(S) { if (ROOT.classList.contains('no-gl')) poster(S);
  const p = S.pal, r = ROOT.style; for (const k of ['bg', 'disc', 't2', 't1b', 'wall', 'ink']) r.setProperty('--' + k, p[k]); r.setProperty('--rev', (60 * S.beat.loop / S.beat.bpm).toFixed(3) + 's'); $('meta[name=theme-color]')?.setAttribute('content', p.bg);
  App.tintH = 5 + ((App.tintH || 5) - 4) % 6; $$('.tint').forEach(t => t.style.height = App.tintH + 'px'); clearTimeout(App.tintT); App.tintT = setTimeout(() => $$('.tint').forEach(t => t.replaceWith(t.cloneNode())), 900); // iPhoneのSafariに、上下のバーの色を取り直させる（高さを1px変える → 色が変わり終わってから、新しい帯に取りかえる。片方だけでは効かない）
  const set = (k, v) => $$('[data-s=' + k + ']').forEach(e => e.textContent = v); set('no', String(S.no).padStart(2, '0')); $$('[data-s=title]').forEach(e => { e.textContent = ''; S.br.split('|').forEach((t, i) => { i && e.append(document.createElement('wbr')); const w = document.createElement('span'); w.className = 'w'; w.textContent = t.trim(); e.append(w); t.endsWith(' ') && e.append(' '); }); }); set('name', S.name); $$('[data-s=note]').forEach(e => { e.textContent = ''; S.note.split('|').forEach((t, i) => { i && e.append(document.createElement('wbr')); e.append(t); }); }); set('dur', S.dur);
  $$('[data-h=spotify]').forEach(a => a.href = 'https://open.spotify.com/track/' + S.spotify); $$('[data-h=apple]').forEach(a => a.href = S.apple); $$('[data-h=page]').forEach(a => a.href = BASE + 'songs/' + S.slug + '/');
  $$('[data-song]').forEach(b => { const on = +b.dataset.song === S.no; b.classList.toggle('is-on', on); if (b.closest('.shelf')) on ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current'); if (on && b.closest('.shelf')) { const s = b.closest('.shelf'); s.scrollTo({ left: b.offsetLeft - s.clientWidth / 2 + b.offsetWidth / 2, behavior: reduce.matches ? 'auto' : 'smooth' }); } });
}
function label() { $$('[data-act=play]').forEach(b => { const t = $('.lbl', b), m = $('small', b); if (t) t.textContent = App.playing ? '針を上げる' : '針を落とす'; if (m) m.textContent = App.playing ? 'とめる' : '30秒の試聴'; }); $$('.sleeve[data-song], .pic[data-song]').forEach(b => { const on = App.playing && +b.dataset.song === song().no; b.classList.toggle('is-play', on); b.setAttribute('aria-pressed', on); const p = $('.pb path', b); if (p) p.setAttribute('d', on ? 'M7 5h4v14H7zM13 5h4v14h-4z' : 'M8 5v14l11-7z'); }); }
let flips = []; function flipTo(n) { n = ((n % 16) + 16) % 16; if (n === App.fl) return; App.fl = n; for (const f of flips) if (f.on) f.style.backgroundPosition = (n % 4) / 3 * 100 + '% ' + Math.floor(n / 4) / 3 * 100 + '%'; }
const fio = new IntersectionObserver(es => es.forEach(({ target: f, isIntersecting: v }) => { f.on = v; if (v && f.dataset.bg) { f.style.backgroundImage = 'url(' + f.dataset.bg + ')'; f.removeAttribute('data-bg'); } if (v) App.fl = -1; }), { rootMargin: '500px' }); addEventListener('scroll', () => { if (!App.playing) flipTo(Math.floor(scrollY / 34)); }, { passive: true });
const scan = () => { fio.disconnect(); flips = $$('.sheet .f, .clay'); flips.forEach(f => fio.observe(f)); }; scan();
/** 曲のページで曲が変わったら、下の説明・題名・URLも、その曲のページの物に入れかえる（舞台が見えている間だけ。読んでいる途中では変えない） */
const SUB = !!sec && !sec.classList.contains('has-story'); let at = SUB ? App.i : -1, turning = 0;
async function turn() {
  if (!SUB || at === App.i || App.dock || App.stageVis === false) return; const S = song(), i = App.i, my = ++turning, u = new URL(BASE + 'songs/' + S.slug + '/', location.href);
  try { const r = await fetch(u); if (!r.ok) throw r.status; const D = new DOMParser().parseFromString(await r.text(), 'text/html'), nx = [...$('#main', D).children].filter(e => e.id !== 'stage'); if (my !== turning || !nx.length || App.dock || App.stageVis === false) return;
    $$('#main > *').forEach(e => e.id === 'stage' || e.remove()); $('#main').append(...nx.map(e => document.adoptNode(e))); $('.intro').replaceWith(document.adoptNode($('.intro', D)));
    document.title = D.title; for (const q of ['meta[name=description]', 'meta[property="og:url"]', 'meta[property="og:title"]', 'meta[property="og:image"]']) { const a = $(q), b = $(q, D); a && b && (a.content = b.content); } const c = $('link[rel=canonical]'); c && (c.href = $('link[rel=canonical]', D).href); at = i; history.replaceState(null, '', u); scan(); label(); }
  catch (e) { console.warn('turn', e); }
}
/** この曲を、友だちに送る（スマホは共有の画面・パソコンはリンクをコピー） */
async function share() {
  const S = song(), url = new URL(BASE + 'songs/' + S.slug + '/', location.href).href; if (navigator.share && matchMedia('(pointer: coarse)').matches) { try { await navigator.share({ title: S.title + '｜TJ', url }); return; } catch (e) { if (e.name === 'AbortError') return; } }
  try { await navigator.clipboard.writeText(url); toast('「' + S.title + '」のリンクをコピーしました。', true); } catch { toast(url, true); }
}
let hudT = 0; function hud() { if (App.playing) flipTo(Math.floor(App.A * 16)); const t = clock(); if (t - hudT < .1) return; hudT = t; const d = App.deck, p = d.id === song().no ? clamp(d.now() / d.dur) : 0; ROOT.style.setProperty('--p', p.toFixed(4)); const rp = $('.rpm b'); if (rp) rp.textContent = Math.abs(App.w * 60).toFixed(0); ROOT.classList.toggle('is-alive', !!App.isOn); }
const live = $('#live'); let sayT; function toast(m, show) { if (live) live.textContent = m; if (!show) return; let e = $('.say'); if (!e) { e = document.createElement('p'); e.className = 'say'; e.setAttribute('aria-hidden', 'true'); document.body.append(e); } e.textContent = m; e.hidden = false; clearTimeout(sayT); sayT = setTimeout(() => e.hidden = true, 5000); }
function say(k) { ROOT.classList.add('said-' + k); }
async function next(auto) { if (App.dock) { const el = App.dockKind === 'jk' && slot((App.i + 1) % SONGS.length + 1); if (el) { cv.style.opacity = 0; dock(el, 'jk'); } } await put(App.i + 1, { play: true }); }
function media(S) { const m = navigator.mediaSession; if (!m) return; try { m.metadata = new MediaMetadata({ title: S.title, artist: 'TJ', album: '魚歌 - UO-UTA -', artwork: [{ src: BASE + 'image/sleeve/' + S.slug + '-960.webp', sizes: '960x960', type: 'image/webp' }] }); m.playbackState = 'playing'; m.setActionHandler('play', () => !App.playing && toggle()); m.setActionHandler('pause', () => App.playing && toggle()); m.setActionHandler('nexttrack', () => put(App.i + 1, { play: true })); m.setActionHandler('previoustrack', () => put(App.i - 1, { play: true, dir: -1 })); } catch {} }
function wire() {
  document.addEventListener('click', e => { if (e.target === cv) { if (!App.playing && !App.moved && App.story < .2) toggle(); return; } const b = e.target.closest('button[data-act],button[data-song],button[data-n]'); if (!b) return; const a = b.dataset.act; if (a) App.deck.start().catch(() => {});
    if (a === 'play') toggle(); else if (a === 'next') next(); else if (a === 'prev') { put(App.i - 1, { play: true, dir: -1 }); } else if (a === 'any') any(b); else if (a === 'shutter') { App.shutter = !App.shutter; b.setAttribute('aria-pressed', !App.shutter); App.deck.muffle(!App.shutter); toast(App.shutter ? 'コマ見せに、もどしました。' : 'コマ見せを切りました。本当は、こう回っています。', true); kick(); } else if (a === 'share') share();
    else if (b.dataset.n) count(+b.dataset.n);
    else if (b.dataset.song) { App.deck.start().catch(() => {}); App.touched = true; const n = +b.dataset.song - 1, el = App.st && !App.stageVis && !reduce.matches ? (b.classList.contains('pic') ? b : $('.jk', b)) : null; if (n === App.i && App.playing && (!el || App.dock === el)) { stop(); return; }
      if (el) { cv.style.opacity = 0; dock(el, b.classList.contains('pic') ? 'pic' : 'jk'); } if (n === App.i) { cv.style.opacity = ''; if (App.playing) { label(); wall(song()); } else start(); } else put(n, { play: true, dir: n > App.i ? 1 : -1 }).then(() => 0); } });
}
function scrolls() {
  const story = $('.story'); let ly = scrollY; const on = () => { const y = scrollY, H = innerHeight; if (story) { const top = sec.offsetTop, s = clamp((y - top) / (H * 1.0), 0, 4.2); const p = App.story; App.story = Math.min(4, s); ROOT.classList.toggle('in-story', s > .22); $$('.story [data-p]').forEach(e => e.classList.toggle('on', Math.abs(s - +e.dataset.p) < .46)); if (!App.playing && s > .05 && s < 4.05 && !reduce.matches) { App.free = true; const d = (y - ly) / H; App.A += d * .55 * ease(clamp((s - 1.15) / .5)); if (s <= 2.55) { App.w = 0; App.wT = 0; } else { App.free = false; App.wT = s < 4.15 ? .85 : 0; } } if (p !== App.story) kick(); } ly = y; };
  addEventListener('scroll', on, { passive: true }); on();
  new IntersectionObserver(es => { const v = App.stageVis = es[es.length - 1].isIntersecting; ROOT.classList.toggle('off-stage', !v); if (v && App.dock) dock(null); if (!App.dock) App.vis = v; if (v && !App.swapping) turn(); if (App.vis) { App.dirty = true; kick(); } }, { rootMargin: '-18% 0px 0px' }).observe(sec); document.addEventListener('visibilitychange', () => { if (!document.hidden) { App.dirty = true; kick(); } });
}
function atEnd() { const d = App.deck; if (App.playing && App.lock && !App.ended && d.id === song().no && d.now() > d.dur - .35) { App.ended = true; next(true); } }
// 電話などで音が止められたら、画面もいっしょに止める
App.deck.onhalt = () => { if (App.playing) stop(); };
// 画面の外でも、曲の終わりで次へ
setInterval(() => { if (App.playing && App.lock && (!App.st || !App.vis || document.hidden)) { const d = App.deck; if (App.map) App.A = App.map.turn(d.now()) + App.off; hud(); atEnd(); } }, 60);
addEventListener('pageshow', e => { if (e.persisted) { App.dirty = true; kick(); } });
// ページを開いた時：先に出している静止画（からの盤）とつなぎ目なく入れかわり、人形が1体ずつ立つ → 傘がかぶさる
async function arrive() {
  const st = App.st, done = () => { st.off = [0, 0, 0]; st.pop = 1; App.swapping = false; App.dirty = true; ROOT.classList.add('is-open'); };
  if (reduce.matches || App.story > .1 || scrollY > 40) return done(); App.swapping = true; const tok = App.tok; st.pop = 0; App.wa = 1; setTimeout(() => ROOT.classList.add('is-open'), 800);
  await tween(1.7, t => { if (tok !== App.tok) return; const s = t * 1.7 - .3, h = clamp(s / 1.3); st.off = [0, -.05 * Math.sin(clamp(s / .22) * Math.PI), 0]; st.pop = h; App.w = mix(App.w, .055, .05); st.topDirty = true; });
  done();
}
// 針を落とす前：ゆっくり回って待つ（40秒さわらなければ、止まって休む）
function peek() { if (reduce.matches || App.touched || App.playing) return; App.free = false; App.wT = .055; App.life = 40; kick(); }

Object.assign(App, { rest: REST, poseArm }); // 静止画の撮影用（_dev/posters.mjs）
export async function boot() {
  wire(); ui(song()); if (!cv) return; let st;
  try { const q = innerWidth < 700 || (navigator.hardwareConcurrency || 8) < 5 ? .5 : 1; if (location.search.includes('gl=off')) throw 0; st = App.st = new Stage(cv, { q, force: location.search.includes('gl=1') }); } catch (e) { ROOT.classList.add('no-gl'); App.map = beatMap(song().beat); scrolls(); return; }
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); if (App.dock) dock(null); ROOT.classList.remove('gl-on'); ROOT.classList.add('no-gl'); App.st = null; poster(song()); });
  try { App.hold = true; size(); Object.assign(st.cam, App.lay.hero); st.setPal(song().pal); App.armA = REST; App.armUp = 1; const [M] = await Promise.all([st.load('arm', BASE + 'm/arm.bin?v=' + V), st.warm()]); App.armG = mkArm(st, M); poseArm(); await put(App.i, { play: false, anim: false }); size(); App.swapping = true; st.pop = 0; await st.first(App.rs); App.swapping = false; App.hold = false; ROOT.classList.add('gl-on'); arrive(); st.render(Math.PI / 2, 0, null, App.rs); }
  catch (e) { console.error(e); App.hold = false; App.st = null; ROOT.classList.add('no-gl'); App.map = beatMap(song().beat); poster(song()); scrolls(); return; }
  new ResizeObserver(() => size()).observe(cv); grab(); scrolls(); App.ready = true; document.title.length; kick(); peek();
}
boot();
