// うしろの壁の大きな題字。1行で幅いっぱい。長い題は、たてに伸ばす（昔のポスターの字のように）
const F = '"Dela Gothic One"';
export function wallCanvas(text, { W = 2048, H = 540, tall = 1.75, open = false, arch = 0, gap = 0, at = .58 } = {}) {
  const c = document.createElement('canvas'), x = c.getContext('2d'), pad = 20; c.width = W; x.font = '400px ' + F;
  const m = x.measureText(text), l = m.actualBoundingBoxLeft, w = l + m.actualBoundingBoxRight, a = m.actualBoundingBoxAscent, d = m.actualBoundingBoxDescent;
  let kx = (W - pad * 2) / w, ky = Math.min(H / (a + d), kx * tall); if (kx > ky) kx = open ? ky : Math.min(kx, ky * 1.06);
  c.height = Math.ceil((a + d) * ky + pad * 2); x.fillStyle = '#000'; x.fillRect(0, 0, W, c.height); x.fillStyle = '#fff'; x.font = '400px ' + F; const free = W - pad * 2 - w * kx, ch = [...text], put = (t, px) => { x.setTransform(kx, 0, 0, ky, px, pad + a * ky); x.fillText(t, 0, 0); };
  // 傘の後ろに字がかくれないよう、傘の所で題字を左右に分ける（右と左の字の幅は、ちがっても1.2倍まで）
  if (gap && ch.length > 2) {
    const ws = ch.map(q => x.measureText(q).width), sum = ws.reduce((p, q) => p + q), inn = W - pad * 2 - gap * W, ke = inn / sum; let best;
    for (let k = 1, wl = 0; k < ch.length; k++) { wl += ws[k - 1]; let kl = (at * W - gap * W / 2 - pad) / wl; kl = Math.min(ke * 1.12, Math.max(ke * .92, kl)); let kr = (inn - wl * kl) / (sum - wl); const q = Math.max(kl / kr, kr / kl), c = Math.abs(pad + wl * kl + gap * W / 2 - at * W) / W, s = q + c * 6; if (!best || s < best.s) best = { s, k, kl, kr }; }
    const kk = Math.min(H / (a + d), Math.max(best.kl, best.kr) * tall), y0 = pad + a * kk; x.setTransform(1, 0, 0, 1, 0, 0); c.height = Math.ceil((a + d) * kk + pad * 2); x.fillStyle = '#000'; x.fillRect(0, 0, W, c.height); x.fillStyle = '#fff'; x.font = '400px ' + F; let px = pad;
    ch.forEach((q, i) => { const s = i < best.k ? best.kl : best.kr; if (i === best.k) px += gap * W; x.setTransform(s, 0, 0, kk, px, y0); x.fillText(q, 0, 0); px += ws[i] * s; });
  } else if (free < 20 || !open || ch.length < 2) put(text, pad + free / 2 + l * kx); else { let px = pad + l * kx; const g = free / (ch.length - 1); for (const q of ch) { put(q, px); px += x.measureText(q).width * kx + g; } }
  if (!arch || (open && ch.length < 3 && free >= 20)) return c;
  // まん中ほど短く（傘の上を、字がよけて通る。サーカスの看板の字のように）
  const o = document.createElement('canvas'), y = o.getContext('2d'), h = c.height; o.width = W; o.height = h; y.fillStyle = '#000'; y.fillRect(0, 0, W, h); for (let i = 0; i < W; i += 2) { const u = (i + 1) / W * 2 - 1, k = 1 - arch * Math.cos(u * Math.PI / 2) ** 1.25; y.drawImage(c, i, 0, 2, h, i, 0, 2, h * k); }
  return o;
}
