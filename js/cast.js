// 曲 → 舞台の配役
import { CAST as CA } from './cast-a.js';
import { CAST as CB } from './cast-b.js';
import { CASTS } from './casts.js';
const CAST = { ...CA, ...CB };
export function castOf(S) { const c = CASTS[S.no] || {}, list = (c.use || []).map(n => CAST[n]).filter(Boolean); const cast = c.cast || list.flatMap(x => x.cast || []), deco = [...list.flatMap(x => x.deco || []), ...(c.deco || [])]; return { ...S, ...c, cast: cast.length ? cast : CAST.sorasuzume.cast, deco, pal: { ...S.pal, ...(c.pal || {}) }, top: c.top || { a: S.pal.t2 === '#FFFDF6' ? S.pal.t1b : S.pal.t2, b: S.pal.t1b, c: '#FFFDF8', k: S.pal.disc === '#FFFDF6' ? S.pal.t1b : S.pal.disc } }; }
