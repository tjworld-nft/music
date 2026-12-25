#!/usr/bin/env python3
"""絵を作り直す：ジャケット(960/480)・舞台の列の絵(clay/*-1)・OGP・TJの16コマ。
使い方: python3 _dev/images.py [sleeve|clay|og|tj|sub|stage ...] [--no 1,5]   先に python3 _dev/serve.py を動かしておく。
撮る中身は js/ と m/ のものそのまま（_dev/shoot.html）。大きく撮って縮める。"""
import json, sys, subprocess, tempfile, math
from pathlib import Path
from PIL import Image
DEV = Path(__file__).resolve().parent; SITE = DEV.parent; S = json.load(open(DEV / 'data/songs.json')); IC = json.load(open(DEV / 'data/icons.json'))
kinds = [a for a in sys.argv[1:] if not a.startswith('--') and not a[0].isdigit()] or ['sleeve', 'clay', 'og', 'tj', 'sub', 'stage']
nos = [int(x) for x in sys.argv[sys.argv.index('--no') + 1].split(',')] if '--no' in sys.argv else list(range(1, 20))
tmp = Path(tempfile.mkdtemp()); jobs = []
def top(c, frac, z=-4.2):  # 画面の上から frac（-1〜1）の高さに、壁の文字の上のはしを置く
    a = -c['el'] + math.atan((frac - c.get('sy', 0)) * math.tan(c['fov'] / 2)); return c['ty'] + math.sin(c['el']) * c['dist'] + math.tan(a) * (math.cos(c['el']) * c['dist'] + c.get('tz', 0) - z)
def wid(c, asp, frac, z=-4.2): return 2 * (c['dist'] + c.get('tz', 0) - z) * math.tan(c['fov'] / 2) * asp * frac
for s in S:
    n = s['no']
    if n not in nos: continue
    if 'sleeve' in kinds:
        # 生き物を手前に大きく。TJ は同じ場所で、1曲ごとに1コマ進む（19枚をつづけて見ると、おどる）
        c = dict(el=.13, dist=6.0, ty=.98, tz=1.0, fov=.46, ap=6, focus=-.9, az=0, sy=-.02); jobs.append(dict(k='sleeve', no=n, w=1600, h=1600, bare=True, dance='jump', cam=c, wall=''.join(s['wall']), wo=dict(W=1800, H=640, tall=1.9), wallW=wid(c, 1, .92), wallTop=top(c, .93), A=((n - 1) % 16) / 16))
    if 'clay' in kinds:
        i = {**IC['*'], **IC.get(str(n), {})}
        for f in range(16): jobs.append(dict(k='clay', no=n, f=f, w=720, h=720, clay=True, auto=True, dy=i['dy'], cam=dict(el=i['el'], dist=i['dist'] * 1.75, tx=i.get('tx', 0), fov=.42, ap=0, focus=0, az=i.get('az', 0)), A=0))
    if 'og' in kinds:
        # 題字を上に大きく、盤はその下に（見出しがかくれないように、字の高さで盤を下げる）
        c = dict(el=.13, dist=6.0, ty=.98, tz=1.0, fov=.46, ap=6, focus=-.9, az=0, sy=-.02); jobs.append(dict(k='og', no=n, w=2400, h=1260, bare=True, cam=c, wall=''.join(s['wall']), wo=dict(W=2048, H=520, tall=1.15), wallW=wid(c, 2400 / 1260, .94), wallTop=top(c, .93), A=0))
if 'tj' in kinds:
    for f in range(16):  # 白い地と黒い地で2回撮り、差から透ける絵を作る
        for k, back in (('tj', .92), ('tjb', .04)): jobs.append(dict(k=k, no=1, f=f, w=600, h=600, only='jump', flat=True, bg='#FFE9B8', back=back, cam=dict(el=.10, dist=3.75, ty=.74, fov=.42, ap=0, focus=0, az=0), A=0))
LA = 126  # 404の針：盤の上でさがす角度のまん中
if 'sub' in kinds:
    for f in range(16):
        t = f / 16 * math.tau; jobs.append(dict(k='wave', no=2, f=f, w=600, h=600, only='wave', flat=True, bg='#FF5B4A', cam=dict(el=.06, dist=2.45, ty=.80, tx=.05, fov=.42, ap=0, focus=0, az=0), A=0))
        jobs.append(dict(k='lost', no=1, f=f, w=600, h=600, empty=True, pal=dict(bg='#37D3C8', disc='#FF5B4A', plat='#FFF4DC'), arm=round(LA + 9 * math.sin(t), 2), up=round(.06 + .03 * math.cos(2 * t), 3), look=[round(.16 * math.sin(2 * t), 3), round(.55 * math.cos(t), 3), -.12], blink=1 if f in (5, 13) else 0, cam=dict(el=.26, dist=4.6, tx=2.2, ty=.55, tz=1.3, fov=.42, ap=6, focus=0, az=.12), A=f / 16))
for j in jobs: j['out'] = str(tmp / f"{j['k']}-{j['no']}-{j.get('f', 0)}.png")
# 2つに分けて同時に撮る（曲はまたがない）
half = [[j for j in jobs if j['no'] % 2 == r] for r in (0, 1)]; ps = []
for r, h in enumerate(half):
    if h: (tmp / f'j{r}.json').write_text(json.dumps(h)); ps.append(subprocess.Popen(['node', str(DEV / 'shoot.mjs'), str(tmp / f'j{r}.json')]))
for p in ps: p.wait()
def save(im, f, q=84): f = SITE / f; f.parent.mkdir(parents=True, exist_ok=True); im.save(f, **({'quality': q, 'method': 6} if f.suffix == '.webp' else {'quality': q, 'progressive': True, 'optimize': True})); return f.stat().st_size
tot = 0; extra = {}; clay = {}; sheet = {k: Image.new('RGB', (2400, 2400)) for k in ('tj', 'tjb')}
for j in jobs:
    s = S[j['no'] - 1]; im = Image.open(j['out']).convert('RGB')
    if j['k'] == 'sleeve': tot += save(im.resize((960, 960), Image.LANCZOS), f"image/sleeve/{s['slug']}-960.webp") + save(im.resize((480, 480), Image.LANCZOS), f"image/sleeve/{s['slug']}-480.webp", 86)
    elif j['k'] == 'clay': clay.setdefault(s['slug'], {})[j['f']] = im
    elif j['k'] in ('wave', 'lost'): extra.setdefault(j['k'], Image.new('RGB', (2400, 2400))).paste(im, (j['f'] % 4 * 600, j['f'] // 4 * 600))
    elif j['k'] == 'og': o = im.resize((1200, 630), Image.LANCZOS); tot += save(o, f"image/og/{s['slug']}.jpg", 88); j['no'] == 1 and save(o, 'image/og/top.jpg', 88)
    else: f = j['f']; sheet[j['k']].paste(im, (f % 4 * 600, f // 4 * 600))
for k, fr in clay.items():  # 16コマぜんぶが入る、いちばん小さい四角に切る（コマごとに位置はずらさない）
    from PIL import ImageChops
    bg = fr[0].getpixel((3, 3)); un = None
    for im in fr.values():
        b = ImageChops.difference(im, Image.new('RGB', im.size, bg)).convert('L').point(lambda v: 255 if v > 14 else 0).getbbox(); un = b if un is None else (min(un[0], b[0]), min(un[1], b[1]), max(un[2], b[2]), max(un[3], b[3]))
    cx, cy, R = (un[0] + un[2]) / 2, (un[1] + un[3]) / 2, max(un[2] - un[0], un[3] - un[1]) / 2 * 1.13; sh = Image.new('RGB', (1280, 1280), bg)
    for f, im in fr.items(): o = Image.new('RGB', (int(2 * R),) * 2, bg); o.paste(im, (int(R - cx), int(R - cy))); sh.paste(o.resize((320, 320), Image.LANCZOS), (f % 4 * 320, f // 4 * 320))
    tot += save(sh, f'image/clay/{k}-16.webp', 82)
    big = Image.new('RGB', (2240, 2240), bg)  # 曲のページ用（大きく見せる）
    for f, im in fr.items(): o = Image.new('RGB', (int(2 * R),) * 2, bg); o.paste(im, (int(R - cx), int(R - cy))); big.paste(o.resize((560, 560), Image.LANCZOS), (f % 4 * 560, f // 4 * 560))
    tot += save(big, f'image/clay/{k}-16l.webp', 80)
    im = fr[{'03-nijiginpo': 8}.get(k, 0)]; b = ImageChops.difference(im, Image.new('RGB', im.size, bg)).convert('L').point(lambda v: 255 if v > 14 else 0).getbbox(); r = max(b[2] - b[0], b[3] - b[1]) / 2 * 1.10; mx, my = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    o = Image.new('RGB', (int(2 * r),) * 2, bg); o.paste(im, (int(r - mx), int(r - my))); tot += save(o.resize((160, 160), Image.LANCZOS), f'image/clay/{k}-1.webp', 84)  # 舞台の下の列に出す、1匹の絵
if 'tj' in kinds:
    import numpy as np
    w, b = (np.asarray(sheet[k]).astype(float) for k in ('tj', 'tjb')); w0, b0 = w[2, 2], b[2, 2]; a = np.clip(1 - ((w - b) / (w0 - b0)).mean(2), 0, 1); a[a < .02] = 0; a[a > .985] = 1
    c = np.clip((b - b0 * (1 - a[..., None])) / np.maximum(a[..., None], .02), 0, 255); im = Image.fromarray(np.dstack([c, a * 255]).round().astype('uint8'), 'RGBA').resize((2000, 2000), Image.LANCZOS); tot += save(im, 'image/tj-16.webp', 80)
for k, im in extra.items(): tot += save(im.resize((2000, 2000), Image.LANCZOS), f'image/{k}-16.webp', 80)
if 'stage' in kinds:
    subprocess.run(['node', str(DEV / 'posters.mjs'), str(tmp)], check=True)
    for s in S:
        for k in ('wide', 'tall', 'wide0', 'tall0'): tot += save(Image.open(tmp / f"{k}-{s['no']}.png").convert('RGB'), f"image/stage/{s['slug']}-{k}.webp", 78)
print(len(jobs), '枚', tot // 1024, 'KB')
