// レコードプレーヤーの音。円盤の速さで、音の速さと高さが変わる（本物の回り方）
const WORKLET = `
class Deck extends AudioWorkletProcessor {
  constructor() { super(); this.L = null; this.pos = 0; this.rate = 0; this.want = 0; this.mode = 'stop'; this.tgt = 0; this.gain = 0; this.gw = 0; this.cr = 0; this.crW = 0; this.n = 0; this.pop = 0; this.lp = 0; this.seed = 1;
    this.port.onmessage = e => { const d = e.data;
      if (d.k === 'load') { this.L = d.L; this.R = d.R; this.len = d.L.length; this.sr = d.sr; this.pos = (d.pos || 0) * d.sr; this.id = d.id; }
      else if (d.k === 'motor') { this.mode = 'motor'; this.want = d.on ? 1 : 0; this.tau = d.tau || (d.on ? .22 : .42); }
      else if (d.k === 'scr') { if (this.mode !== 'scr') { this.mode = 'scr'; } this.tgt = d.pos * this.sr; }
      else if (d.k === 'needle') { this.gw = d.on ? 1 : 0; this.crW = d.on ? 1 : 0; if (d.on) { this.pop = 1; this.popT = 0; } }
      else if (d.k === 'seek') { this.pos = d.pos * this.sr; }
    }; }
  rnd() { this.seed = (this.seed * 16807) % 2147483647; return this.seed / 1073741823.5 - 1; }
  process(_, out) { const o = out[0], l = o[0], r = o[1] || o[0], N = l.length, k = this.sr ? this.sr / sampleRate : 1;
    for (let i = 0; i < N; i++) {
      if (this.mode === 'motor') this.rate += (this.want - this.rate) * (1 - Math.exp(-1 / (sampleRate * (this.tau || .3))));
      else if (this.mode === 'scr') { const w = Math.max(-6, Math.min(6, (this.tgt - this.pos) / (this.sr * .035))); this.rate += (w - this.rate) * .012; }
      if (Math.abs(this.rate) < 1e-4 && this.want === 0 && this.mode === 'motor') this.rate = 0;
      this.gain += (this.gw - this.gain) * .0009; this.cr += (this.crW - this.cr) * .0009;
      let a = 0, b = 0;
      if (this.L && this.rate !== 0) { this.pos += this.rate * k; if (this.pos < 0) this.pos = 0; const p = this.pos, j = p | 0, f = p - j;
        if (j > 0 && j < this.len - 3) { const h = (x) => { const m = x[j - 1], c = x[j], d = x[j + 1], e = x[j + 2], v = (d - m) * .5, w = c - d, u = v + w, q = u + (e - c) * .5 + w; return ((((q * f) - (u + q)) * f + v) * f + c); }; a = h(this.L); b = h(this.R); }
      }
      const sp = Math.min(1, Math.abs(this.rate) * 3), g = this.gain * sp; 
      // 針の音：さーっ＋ぷち
      let c = 0; const nz = this.rnd(); this.lp += (nz - this.lp) * .22; c = this.lp * .0042 * this.cr * sp; if (this.cr > .01 && this.rnd() > .99993 - .00001) this.tick = (this.rnd() * .5 + .5) * .09; if (this.tick) { c += this.tick * nz; this.tick *= .90; if (this.tick < .001) this.tick = 0; }
      if (this.pop) { this.popT++; const t = this.popT / sampleRate; c += (Math.sin(t * 2 * Math.PI * (62 + 60 * Math.exp(-t * 60))) * .38 * Math.exp(-t * 26) + nz * .16 * Math.exp(-t * 180)); if (t > .4) this.pop = 0; }
      l[i] = a * g + c; r[i] = b * g + c;
    }
    if (++this.n % 5 === 0 || this.done) this.port.postMessage([this.sr ? this.pos / this.sr : 0, this.rate, currentTime + N / sampleRate, this.id]);
    return true; } }
registerProcessor('deck', Deck);`;
export class Deck {
  constructor() { this.pos = 0; this.rate = 0; this.t = 0; this.buf = new Map(); this.id = -1; this.dur = 30; }
  get ready() { return !!this.node; }
  async start() { // 押した時だけ呼ぶ（音は、押されるまで出ない）
    if (this.starting) { this.ctx.state !== 'running' && this.ctx.resume(); return this.starting; }
    try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch {}
    const C = this.ctx = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' }); C.resume();
    C.onstatechange = () => { if (C.state === 'running') this.ran = true; else if (this.ran) this.onhalt?.(); }; return this.starting = (async () => { const u = URL.createObjectURL(new Blob([WORKLET], { type: 'text/javascript' })); await C.audioWorklet.addModule(u); const n = this.node = new AudioWorkletNode(C, 'deck', { numberOfInputs: 0, outputChannelCount: [2] }); this.vol = C.createGain(); this.vol.gain.value = .95; this.an = C.createAnalyser(); this.an.fftSize = 512; this.lp = C.createBiquadFilter(); this.lp.type = 'lowpass'; this.lp.frequency.value = this.wet ? 420 : 20000; this.lp.Q.value = .8; n.connect(this.vol).connect(this.lp).connect(this.an).connect(C.destination);
      n.port.onmessage = e => { const [p, r, t, id] = e.data; if (id === this.id || id === undefined) { this.pos = p; this.rate = r; this.t = t; } }; })().catch(e => { this.starting = null; throw e; });
  }
  async fetch(id, url) { if (!this.buf.has(id)) this.buf.set(id, (async () => { const r = await fetch(url); if (!r.ok) throw new Error('audio ' + r.status); return r.arrayBuffer(); })().catch(e => { this.buf.delete(id); throw e; })); return this.buf.get(id); }
  async load(id, url, pos = 0) { const raw = await this.fetch(id, url); await this.start(); const b = await this.ctx.decodeAudioData(raw.slice(0)); if (this.loading !== id) return false; const L = b.getChannelData(0).slice(), R = (b.numberOfChannels > 1 ? b.getChannelData(1) : b.getChannelData(0)).slice(); this.dur = b.duration; this.id = id; this.pos = pos; this.t = this.ctx.currentTime; this.node.port.postMessage({ k: 'load', L, R, sr: b.sampleRate, pos, id }, [L.buffer, R.buffer]); for (const k of [...this.buf.keys()]) if (this.buf.size > 6 && k !== id) this.buf.delete(k); return true; }
  send(m) { this.node?.port.postMessage(m); }
  motor(on, tau) { this.send({ k: 'motor', on, tau }); this.on = on; }
  needle(on) { this.send({ k: 'needle', on }); }
  /** 種あかしの間は、水の中のような音に */
  muffle(on) { this.wet = on; if (this.lp) this.lp.frequency.setTargetAtTime(on ? 1300 : 20000, this.ctx.currentTime, .09); }
  scratch(pos) { this.send({ k: 'scr', pos }); }
  seek(pos) { this.send({ k: 'seek', pos }); this.pos = pos; }
  /** いま耳に聞こえている所（秒） */
  now() { if (!this.ctx) return 0; const lat = this.ctx.outputLatency || this.ctx.baseLatency || 0; return Math.max(0, this.pos + this.rate * Math.min(.12, this.ctx.currentTime - this.t) - lat * this.rate); }
}
/** 拍の表：秒 ⇄ 回転（1回転 = loop 拍） */
export function beatMap(b, dur = 30) {
  const per = 60 / b.bpm, B = b.beats && b.beats.length > 4 ? b.beats.slice() : null; if (B) { while (B[0] > 0) B.unshift(B[0] - (B[1] - B[0])); while (B[B.length - 1] < dur + 4) B.push(B[B.length - 1] + (B[B.length - 1] - B[B.length - 2])); }
  const zero = B ? B.findIndex(x => x >= (b.beats[0] - 1e-6)) : 0;
  const beat = t => { if (!B) return (t - b.t0) / per; let lo = 0, hi = B.length - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; B[m] <= t ? lo = m : hi = m - 1; } return lo + (t - B[lo]) / (B[lo + 1] - B[lo]) - zero; };
  const time = q => { if (!B) return b.t0 + q * per; const x = q + zero, i = Math.max(0, Math.min(B.length - 2, Math.floor(x))); return B[i] + (x - i) * (B[i + 1] - B[i]); };
  return { turn: t => beat(t) / b.loop, time: a => time(a * b.loop), rps: b.bpm / 60 / b.loop, rpm: b.bpm / b.loop };
}
