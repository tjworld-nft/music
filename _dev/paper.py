"""紙の盤（印刷して切りぬくと、鏡の前で動く）を作る。python _dev/paper.py → paper/tj-paper-disc.pdf・image/paper-disc.webp
16のすきま＝16体のTJ（その場でとぶ）、17ひきの魚（少しずつ前へ泳ぐ）。うらからのぞいて、左回り（反時計回り）に回す"""
import json, math, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
DEV = Path(__file__).resolve().parent; SITE = DEV.parent; tmp = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()); tmp.mkdir(exist_ok=True)
FD = str(DEV / 'font/DelaGothicOne-Regular.ttf')
cam = dict(el=0, dist=14, fov=.105, ap=0, focus=0, az=0)
jobs = [dict(no=1, f=f, w=900, h=900, only='jump', bg='#FF5B4A', cam={**cam, 'ty': .70}, A=0, out=str(tmp / f'tj{f}.png')) for f in range(16)]
jobs += [dict(no=1, f=f, of=17, w=600, h=600, only='x', model='sorasuzume', sw=dict(amp=.34, hop=.05), y=.7, yaw=math.pi, bg='#37D3C8', cam={**cam, 'ty': .70}, A=0, out=str(tmp / f'fi{f}.png')) for f in range(17)]
if not (tmp / 'fi16.png').exists(): (tmp / 'j.json').write_text(json.dumps(jobs)); subprocess.run(['node', str(DEV / 'shoot.mjs'), str(tmp / 'j.json')], check=True)
SS = 1; mm = 300 / 25.4 * SS; P = lambda v: v * mm
def flat(p): im = Image.open(p).convert('RGB'); return im, im.getpixel((6, 6))
R, r1, rf, rl = 92, 72.5, 33.5, 19.5   # 外・TJの輪の外・魚の輪の外・まん中（mm）
def put(im, c, pic, r0, r_in, r_out, half, ang, bg):
    """pic を、中心から r0(mm) の所を上のはしにして、ang 度まわして置く。となりとの境（half 度）の外は切る"""
    w, h = int(P(2 * r_out * math.tan(half)) + 10), int(P(r_out - r_in)); t = Image.new('RGBA', (w, h), (*bg, 0)); b = Image.new('RGB', (w, h), bg); b.paste(pic, (int(w / 2 - pic.width / 2), int(P(r_out - r0)))); m = Image.new('L', (w, h), 0); q = P(r_in) * math.tan(half) + 2; e = P(r_out) * math.tan(half) + 2
    ImageDraw.Draw(m).polygon([(w / 2 - q, h), (w / 2 - e, 0), (w / 2 + e, 0), (w / 2 + q, h)], fill=255); t = b.convert('RGBA'); t.putalpha(m); t = t.rotate(-ang, Image.BILINEAR, expand=True, fillcolor=(*bg, 0)); rc = P((r_in + r_out) / 2); a = math.radians(ang); im.paste(t, (round(c + rc * math.sin(a) - t.width / 2), round(c - rc * math.cos(a) - t.height / 2)), t)
def disc():
    D = int(P(2 * R + 4)); c = D / 2; im = Image.new('RGB', (D, D), 'white'); d = ImageDraw.Draw(im); circ = lambda r, f, **k: d.ellipse((c - P(r), c - P(r), c + P(r), c + P(r)), fill=f, **k)
    _, red = flat(tmp / 'tj0.png'); _, teal = flat(tmp / 'fi0.png'); circ(R, '#FFCF33'); circ(r1, red)
    for i in range(16):
        a, _ = flat(tmp / f'tj{(-i) % 16}.png'); h = int(P(41)); a = a.crop((110, 0, 790, 900)).resize((int(h * 680 / 900), h), Image.LANCZOS); put(im, c, a, r1 - 1.4, 30, r1 - 1.2, math.pi / 16, i * 22.5, red)
    circ(rf, teal)
    for i in range(17):
        a, _ = flat(tmp / f'fi{(-i) % 17}.png'); h = int(P(12.2)); a = a.resize((h, h), Image.LANCZOS); put(im, c, a, 27 + 6.1, 20, rf - .5, math.pi / 17, i * 360 / 17, teal)
    circ(rl, '#FFFDF6'); d.text((c, c - P(8.5)), '魚歌', font=ImageFont.truetype(FD, int(P(9))), fill='#2A2140', anchor='mm'); d.text((c, c + P(9)), 'TJ', font=ImageFont.truetype(FD, int(P(7))), fill='#2A2140', anchor='mm'); circ(1.6, '#2A2140')
    return im, D, c
def slits(im, D, c, fill):
    d = ImageDraw.Draw(im)
    for i in range(16):
        a = (i + .5) * math.pi / 8; u = (math.sin(a), -math.cos(a)); v = (u[1], -u[0]); w = P(1.6); d.polygon([(c + u[0] * P(r) + v[0] * k * w, c + u[1] * P(r) + v[1] * k * w) for r, k in ((R - 17, -1), (R - 17, 1), (R, 1), (R, -1))], fill=fill)
    return im
im, D, c = disc()
# 画面で回す絵（外は透明）
pv = slits(im.copy(), D, c, '#2A2140').convert('RGBA'); a = Image.new('L', (D, D), 0); ImageDraw.Draw(a).ellipse((c - P(R), c - P(R), c + P(R), c + P(R)), fill=255); pv.putalpha(a); k = int(P(R)); pv = pv.crop((int(c) - k, int(c) - k, int(c) + k, int(c) + k)).resize((1200, 1200), Image.LANCZOS); pv.save(SITE / 'image/paper-disc.webp', quality=82, method=6)
# A4
W, H = int(P(210)), int(P(297)); pg = Image.new('RGB', (W, H), 'white'); dd = slits(im, D, c, '#2A2140'); d0 = ImageDraw.Draw(dd); d0.ellipse((c - P(R), c - P(R), c + P(R), c + P(R)), outline='#2A2140', width=int(P(.35))); pg.paste(dd, (int(W / 2 - D / 2), int(P(6)))); d = ImageDraw.Draw(pg)
f1 = ImageFont.truetype(FD, int(P(8.2))); f2 = ImageFont.truetype('/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc', int(P(4.1))); f3 = ImageFont.truetype(FD, int(P(5.2))); ink = '#2A2140'
HG = lambda w, v: ImageFont.truetype(f'/System/Library/Fonts/ヒラギノ角ゴシック W{w}.ttc', int(P(v)))
y = 199; d.text((P(13), P(y)), '回すと、おどりだす。', font=f1, fill=ink); d.text((P(197), P(y + 4.6)), '明るい所で、片目でどうぞ。', font=HG(6, 3.8), fill=ink, anchor='ra')
# 手順の絵（3つ）。1こま 58×34mm
def art(n):
    q = 4; u = lambda v: v * 10 * q / 2; t = Image.new('RGB', (int(u(58)), int(u(34))), ('#DCCFFF', '#BDEBEE', '#FFD6CF')[n]); g = ImageDraw.Draw(t); L = lambda pts, f=ink, w=.9: g.line([(u(a), u(b)) for a, b in pts], fill=f, width=int(u(w)), joint='curve'); E = lambda x, yy, rx, ry=None, f=ink, **k: g.ellipse((u(x - rx), u(yy - (ry or rx)), u(x + rx), u(yy + (ry or rx))), fill=f, **k)
    if n == 0:  # 切りぬく
        z = int(u(29)); mini = pv.resize((z, z), Image.LANCZOS); t.paste(mini, (int(u(6)), int(u(2.5))), mini)
        L([(36.5, 13), (52, 24.5)], '#FFFDF6', 2.4); L([(36.5, 24.5), (52, 13)], '#FFFDF6', 2.4); L([(36.5, 13), (52, 24.5)], ink, 1.1); L([(36.5, 24.5), (52, 13)], ink, 1.1); E(53.2, 10.6, 3.3, f='#FF5B4A'); E(53.2, 10.6, 1.7, f='#FFCF33'); E(53.2, 26.9, 3.3, f='#FF5B4A'); E(53.2, 26.9, 1.7, f='#FFCF33'); E(44.3, 18.8, .8)
    if n == 1:  # 画びょうで、えんぴつの消しゴムへ（横から見た絵）
        g.rectangle((u(26), u(14.6), u(50), u(19.4)), fill='#FFCF33'); g.rectangle((u(26), u(16.2), u(50), u(17.8)), fill='#F2B705'); g.polygon([(u(50), u(14.6)), (u(56), u(17)), (u(50), u(19.4))], fill='#FFE9C9'); g.polygon([(u(54), u(16.2)), (u(56), u(17)), (u(54), u(17.8))], fill=ink); g.rectangle((u(23), u(14.4), u(26), u(19.6)), fill='#B9BFCB'); g.rounded_rectangle((u(18.4), u(14.6), u(23), u(19.4)), int(u(1)), fill='#FF7F93')
        L([(11, 17), (20.5, 17)], '#6C7488', .7); g.rounded_rectangle((u(14.2), u(3.4), u(15.6), u(30.6)), int(u(.6)), fill='#FFFDF6'); g.rounded_rectangle((u(13.4), u(3.4), u(14.4), u(30.6)), int(u(.5)), fill='#FF5B4A'); g.rounded_rectangle((u(7.4), u(14.2), u(9.4), u(19.8)), int(u(.8)), fill=ink); g.rounded_rectangle((u(9), u(15.4), u(12), u(18.6)), int(u(.8)), fill=ink)
    if n == 2:  # 鏡・盤・目（横から見た絵）
        g.rounded_rectangle((u(5), u(3), u(8), u(31)), int(u(.8)), fill='#FFFDF6'); g.rectangle((u(7.2), u(4.2), u(8.4), u(29.8)), fill='#7CCDF5'); g.rounded_rectangle((u(31), u(4.5), u(32.2), u(29.5)), int(u(.5)), fill='#FF5B4A'); g.rounded_rectangle((u(32.2), u(4.5), u(33.6), u(29.5)), int(u(.5)), fill='#FFFDF6'); g.rectangle((u(31), u(7), u(33.6), u(9.4)), fill=ink); g.rectangle((u(33.6), u(16), u(46), u(18.4)), fill='#FFCF33'); g.rectangle((u(33.6), u(16), u(35.8), u(18.4)), fill='#FF7F93')
        for k in range(9): L([(9.4 + k * 4.2, 8.2), (11.6 + k * 4.2, 8.2)], ink, .6)
        E(51, 8.2, 4.6, 3.4, f='#FFFDF6', outline=ink, width=int(u(.7))); E(49, 8.2, 1.9); E(48.5, 7.4, .6, f='#FFFDF6')
        for a0, a1 in ((-62, 62),): g.arc((u(35.5), u(20.4), u(43.5), u(30.4)), a0 - 90 - 60, a1 - 90 + 60, fill=ink, width=int(u(.9)))
        g.polygon([(u(34.6), u(26.2)), (u(38.1), u(26.6)), (u(35.4), u(29.6))], fill=ink)
    return t.resize((int(P(58)), int(P(34))), Image.LANCZOS)
cap = [('あつ紙にはって、丸く切りぬく。', 'ふちの黒いところ16本も、切りぬく。'), ('まん中の黒い点に画びょうをさし、穴を', '少し広げて、消しゴムにゆるくとめる。'), ('絵を鏡に向け、うらからのぞいたまま、', '左回り（反時計回り）に回す。')]
for n in range(3):
    x0 = 13 + n * 63; m = Image.new('L', (int(P(58)), int(P(34))), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), int(P(2)), fill=255); pg.paste(art(n), (int(P(x0)), int(P(y + 13))), m); d.text((P(x0), P(y + 50)), str(n + 1), font=ImageFont.truetype(FD, int(P(5.6))), fill=ink)
    for k, t in enumerate(cap[n]): d.text((P(x0 + 6.6), P(y + 50.2 + k * 4.6)), t, font=HG(6, 2.85), fill=ink)
d.text((P(13), P(y + 66)), 'はさみと画びょうに気をつけて。小さなお子さんは、おとなの人といっしょに。', font=HG(6, 3.3), fill=ink)
d.text((P(13), P(y + 76)), 'TJ 公式サイト  tj-music.com', font=f3, fill=ink); d.text((P(197), P(y + 78)), '© TJ Project / AquaBit LAB', font=HG(3, 3), fill=ink, anchor='ra')
pg = pg.resize((W // SS, H // SS), Image.LANCZOS); (SITE / 'paper').mkdir(exist_ok=True); pg.save(SITE / 'paper/tj-paper-disc.pdf', resolution=300, quality=90); pg.save(tmp / 'a4.png'); print(tmp / 'a4.png', (SITE / 'paper/tj-paper-disc.pdf').stat().st_size // 1024, 'KB', (SITE / 'image/paper-disc.webp').stat().st_size // 1024, 'KB')
