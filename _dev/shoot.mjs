// 撮影：node _dev/shoot.mjs jobs.json   [{no, out, w, h, ...}] を順に撮ってPNGで保存。大きめに撮って縮めると、ふちがきれい
import { createRequire } from 'module'; import { readFileSync, writeFileSync } from 'fs';
const { chromium } = createRequire(process.env.PW || process.env.HOME + '/Developer/tj-music-20261225-work/')('playwright');
const jobs = JSON.parse(readFileSync(process.argv[2])), b = await chromium.launch({ headless: true, channel: 'chrome', args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] }), p = await b.newPage(); p.on('console', m => m.type() === 'error' && console.log('!', m.text().slice(0, 300))); p.on('pageerror', e => console.log('!!', e.message));
await p.goto(process.argv[3] || 'http://127.0.0.1:8991/_dev/shoot.html'); await p.waitForFunction(() => window.ok, { timeout: 20000 });
for (const j of jobs) { try { const d = await p.evaluate(([n, o]) => shoot(n, o), [j.no, j]); writeFileSync(j.out, Buffer.from(d.slice(22), 'base64')); } catch (e) { console.log('x', j.no, e.message.slice(0, 300)); } }
console.log(jobs.length, '枚'); await b.close();
