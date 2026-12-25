// 1曲ぶんの舞台をならべる。円盤の寸法：盤R3.0／生き物の輪2.2／段1 R1.62 y.20／段2 R1.36 y.50／段3 R.66 y.98
import { TAU, mix, clamp } from './math.js';
import { TJ, swim, puff, still } from './pose.js';
const M_ = (d, n) => d + n + '.bin';
export const N = 16;
export function dress(st, S, { dir = 'm/', q = 1, v = '1' } = {}) {
  const need = new Set(['tj', 'rod', S.noteM || 'note', 'bubble', 'arm', 'roof', 'pole', ...S.cast.map(c => c.m), ...(S.deco || []).map(c => c.m)]);
  return Promise.all([...need].map(n => st.load(n, M_(dir, n) + '?v=' + v).then(m => [n, m]))).then(a => { const L = Object.fromEntries(a); return () => place(st, S, L, q); });
}
function rods(st, M, L, { n, r, y0 = 0, y, s, k, off = 0, hopFn, w = 1 }) { // 支えの棒：人形の下まで
  st.addRing(L.rod, { n, r, y: y0, s: 1, k, off, pose: (P, ph, i) => { const h = Math.max(.02, y + hopFn(ph, i) * s - y0); P.s[0] = [w, 1, w]; P.t[1] = [0, h - 1, 0]; }, pal: { '#F3EFE6': '#FFFFFF' } });
}
function place(st, S, L, q) {
  st.clearRings(g => g.keep); st.setPal(S.pal); const B = L.tj.bi;
  // 歌い手 TJ（16体・その場でおどる）
  const tj = st.addRing(L.tj, { n: N, r: 1.10, y: .50, s: .86, k: S.tjk || 1, yaw: Math.PI / 2, pose: TJ[S.dance || 'sing'](L.tj), seed: 3 }); tj.lift = bright(L.tj); tj.late = .22;
  // 曲の主役（17体なら、時計回りに少しずつ泳ぐ）
  S.cast.forEach((c, j) => {
    const M = L[c.m], n = S.count || c.n || 17, k = c.k || 1, y = c.y ?? .42, s = c.s || .6, r = c.r || 2.18, fn = (typeof c.pose === 'function' ? c.pose : c.pose === 'still' ? still : swim)(M, c.sw || {});
    st.addRing(M, { n, r, y, s, k, yaw: c.yaw || 0, off: c.off || 0, pose: fn, pal: c.pal, seed: 11 + j * 7 });
    if (c.rod !== false) rods(st, M, L, { n, r, y: y - (c.under ?? .10) * s, s, k, off: c.off || 0, hopFn: fn.hop || (() => 0) });
  });
  (S.deco || []).forEach((d, j) => {
    const M = L[d.m], n = d.n || N, k = d.k || 1;
    st.addRing(M, { n, r: d.r, y: d.y || 0, s: d.s, k, yaw: d.yaw || 0, off: d.off || 0, pose: d.pose ? d.pose(M) : still(M, d.sw || {}), pal: d.pal, seed: 31 + j * 5 });
  });
  // 段のふち：音符がはねる
  st.addRing(L[S.noteM || 'note'], { n: N, r: 1.485, y: .20, s: .36, k: 2, yaw: Math.PI / 2, seed: 60, pal: { '#22283A': S.pal.ink || '#22283A' }, pose: (P, ph) => { const h = Math.abs(Math.sin(ph * TAU)); P.root = [0, .42 * h, 0]; P.pitch = .30 * Math.sin(ph * TAU * 1); P.s[0] = [1 + .12 * (1 - h) - .05, 1 - .2 * (1 - h) + .08, 1]; } });
  // てっぺん：16枚の花びらのクラゲの屋根（波がまわる）
  const top = S.top || {}; const rf = st.addRing(L.roof, { n: N, r: 0, y: 1.72, s: .76, k: 2, yaw: Math.PI / 2, seed: 80, pal: { '#25BFC6': top.a || '#25BFC6', '#8FE9E4': top.b || '#8FE9E4', '#FFFDF8': top.c || '#FFFDF8' }, pose: roof(L.roof) });
  const pl = st.addRing(L.pole, { n: 1, r: 0, y: .96, s: .82, pal: { '#FF5A4E': top.k || '#FF5A4E' } }); rf.top = pl.top = true; rf.late = pl.late = .5;
  // あわ：らせんで、まいのぼる
  const g = st.addRing(L.bubble, { n: N, r: 1.78, y: .10, s: 1, k: 3, off: .25, seed: 90, pose: (P, ph, i) => { const e = Math.min(1, ph * 6, (1 - ph) * 6), z = [.26, .15, .20, .11, .17][i % 5]; P.root = [.03 * Math.sin(ph * 9), ph * 2.5, 0]; P.sc = Math.max(.01, e * z); } }); g.glass = true;
}
/** 帽子の影になる顔・髪・服を、少し明るくする色の番号 */
export const bright = M => ['#FFD9C2', '#FFFDF8', '#F4F7FB', '#CFDDEA'].reduce((a, c) => { const i = M.col.indexOf(c); return i < 0 ? a : a | 1 << i; }, 0);
function roof(M) { const B = M.bi; return (P, ph) => { const a = ph * TAU, s = Math.sin(a), t = (k) => Math.sin(a - k); P.r[B.p1] = [0, 0, .13 * s]; P.r[B.p2] = [0, 0, .22 * t(.7)]; P.s[B.p1] = [1 + .03 * s, 1, 1]; P.r[B.q1] = [.0, 0, .20 * t(1.3)]; P.r[B.q2] = [0, 0, .28 * t(2.1)]; P.r[B.q3] = [0, 0, .34 * t(2.9)]; }; }
/** 針の台の場所（円盤の右おく）。L はアームの長さ */
export const ARM = { x: 4.2, z: -1.0, L: 3.3125, k: 1.25 };
/** 半径 R の溝に針がのる向き（度。+Xから+Zへ） */
export function armAt(R) { const { x, z, L } = ARM, d = Math.hypot(x, z), c = (d * d + L * L - R * R) / (2 * d * L); return (Math.atan2(-z, -x) - Math.acos(c)) * 180 / Math.PI; }
/** トーンアーム（円盤とは別・止まったまま）。a=0 休み … 1 曲の終わり */
export function arm(st, M) { const g = st.addRing(M, { n: 1, fixed: true, at: () => [ARM.k, 0, 0, ARM.x, 0, ARM.k, 0, -.29, 0, 0, ARM.k, ARM.z] }); g.keep = true; return g; }
