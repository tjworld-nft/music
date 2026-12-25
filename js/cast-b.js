// 曲の主役：担当B
import { TAU, clamp } from './math.js';
import { swim, still } from './pose.js';
const S = Math.sin, C = Math.cos, PI = Math.PI;
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
// アカテガニ：足をカサカサ、ハサミを上げてカチカチ
function crab(M) {
  const B = M.bi; return (P, ph) => {
    const a = ph * TAU, w = a * 2; P.root = [0, .035 * Math.abs(S(a)), .03 * S(a)]; P.roll = .07 * S(a);
    for (const [k, z] of [['R', 1], ['L', -1]]) {
      const sd = z > 0 ? 0 : PI;
      for (let i = 0; i < 4; i++) { const q = w + i * PI * .5 + sd, up = Math.max(0, S(q)); P.r[B[`l${k}${i}u`]] = [-z * (.34 * up) + .16 * C(q), 0, 0]; P.r[B[`l${k}${i}d`]] = [z * .10 * up + .22 * C(q), 0, 0]; }
      const t = a + sd, up = .5 + .5 * S(t); P.r[B['a' + k]] = [-z * (-.06 + .22 * up), 0, 0]; P.r[B['c' + k]] = [z * (.34 - .30 * up), 0, 0];
      P.r[B['f' + k]] = [-z * .62 * (.5 + .5 * C(a * 2 + sd * .5)), 0, 0]; P.r[B['e' + k]] = [z * .10 + .10 * S(a - .6), 0, 0];
    }
  };
}
// ウミウシ：からだに波を送って、はって進む
const crawl = ({ h = .11, z = .05, off = 0 } = {}) => M => {
  const B = M.bi; return (P, ph) => {
    const a = (ph + off) * TAU, at = i => { const q = a + i * 1.45; return [.055 * C(q), h * Math.pow(.5 + .5 * S(q), 1.6), z * S(a + i * .9)]; }; let p = [0, 0, 0];
    for (let i = 0; i < 5; i++) { const o = at(i); P.t[B['s' + i]] = o.map((v, j) => v - p[j]); p = o; }
    P.r[B.hd] = [.10 * S(a), .22 * S(a + .5), .16 * C(a)];
    P.r[B.rR] = [.18 * S(a - .8), 0, .28 * S(a - 1.2)]; P.r[B.rL] = [.18 * S(a - 1.4), 0, .28 * S(a - 1.8)];
    const g = .5 + .5 * S(a - 1); P.s[B.g] = [.80 + .40 * g, 1.12 - .24 * g, .80 + .40 * g]; P.r[B.g] = [0, 0, .12 * C(a)];
  };
};
// オトヒメエビ：両方のハサミを上下にふっておどる
function shrimp(M) {
  const B = M.bi; return (P, ph) => {
    const a = ph * TAU, b2 = Math.abs(S(a)); P.root = [0, .05 * b2, .05 * S(a)]; P.roll = .13 * S(a); P.yaw = .16 * S(a); P.r[B.body] = [0, 0, .06 + .08 * C(2 * a)];
    for (const [k, z] of [['R', 1], ['L', -1]]) {
      const u = S(a) * z; P.r[B['a' + k]] = [-z * (.08 + .30 * u), 0, 0]; P.r[B['c' + k]] = [-z * (.14 + .34 * u), 0, .10 * u]; P.r[B['h' + k]] = [z * (.18 - .20 * u), 0, 0]; P.r[B['f' + k]] = [-z * (.30 + .30 * C(2 * a)), 0, 0];
      for (let i = 0; i < 3; i++) { const q = 2 * a + i * PI * .66 + (z > 0 ? 0 : PI); P.r[B[`l${k}${i}`]] = [-z * .22 * Math.max(0, S(q)), 0, .16 * C(q)]; }
      for (let i = 0; i < 3; i++) { const q = a - i * .7 - .6; P.r[B[`w${k}${i}a`]] = [.16 * S(q), 0, .13 * C(q)]; P.r[B[`w${k}${i}b`]] = [.34 * S(q - 1), 0, .26 * C(q - 1)]; }
    }
    ['k0', 'k1', 'k2'].forEach((k, i) => P.r[B[k]] = [0, .16 * S(a - i * .8), .10 + (.12 + .08 * i) * C(2 * a - i * .7)]);
  };
}
// タツノオトシゴ・タツノイトコ：立ったまま、ふわふわ上下。しっぽがほどけて、また巻く
const upright = ({ hop = .16, off = 0, lean = 0, dx = 0 } = {}) => M => {
  const B = M.bi, H = ph => hop * S((ph + off) * TAU), f = (P, ph) => {
    const a = (ph + off) * TAU; P.root = [dx, H(ph), 0]; P.pitch = lean + .13 * C(a); P.roll = .06 * S(a); P.yaw = .22 * S(a);
    P.r[B.h] = [0, .16 * S(a - .5), -.16 * C(a - .4)]; P.r[B.b] = [0, 0, .06 * S(a)];
    ['k0', 'k1', 'k2'].forEach((k, i) => P.r[B[k]] = [0, 0, (.10 + .14 * i) * S(a - .8 - i * .7)]);
    P.r[B.d] = [0, .55 * S(a * 4), 0]; P.r[B.pecR] = [.2, .7 * S(a * 4), 0]; P.r[B.pecL] = [-.2, -.7 * S(a * 4), 0];
  }; f.hop = H; return f;
};
// カエルアンコウ：よちよち歩き、つりざおをふって、大きな口
function frog(M) {
  const B = M.bi; return (P, ph) => {
    const a = ph * TAU, w = a * 2, s = S(w), g = smooth(.52, .62, ph) * (1 - smooth(.80, .90, ph)); // g=口をあける
    P.root = [.05 * S(2 * w) + .05 * g, .045 * Math.abs(s), 0]; P.roll = .17 * s; P.yaw = .12 * C(w); P.pitch = .05 * C(2 * w) + .10 * g;
    for (const [k, z] of [['R', 1], ['L', -1]]) { const t = w + (z > 0 ? 0 : PI), up = Math.max(0, S(t)); P.r[B['p' + k]] = [-z * .35 * up, 0, .50 * C(t)]; P.r[B['v' + k]] = [-z * .25 * Math.max(0, -S(t)), 0, -.45 * C(t)]; }
    P.r[B.t] = [0, .42 * S(w - .8), 0]; P.r[B.jaw] = [0, 0, -.95 * g]; P.s[B.jaw] = [1 + .10 * g, 1 + .10 * g, 1 + .06 * g];
    P.r[B.l0] = [.30 * S(w), 0, .10 + .28 * S(w + .6)]; P.r[B.l1] = [.34 * S(w - .8), 0, .34 * S(w - .2)]; P.r[B.l2] = [.5 * S(w - 1.6), 0, .5 * S(w - 1)];
  };
}
// キンギョハナダイ：群れで泳ぐ（オスは上の輪）
const hana = o => M => { const g = swim(M, o), sh = o.sh || 0, f = (P, ph, i, n) => g(P, (ph + sh) % 1, i, n); f.hop = ph => g.hop(ph + sh); return f; };
// ハナハゼ：少し上を向いて、その場でホバリング
const hover = ({ up = .34, hop = .10, sh = 0 } = {}) => M => {
  const B = M.bi, H = ph => hop * S((ph + sh) * TAU), f = (P, ph) => {
    const a = (ph + sh) * TAU; P.root = [.04 * C(a), H(ph), 0]; P.pitch = up + .10 * C(a); P.yaw = .10 * S(a); P.roll = .06 * S(a);
    for (let i = 0; i < 7; i++) { const u = i / 6; P.r[B['s' + i]] = [0, (.05 + .34 * u) * S(a * 2 - i * .85), (.02 + .13 * u) * S(a - i * .8) - .05 * u]; }
    for (const [k, z] of [['R', 1], ['L', -1]]) P.r[B['pec' + k]] = [z * (.25 + .5 * S(a * 4)), z * .25, 0];
  }; f.hop = H; return f;
};
// ハナギンチャク：花のようにひらいて、さわられたみたいに、すっとすぼむ
const spin = (x, y, z, t) => { const c = C(t), s = S(t), k = 1 - c; return [c + x * x * k, x * y * k - z * s, x * z * k + y * s, y * x * k + z * s, c + y * y * k, y * z * k - x * s, z * x * k - y * s, z * y * k + x * s, c + z * z * k]; };
function bloom(M) {
  const B = M.bi; return (P, ph) => {
    const a = ph * TAU, o = smooth(0, .55, ph) * (1 - smooth(.78, .97, ph)); // o=ひらき 0..1
    P.r[B.tube] = [.07 * S(a), 0, .05 * C(a)]; P.s[B.tube] = [1 + .05 * (1 - o), 1 - .07 * (1 - o), 1 + .05 * (1 - o)]; P.t[B.c] = [0, -.15 * (1 - o), 0]; P.r[B.c] = [.10 * S(a - .6), .25 * S(a), .06 * C(a - .6)];
    P.s[B.in] = [.72 + .40 * o, 1.06 - .10 * o, .72 + .40 * o];
    for (let i = 0; i < 14; i++) { const t = i / 14 * TAU, w = .16 * S(a * 2 - t * 2), x = S(t), z = -C(t), f = Math.max(0, C(t)); // f=手前（顔の上）の触手は、少し上げておく
      P.m[B['u' + i]] = spin(x, 0, z, -.62 + (.80 - .30 * f) * o + w * .5 * o); P.m[B['v' + i]] = spin(x, 0, z, -1.05 + (.98 - .42 * f) * o + w); }
  };
}
// コケギンポ：岩の穴から、顔を出したり引っこんだり
function peek(M) {
  const B = M.bi; return (P, ph) => {
    const a = ph * TAU, o = smooth(.02, .30, ph) * (1 - smooth(.76, .94, ph)), t = o * S(a * 2 + .4); // o=出ぐあい
    P.sc = 1.22; P.root = [-.12 + .35 * o, -.077 + .012 * S(a * 2) * o, 0]; P.r[B.h] = [.16 * t, .42 * t, .14 * o - .04]; P.r[B.jaw] = [0, 0, -.80 * o * (.5 - .5 * C(a * 4))];
    const f = .28 + .86 * o * o; for (const k of ['fR', 'fL', 'fC']) { P.s[B[k]] = f; P.r[B[k]] = [.30 * S(a * 2 - .9), 0, 1.25 * (1 - o) + .26 * o * S(a * 2 - .5)]; }
  };
}
export const CAST = {
  akategani: {
    cast: [{ m: 'akategani', n: 17, r: 2.16, y: 0, s: .62, yaw: PI / 2, pose: crab, rod: false }], deco: [],
    pal: { bg: '#FFCF33', disc: '#2FB9C4', plat: '#FFFDF6', plat2: '#FFFDF6', t1: '#FFFDF6', t1b: '#FF5B4A', t2: '#FF5B4A', t2b: '#E9453A', t3: '#FFFDF6', t3b: '#2FB9C4' },
  },
  // 2種は、内と外の2つの道で（1コマごとに色が入れかわって、ちらつかないように）
  aoumiushi: {
    cast: [{ m: 'aoumiushi', n: 17, r: 2.30, y: 0, s: .64, pose: crawl(), rod: false }, { m: 'shiroumiushi', n: 17, r: 1.90, y: 0, s: .60, off: .5, pose: crawl({ off: .5 }), rod: false }], deco: [],
    pal: { bg: '#FFB7C6', disc: '#FF6F86', plat: '#FFFDF6', plat2: '#FFFDF6', t1: '#FFFDF6', t1b: '#FFC83A', t2: '#FFC83A', t2b: '#F6B51E', t3: '#FFFDF6', t3b: '#2F6BFF' },
  },
  otohimeebi: {
    cast: [{ m: 'otohimeebi', n: 17, r: 2.16, y: 0, s: .62, yaw: PI / 2, pose: shrimp, rod: false }], deco: [],
    pal: { bg: '#8FE0DA', disc: '#1F9FB0', plat: '#FFFDF6', plat2: '#FFFDF6', t1: '#FFFDF6', t1b: '#F0332E', t2: '#F0332E', t2b: '#DB2824', t3: '#FFFDF6', t3b: '#F0332E' },
  },
  tatsunootoshigo: {
    cast: [
      { m: 'tatsunootoshigo', n: 17, r: 2.32, y: .28, s: .84, under: -.02, pose: upright({ hop: .16, dx: -.02 }) },
      { m: 'tatsunoitoko', n: 17, r: 1.90, y: .34, s: .78, off: .5, under: -.03, pose: upright({ hop: .16, off: .5, dx: -.085 }) },
    ], deco: [],
    pal: { bg: '#B9E3A6', disc: '#2E9E7B', plat: '#FFFDF6', plat2: '#FFFDF6', t1: '#FFFDF6', t1b: '#FF8A1F', t2: '#FF8A1F', t2b: '#F27A10', t3: '#FFFDF6', t3b: '#2E9E7B' },
  },
  kaeruankou: {
    cast: [{ m: 'kaeruankou', n: 17, r: 2.18, y: 0, s: .72, yaw: .55, pose: frog, rod: false }], deco: [],
    pal: { bg: '#7FD0E8', disc: '#7A4FC4', plat: '#FFFDF6', plat2: '#FFFDF6', t1: '#FFFDF6', t1b: '#FF6F91', t2: '#FF6F91', t2b: '#F25C80', t3: '#FFFDF6', t3b: '#7A4FC4' },
  },
  kingyohanadai: {
    cast: [
      { m: 'kingyohanadai', n: 17, r: 2.30, y: .42, s: .68, under: .10, pose: hana({ amp: .34, hop: .12 }) },
      { m: 'kingyohanadai', n: 17, r: 1.96, y: .92, s: .60, off: .5, under: .10, pose: hana({ amp: .34, hop: .12, sh: .5 }), pal: { '#FF8A1E': '#D42C86', '#FFBE3A': '#FF86BE', '#B44BE0': '#FFD23F' } },
    ], deco: [],
    pal: { bg: '#A9DDF7', disc: '#2C6FE0', plat: '#FFFDF6', plat2: '#FFFDF6', t1: '#FFFDF6', t1b: '#FF8A1E', t2: '#FF8A1E', t2b: '#F27A10', t3: '#FFFDF6', t3b: '#D42C86' },
  },
  hanahaze: {
    cast: [
      { m: 'hanahaze', n: 16, r: 2.32, y: .42, s: .68, under: .07, pose: hover() },
      { m: 'hanahaze', n: 16, r: 1.94, y: .82, s: .56, off: .5, under: .07, pose: hover({ sh: .5 }) },
    ], deco: [],
    pal: { bg: '#FFD9A8', disc: '#FFF6E2', plat: '#FFFDF6', plat2: '#FFFDF6', t1: '#FFFDF6', t1b: '#2E78F0', t2: '#2E78F0', t2b: '#2368DC', t3: '#FFFDF6', t3b: '#FF8FB5' },
  },
  hanaginchaku: {
    cast: [{ m: 'hanaginchaku', n: 16, r: 2.14, y: 0, s: .80, yaw: PI / 2, pose: bloom, rod: false }], deco: [],
    pal: { bg: '#FFD36B', disc: '#F3DFAE', plat: '#FFFDF6', plat2: '#FFFDF6', t1: '#FFFDF6', t1b: '#A65BE6', t2: '#A65BE6', t2b: '#9548D8', t3: '#FFFDF6', t3b: '#A65BE6' },
  },
  kokeginpo: {
    cast: [{ m: 'kokeginpo', n: 16, r: 2.06, y: 0, s: .88, yaw: PI / 2, pose: peek, rod: false }],
    deco: [{ m: 'iwa', n: 16, r: 2.06, y: 0, s: .88, yaw: PI / 2 }],
    pal: { bg: '#9BE0C8', disc: '#2A9D8F', plat: '#FFFDF6', plat2: '#FFFDF6', t1: '#FFFDF6', t1b: '#FF7A4D', t2: '#FF7A4D', t2b: '#EE693C', t3: '#FFFDF6', t3b: '#2A9D8F' },
  },
};
