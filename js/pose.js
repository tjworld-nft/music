// ねんどの人形の姿勢。ph=0..1 が1まわり（16体ぶん）。ここで決めた形のまま、人形は動かない。
import { TAU, clamp, norm, cross, dot, sub } from './math.js';
const S = Math.sin, C = Math.cos;
const m3 = (x, y, z) => [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2]]; // 列→行
const mm = (a, b) => { const o = []; for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) o.push(a[r * 3] * b[c] + a[r * 3 + 1] * b[c + 3] + a[r * 3 + 2] * b[c + 6]); return o; };
const tr = a => [a[0], a[3], a[6], a[1], a[4], a[7], a[2], a[5], a[8]];
const frame = (d, u) => { const x = norm(d), z = norm(cross(x, u)), y = cross(z, x); return m3(x, y, z); };
const turn = (d0, u0, d1, u1) => mm(frame(d1, u1), tr(frame(d0, u0))); // 向き d0→d1
/** 2本の骨で目標に手をのばす（胸の座標で） */
function reach(M, P, sd, tgt, bend, aim, aimUp = [0, 1, 0]) {
  const o = n => M.bones[M.bi[n]][1], a = o('au' + sd), b = o('al' + sd), c = o('ha' + sd), L1 = Math.hypot(...sub(b, a)), L2 = Math.hypot(...sub(c, b));
  let v = sub(tgt, a), d = Math.min(Math.hypot(...v), (L1 + L2) * .998); v = norm(v); const x = (L1 * L1 - L2 * L2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, L1 * L1 - x * x));
  let n = sub(bend, v.map(q => q * dot(bend, v))); n = norm(n); const e = v.map((q, i) => q * x + n[i] * h), w = v.map(q => q * d), up = [0, 0, 1];
  const Ra = turn(sub(b, a), [1, 0, 0], e, cross(e, n).some(q => Math.abs(q) > 1e-6) ? cross(cross(e, n), e) : [1, 0, 0]);
  const Rb = turn(sub(c, b), [1, 0, 0], sub(w, e), cross(cross(sub(w, e), n), sub(w, e)));
  P.m[M.bi['au' + sd]] = Ra; P.m[M.bi['al' + sd]] = mm(tr(Ra), Rb);
  if (aim) P.m[M.bi['ha' + sd]] = mm(tr(Rb), turn([1, .12, 0], [0, 1, 0], aim, aimUp));
}
const face = (P, B, mouth, eye) => { for (const k of ['mA', 'mO', 'mS', 'eO', 'eC']) P.s[B[k]] = .0001; P.s[B[mouth]] = 1; P.s[B[eye]] = 1; };
const mic = (M, P, up = 0, sway = 0) => reach(M, P, 'R', [.158 + up * .02, .425 + up * .07, .098 + sway], [-.25, -1, .75], [.62, .62, -.55]);
export const TJ = {
  // 歌う：マイクを口に、からだをゆらして、反対の手でリズム
  sing(M) {
    const B = M.bi; return (P, ph) => {
      const a = ph * TAU, b2 = Math.abs(S(a)); // 1まわりで2拍
      P.root = [0, .030 * b2, 0]; P.r[B.hips] = [.10 * S(a), .22 * S(a), 0]; P.r[B.chest] = [.08 * S(a), .10 * S(a), -.03 + .05 * b2]; P.r[B.head] = [-.10 * S(a), -.16 * S(a), .06 + .10 * b2];
      P.r[B.cap] = [.05 * S(a - .7), 0, .05 * C(2 * a)]; P.s[B.cap] = [1.025 + .025 * C(2 * a), 1 - .06 * C(2 * a), 1.025 + .025 * C(2 * a)]; P.r[B.hair] = [.12 * S(a - .9), 0, .10 * S(2 * a - .5)];
      mic(M, P); const u = .5 + .5 * S(a + .4); reach(M, P, 'L', [.05 + .03 * u, .36 + .20 * u, -.24 - .01 * u], [-.2, -1, -.6], [.2, 1, -.35 + .5 * S(2 * a)], [-1, 0, 0]);
      legs(P, B, a, 1); face(P, B, Math.floor(ph * 16) % 8 < 5 ? 'mA' : 'mO', 'eC');
    };
  },
  // とぶ：両手を上げて、ぴょん
  jump(M) {
    const B = M.bi; return (P, ph) => {
      const t = (ph * 2) % 1, h = Math.max(0, S((t - .12) / .76 * Math.PI)), sq = t < .12 || t > .88 ? 1 : 0, a = ph * TAU; P.root = [0, .17 * h * (t > .12 && t < .88 ? 1 : 0) - .016 * sq, 0]; P.r[B.hips] = [0, .18 * S(a), 0]; P.r[B.head] = [.06 * S(a), 0, .10 - .16 * h];
      P.s[B.hips] = sq ? [1.05, .93, 1.05] : [1 - .03 * h, 1 + .05 * h, 1 - .03 * h]; P.r[B.cap] = [0, 0, -.05 * h]; P.s[B.cap] = [1.01 + .05 * (1 - h), 1.06 - .12 * (1 - h), 1.01 + .05 * (1 - h)]; P.r[B.hair] = [0, 0, .35 * h];
      mic(M, P, h * .4); reach(M, P, 'L', [.03, .40 + .19 * h, -.235], [-.1, -1, -.6], [.1, 1, -.4], [-1, 0, 0]); const k = .55 * h;
      P.r[B.luR] = [-.10 * h, 0, k * .8]; P.r[B.llR] = [0, 0, -k * 1.6]; P.r[B.luL] = [.10 * h, 0, -k * .5]; P.r[B.llL] = [0, 0, -k]; face(P, B, h > .25 ? 'mA' : 'mS', h > .5 ? 'eC' : 'eO');
    };
  },
  // ツイスト：こしをひねる
  twist(M) {
    const B = M.bi; return (P, ph) => {
      const a = ph * TAU, s = S(a); P.root = [0, -.012 + .012 * C(2 * a), 0]; P.yaw = .30 * s; P.r[B.hips] = [0, .30 * s, 0]; P.r[B.chest] = [.06 * s, -.52 * s, -.02]; P.r[B.head] = [-.10 * s, -.05 * s, .06]; P.r[B.cap] = [.07 * S(a - .8), .06 * s, 0]; P.r[B.hair] = [.16 * S(a - .9), 0, .05];
      mic(M, P, .1, .01 * s); reach(M, P, 'L', [.10 + .05 * s, .36, -.20 + .05 * s], [-.5, -1, -.4], [.8, .2, .5 * s], [0, 1, 0]); P.r[B.luR] = [-.12, 0, .22 * s + .10]; P.r[B.llR] = [0, 0, -.30 - .20 * s]; P.r[B.luL] = [.12, 0, -.22 * s + .10]; P.r[B.llL] = [0, 0, -.30 + .20 * s];
      face(P, B, Math.floor(ph * 8) % 2 ? 'mO' : 'mA', ph > .5 ? 'eC' : 'eO');
    };
  },
  // 手をふる（お問い合わせのページ）
  wave(M) {
    const B = M.bi; return (P, ph) => {
      const a = ph * TAU, s = S(a * 2), b = Math.abs(S(a)); P.root = [0, .022 * b, 0]; P.r[B.hips] = [.05 * S(a), .06 * S(a), 0]; P.r[B.chest] = [-.05 + .04 * S(a), .05 * S(a), .02]; P.r[B.head] = [.12 + .05 * S(a), .06 * S(a), .08]; P.r[B.cap] = [.05 * S(a - .7), 0, .03 * C(2 * a)]; P.s[B.cap] = [1.025 + .022 * C(2 * a), 1 - .05 * C(2 * a), 1.025 + .022 * C(2 * a)]; P.r[B.hair] = [.10 * S(a - .9), 0, .06 * S(2 * a)];
      mic(M, P, -.6); reach(M, P, 'L', [.12, .56 + .02 * b, -.27 - .075 * s], [-.1, -1, -.5], [.15, 1, -.7 * s - .1], [-1, 0, 0]); legs(P, B, a, .5); face(P, B, ph < .5 ? 'mA' : 'mS', ph > .30 && ph < .62 ? 'eC' : 'eO');
    };
  },
  // バラード：目をとじて、ゆっくり
  ballad(M) {
    const B = M.bi; return (P, ph) => {
      const a = ph * TAU, s = S(a); P.root = [0, .006 + .006 * C(a), 0]; P.r[B.hips] = [.05 * s, .10 * s, 0]; P.r[B.chest] = [.07 * s, .06 * s, .05]; P.r[B.head] = [.10 * s, .05 * s, .16 + .05 * C(a)]; P.r[B.cap] = [.05 * S(a - .6), 0, .03 * C(a)]; P.s[B.cap] = [1.02 + .02 * s, 1 - .045 * s, 1.02 + .02 * s]; P.r[B.hair] = [.10 * S(a - .8), 0, .06 * C(a)];
      mic(M, P); reach(M, P, 'L', [.12 + .03 * C(a), .37 + .05 * s, -.20], [-.3, -1, -.6], [.8, .5 + .3 * s, -.3], [0, 1, 0]); face(P, B, Math.floor(ph * 16) % 16 < 11 ? 'mA' : 'mO', 'eC');
    };
  },
};
function legs(P, B, a, k) { const r = Math.max(0, S(a)), l = Math.max(0, -S(a)); P.r[B.luR] = [-.05, 0, .55 * r * k]; P.r[B.llR] = [0, 0, -.95 * r * k]; P.r[B.ftR] = [0, 0, .3 * r * k]; P.r[B.luL] = [.05, 0, .55 * l * k]; P.r[B.llL] = [0, 0, -.95 * l * k]; P.r[B.ftL] = [0, 0, .3 * l * k]; }
/** 魚の泳ぎ：からだの骨に波を送る。hop=上下 */
export function swim(M, { amp = .30, loops = 1, wave = .9, hop = .10, hops = 1, pitch = .5, fin = .5, head = .25, roll = 0, n = 's' } = {}) {
  const B = M.bi, sp = Object.keys(B).filter(k => new RegExp('^' + n + '\\d+$').test(k)), hopFn = ph => hop * S(ph * TAU * hops); const f = (P, ph) => {
    const a = ph * TAU * loops, h = ph * TAU * hops; P.root = [0, hopFn(ph), 0]; P.pitch = pitch * hop * hops * 3 * C(h); P.roll = roll * S(h);
    sp.forEach((k, i) => { const u = i / (sp.length - 1); P.r[B[k]] = [0, amp * (head + (1 - head) * u) * S(a - i * wave), 0]; });
    for (const k in B) { if (/^pec/.test(k)) { const z = k.endsWith('R') ? 1 : -1; P.r[B[k]] = [z * (.25 + fin * S(a * 1 + 1)), z * .2, 0]; } }
  }; f.hop = hopFn; return f;
}
/** 置いてあるもの：ゆらゆら・ぷくぷく */
export function still(M, { sway = 0, hop = 0, hops = 1, sq = 0, spin = 0, n = 'k' } = {}) {
  const B = M.bi, ks = Object.keys(B).filter(k => new RegExp('^' + n + '\\d+$').test(k)), hopFn = ph => hop * (.5 - .5 * C(ph * TAU * hops)); const f = (P, ph) => {
    const a = ph * TAU; P.root = [0, hopFn(ph), 0]; P.yaw = spin * a; const q = sq * S(a * hops); P.s[0] = [1 + q * .6, 1 - q, 1 + q * .6]; ks.forEach((k, i) => P.r[B[k]] = [sway * S(a - i * .8), 0, sway * .6 * C(a - i * .8)]);
  }; f.hop = hopFn; return f;
}
export const puff = still;
