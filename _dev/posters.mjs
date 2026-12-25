// 舞台の静止画（読みこみ中・動きを減らす設定・3Dが出ない端末で見える絵）。実際のページを、文字を消して撮る。node _dev/posters.mjs 出力先
import { createRequire } from 'module';
const { chromium } = createRequire(process.env.PW || process.env.HOME + '/Developer/tj-music-20261225-work/')('playwright'); const dir = process.argv[2];
const b = await chromium.launch({ headless: true, channel: 'chrome', args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
await Promise.all([['wide', 1600, 1000, 1], ['tall', 402, 724, 2]].map(async ([k, w, h, d]) => { const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: d }); await p.goto('http://127.0.0.1:8991/?gl=1'); await p.waitForFunction(() => window.TJ?.ready); await p.addStyleTag({ content: '.hd,.hud,.side,.shelf,.mini{display:none!important}' });
  for (let n = 1; n <= 19; n++) { await p.evaluate(async n => { TJ.touched = true; TJ.wT = 0; TJ.w = 0; TJ.A = 0; TJ.free = false; await TJ.put(n - 1, { play: false, anim: false }); TJ.A = 0; TJ.w = 0; TJ.rs = 1; TJ.dirty = true; TJ.kick(); await new Promise(r => setTimeout(r, 1200)); TJ.st.pop = 1; TJ.st.topDirty = true; TJ.st.render(Math.PI / 2, 0); }, n); await p.screenshot({ path: `${dir}/${k}-${n}.png` });
    await p.evaluate(() => { TJ.armA = TJ.rest; TJ.armUp = 1; TJ.armTo = [TJ.rest, 1]; TJ.poseArm(); TJ.st.pop = 0; TJ.st.topDirty = true; TJ.st.render(Math.PI / 2, 0); }); await p.screenshot({ path: `${dir}/${k}0-${n}.png` }); } }));
await b.close();
