// 曲の主役（担当A）。姿勢の関数は (P, ph, i, n)。ph=0..1 が1周期
import { TAU, clamp } from './math.js';
import { swim, still } from './pose.js';
const S = Math.sin, C = Math.cos, ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const bump = (ph, c, w) => 1 - ss(w * .35, w, Math.abs(((ph - c) % 1 + 1.5) % 1 - .5)); // ph=c のまわりだけ 1
/** 泳ぎに、もう1つの動きを足す */
const plus = (base, fn) => (M, o) => { const f = base(M, o), e = fn(M, o), g = (P, ph, i, n) => { f(P, ph, i, n); e(P, ph, i, n); }; g.hop = f.hop; return g; };
// クロホシイシモチ：口をあけて、くわえた卵を見せて、またしまう
const eggy = plus(swim, M => { const B = M.bi; return (P, ph) => { const o = bump(ph, .70, .36); P.r[B.jaw] = [0, 0, -.80 * o]; P.s[B.egg] = Math.max(.0001, o); P.t[B.egg] = [.030 * o, -.026 * o, 0]; }; });
// ニジギンポ：びんから、にゅっと出て、きょろきょろして、すっともどる（しっぽは、びんの中で見えないので縮めてある）
const peek = (M, { out = .50, back = -.12 } = {}) => { const B = M.bi; return (P, ph) => {
  const o = ss(.02, .30, ph) * (1 - ss(.80, .97, ph)), a = ph * TAU * 2, w = ss(.24, .38, ph) * (1 - ss(.74, .84, ph)), t = .55 * w * S(a - 1.4), up = .30 * w;
  P.root = [back + out * o, .22 * S(up), -.22 * S(t)]; P.r[B.s0] = [0, t, up]; P.r[B.s1] = [0, -t * .5, -up * .5]; P.r[B.s2] = [0, -t * .5, -up * .5]; P.s[B.s2] = [.55, .8, .8]; P.s[B.s4] = [.6, .8, .8];
  const f = ss(.72, 1, o); // びんの中では、胸びれを小さくたたむ（壁をつきぬけない）
  for (const z of [1, -1]) { const k = B['pec' + (z > 0 ? 'R' : 'L')]; P.r[k] = [z * (.3 * f + .8 * w * S(a * 2)), z * (-.5 + .7 * f), 0]; P.s[k] = .25 + .75 * f; }
}; };
// イソギンチャク：触手の波が、ぐるっとまわる
const isoWave = (M, { amp = .42 } = {}) => { const B = M.bi; return (P, ph) => {
  const a = ph * TAU; P.s[0] = [1 + .03 * S(a), 1 - .05 * S(a), 1 + .03 * S(a)]; P.r[B.k0] = [.10 * S(a), 0, .10 * C(a)]; P.r[B.k1] = [.26 * S(a - .7), 0, .26 * C(a - .7)];
  for (let i = 0; i < 6; i++) { const q = (i + .5) / 6 * TAU, w = -.10 + amp * S(a - q); P.r[B['t' + i]] = [w * S(q), 0, -w * C(q)]; }
}; };
/** 背骨の骨を曲げたとき、からだのまん中（骨 at）が、いつも棒の上に来るように、全体をずらす */
const anchor = (M, P, at, y = 0, n = 's') => { const B = M.bi; let m = [1, 0, 0, 0, 1, 0, 0, 0, 1], p = [0, 0, 0], o0 = M.bones[B[n + 0]][1], o = o0;
  for (let i = 0; i <= at; i++) { const b = B[n + i], q = M.bones[b][1], d = [0, 1, 2].map(k => q[k] - o[k]); if (i) p = [0, 1, 2].map(k => p[k] + m[k * 3] * d[0] + m[k * 3 + 1] * d[1] + m[k * 3 + 2] * d[2]); o = q;
    const [, ry = 0, rz = 0] = P.r[b] || [], cy = C(ry), sy = S(ry), cz = C(rz), sz = S(rz), r = [cy * cz, -cy * sz, sy, sz, cz, 0, -sy * cz, sy * sz, cy], t = []; for (let a = 0; a < 3; a++) for (let c = 0; c < 3; c++) t.push(m[a * 3] * r[c] + m[a * 3 + 1] * r[c + 3] + m[a * 3 + 2] * r[c + 6]); m = t; }
  P.root = [o[0] - o0[0] - p[0], y + o[1] - o0[1] - p[1], o[2] - o0[2] - p[2]]; };
// ウツボ：長いからだで、横にも上下にも、にょろにょろ。口をぱくぱく
const nyoro = (M, { amp = .46, up = .40, hop = .05, wave = .85 } = {}) => { const B = M.bi, hf = ph => hop * S(ph * TAU); const f = (P, ph) => {
  const a = ph * TAU, o = .5 - .5 * C(a * 2); P.r[B.s0] = [0, amp * .7 * S(a), .10 * C(a)];
  for (let i = 1; i < 9; i++) P.r[B['s' + i]] = [0, amp * (.8 + .4 * i / 8) * S(a - i * wave) * (i < 2 ? .4 : 1), up * S(a - i * wave * 1.1 + 1.2)]; P.r[B.jaw] = [0, 0, -.12 - .48 * o]; anchor(M, P, 4, hf(ph));
}; f.hop = hf; return f; };
/** 泳ぎ。まん中の骨 at を、棒の上にそろえる */
const swimA = (at, more) => (M, o) => { const f = swim(M, o), g = (P, ph, i, n) => { f(P, ph, i, n); anchor(M, P, at, f.hop(ph)); more && more(M, P, ph); }; g.hop = f.hop; return g; };
// サビハゼ：砂の山から、つぎの砂の山へ、ぴょーん（17体の輪は、1周期でちょうど山1つぶん進む）
const hopper = (M, { h = .52, step = .864 / .78 } = {}) => { const B = M.bi, hf = ph => { const t = clamp((ph - .20) / .70); return h * 4 * t * (1 - t); }; const f = (P, ph) => {
  const t = clamp((ph - .20) / .70), air = t > 0 && t < 1 ? 1 : 0, go = t, sq = air ? 0 : ph < .5 ? ss(0, .10, ph) * (1 - ss(.15, .20, ph)) : 0, a = ph * TAU;
  P.root = [(go - ph) * step, hf(ph) - .035 * sq, 0]; P.pitch = air ? .95 * (.5 - t) : -.05 * sq; P.s[B.s0] = air ? 1 : [1 + .05 * sq, 1 - .16 * sq, 1 + .08 * sq];
  for (let i = 1; i < 6; i++) P.r[B['s' + i]] = [0, .34 * S(a * 2 - i * .9) * (air ? 1 : .35), air ? .10 * (t - .5) * 2 : 0]; P.r[B.hige] = [.25 * S(a * 2), 0, air ? .9 * (.5 - t) - .3 : .35 * S(a * 4)];
  for (const z of [1, -1]) P.r[B['pec' + (z > 0 ? 'R' : 'L')]] = [z * (air ? -.7 + .5 * S(a * 4) : .3), z * (air ? .8 : .3), 0];
}; f.hop = hf; f.go = ph => (clamp((ph - .20) / .70) - ph) * step; return f; };
/** とんでいる間だけ出る、のびちぢみする棒 */
const hopRod = (fish, y, s, sw) => () => { const f = fish({ bi: {}, bones: [] }, sw); return (P, ph) => { P.root = [f.go(ph) * s, 0, 0]; P.s[0] = [1, Math.max(.0001, f.hop(ph) > .03 ? y + f.hop(ph) * s - .06 : 0), 1]; }; };
const poof = (M, { on = 1 } = {}) => { const B = M.bi; return (P, ph) => { const t = clamp(((ph + .10) % 1) / .42), z = on * (t < 1 ? Math.min(1, t * 7) * (1 - t * t) : 0); for (let i = 0; i < 6; i++) { const q = (i + .5) / 6 * TAU, e = 1 - (1 - t) ** 2; P.t[B['p' + i]] = [C(q) * .24 * e, .06 + .16 * e, S(q) * .22 * e]; P.s[B['p' + i]] = Math.max(.0001, 1.25 * z); } }; };
// ハコフグ：箱の体はそのまま、小さなひれを、ぱたぱたぱた
const boxy = (M, { hop = .13 } = {}) => { const B = M.bi, hf = ph => hop * S(ph * TAU); const f = (P, ph) => {
  const a = ph * TAU; P.root = [0, hf(ph), 0]; P.yaw = .30 * S(a * 2); P.roll = .16 * S(a * 2 + 1); P.pitch = .20 * C(a); P.r[B.t0] = [0, .55 * S(a * 2 - .9), 0]; P.r[B.t1] = [0, .60 * S(a * 2 - 1.8), 0];
  for (const z of [1, -1]) P.r[B['pec' + (z > 0 ? 'R' : 'L')]] = [0, z * (.18 + .50 * S(a * 4 + (z > 0 ? 0 : .6))), 0]; P.r[B.dor] = [.55 * S(a * 4), 0, 0]; P.r[B.ana] = [.55 * S(a * 4 + 2), 0, 0];
}; f.hop = hf; return f; };
// ネコザメの卵：ドリルみたいに、くるくる
const drill = (M, { hop = .10 } = {}) => (P, ph) => { P.yaw = -ph * TAU; P.root = [0, hop * (.5 + .5 * S(ph * TAU * 2)), 0]; };
export const CAST = {
  sorasuzume: { cast: [{ m: 'sorasuzume', n: 17, r: 2.2, y: .52, s: .78, under: .10, sw: { amp: .34, hop: .12 } }] },
  kurohoshi: { cast: [{ m: 'kurohoshi', n: 17, r: 2.2, y: .52, s: .78, under: .14, pose: eggy, sw: { amp: .30, hop: .10 } }],
    pal: { bg: '#6C7BEA', disc: '#2FB9C4', t2: '#FFD23F', t2b: '#FFC21F', t1b: '#FF8A76' } },
  nijiginpo: { cast: [{ m: 'nijiginpo', n: 16, r: 2.0, y: .19, s: 1.0, yaw: .8, rod: false, pose: peek }], deco: [{ m: 'bin', n: 16, r: 2.0, y: .0, s: 1.08, yaw: .8 }],
    pal: { bg: '#7FD3F0', disc: '#FF8A5C', t2: '#FFD23F', t2b: '#FFC21F', t1b: '#2FB9C4' } },
  nijiginpo_oyogu: { cast: [{ m: 'nijiginpo', n: 17, r: 2.2, y: .52, s: .80, under: .10, sw: { amp: .42, hop: .10, wave: 1.0 } }] },
  // 線が 1本＝ハマクマノミ／2本＝クマノミ／3本＝カクレクマノミ。種類ごとに別の輪
  kumanomi: { cast: [
    { m: 'kakurekumanomi', n: 17, r: 2.42, y: .52, s: .50, under: .16, off: 0, sw: { amp: .36, hop: .14, hops: 1, roll: .20 } },
    { m: 'kumanomi', n: 17, r: 2.12, y: .74, s: .56, under: .16, off: .34, sw: { amp: .32, hop: .12, hops: 1, roll: .16 } },
    { m: 'hamakumanomi', n: 17, r: 1.80, y: .84, s: .50, under: .16, off: .67, sw: { amp: .34, hop: .12, hops: 1, roll: .20 } }],
    deco: [{ m: 'isogin', n: 16, r: 2.16, y: 0, s: .86, pose: isoWave }], pal: { bg: '#7ADCE0', disc: '#4C6FE0', t2: '#FFF3DF', t2b: '#FFE0B8', t1b: '#FF7A4A' } },
  utsubo: { cast: [{ m: 'utsubo', n: 17, r: 2.20, y: .60, s: .73, yaw: .34, under: .12, pose: nyoro }], pal: { bg: '#FF9FB6', disc: '#2AA7A0', t2: '#FFF3DF', t2b: '#FFE0B8', t1b: '#7B5BD6' } },
  sabihaze: { cast: [{ m: 'sabihaze', n: 17, r: 2.2, y: .19, s: .78, rod: false, pose: hopper }], deco: [{ m: 'suna', n: 16, r: 2.2, y: 0, s: .92, pose: poof }, { m: 'rod', n: 17, r: 2.2, y: 0, s: 1, pose: hopRod(hopper, .19, .78) }],
    pal: { bg: '#8AD8EE', disc: '#F2B45C', t2: '#FF8A5C', t2b: '#FF7646', t1b: '#2FB9C4' } },
  dochizame: { cast: [{ m: 'dochizame', n: 17, r: 2.20, y: .60, s: .75, yaw: .38, under: .18, pose: swimA(3), sw: { amp: .30, wave: .8, hop: .10, roll: .12, pitch: .35, fin: .3 } }],
    pal: { bg: '#FFC94A', disc: '#3F7BE0', t2: '#FF6A5C', t2b: '#F2564A', t1b: '#2A3A63' } },
  hakofugu: { cast: [{ m: 'hakofugu', n: 17, r: 2.2, y: .58, s: .84, under: .20, pose: boxy }], pal: { bg: '#5CC4F2', disc: '#FF7F6B', t2: '#FFFDF6', t2b: '#2B2838', t1b: '#FFE02E' } },
  nekozame: { cast: [{ m: 'nekozame', n: 17, r: 2.14, y: .64, s: .75, yaw: .38, under: .22, pose: swimA(3), sw: { amp: .30, wave: .8, hop: .10, roll: .10, pitch: .35, fin: .3 } }], deco: [{ m: 'tamago', n: 16, r: 2.40, off: .5, y: .0, s: .62, pose: drill }],
    pal: { bg: '#9BE0C2', disc: '#5A7BE8', t2: '#FFD23F', t2b: '#FFC21F', t1b: '#FF8A5C' } },
};
