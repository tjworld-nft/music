#!/usr/bin/env python3
"""ページを全部作り直す：トップ・19曲・お問い合わせ・プライバシー・404・sitemap・js/songs.js・文字（フォント）。
使い方: python3 _dev/build.py        （データは _dev/data/songs.json）
"""
import json, re, html, subprocess, sys, datetime
from pathlib import Path
DEV = Path(__file__).resolve().parent; SITE = DEV.parent
V = '20261225t'; TODAY = '2026-12-25'
S = json.load(open(DEV / 'data/songs.json')); E = html.escape
AL = 'https://music.apple.com/jp/album/%E9%AD%9A%E6%AD%8C-uo-uta/6796327238'
AP = [6796327239, 6796327241, 6796327243, 6796327244, 6796327245, 6796327336, 6796327337, 6796327338, 6796327339, 6796327340, 6796327341, 6796327343, 6796327345, 6796327346, 6796327347, 6796327348, 6796327350, 6796327351, 6796327352]
for s, a in zip(S, AP): s['apple'] = f'{AL}?i={a}'
SPA = 'https://open.spotify.com/album/5G1wIyHQ07ciJe7HjAq37h'; AMZ = 'https://music.amazon.co.jp/albums/B0HC7JG413'
SPR = 'https://open.spotify.com/artist/15LulfyOQ38iy3H7ce7Ivr'; APR = 'https://music.apple.com/jp/artist/%E3%83%86%E3%82%A3%E3%83%BC%E3%82%B8%E3%82%A7%E3%83%BC/1821365578'
GAL = [(3, 'nijiginpo', 'ニジギンポ'), (4, 'kokeginpo', 'コケギンポ'), (7, 'kurohoshiishimochi', 'クロホシイシモチ'), (8, 'utsubo', 'ウツボ'), (9, 'aoumiushi', 'アオウミウシ'), (9, 'shiroumiushi', 'シロウミウシ'), (11, 'tatsunootoshigo', 'タツノオトシゴ'), (11, 'tatsunoitoko', 'タツノイトコ'), (15, 'hanahaze', 'ハナハゼ'), (16, 'kaeruankou', 'カエルアンコウ'), (17, 'kingyohanadai', 'キンギョハナダイ'), (18, 'nekozame', 'ネコザメ'), (19, 'otohimeebi', 'オトヒメエビ')]
IC = {'play': 'M8 5v14l11-7z', 'pause': 'M7 5h4v14H7zM13 5h4v14h-4z', 'next': 'M5 5v14l9-7zM15.5 5H19v14h-3.5z', 'prev': 'M19 5v14l-9-7zM5 5h3.5v14H5z', 'menu': 'M3 6h18v3H3zM3 15h18v3H3z', 'share': 'M12 2.2 17.6 8l-2.1 2.1-2-2V16h-3V8.100l-2 2L6.400 8zM4 13h3v6h10v-6h3v9H4z', 'close': 'M5.2 3 12 9.8 18.8 3 21 5.2 14.2 12 21 18.8 18.8 21 12 14.2 5.2 21 3 18.8 9.8 12 3 5.2z', 'down': 'M10.5 4h3v10l4-4 2 2-7.500 7.500-7.500-7.500 2-2 4 4z'}
def ic(k): return f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="{IC[k]}"/></svg>'
def en(t): return '' if re.search(r'[぀-ヿ一-鿿]', t) else ' lang="en"'
def css(p): return ';'.join(f'--{k}:{p[k]}' for k in ('bg', 'disc', 't2', 't1b', 'wall', 'ink'))
# 曲名の、折ってよい所（｜）。これ以外の所では折らない
BR = {1: '魚歌 ｜― UO-UTA ―', 4: 'Rockin’ ｜リーゼント☆｜コケギンポ', 6: 'アネモネビート｜☆1ハマ2クマ｜3カクレ', 7: 'イシモチ★｜リズム de Night', 8: 'ウツボ de ｜ノリノリ☆｜ビーチ', 9: 'ウミウシ★｜カラフル・｜パレード！', 10: 'サビハゼ☆｜スカッと｜サンドシャッフル', 11: 'タツノトモダチ｜大作戦', 12: 'ドチドチ｜サンシャイン', 13: 'ファンキー・｜ハコで行こう！', 14: '紫炎（しえん）の｜シェルター'}
def T(s): t = BR.get(s['no'], s['title']); assert t.replace('｜', '') == s['title'], t; return W(t.split('｜') if '｜' in t else t.split(' '), ' ' if '｜' not in t else '')
def W(a, sep): return (sep + '<wbr>' if not sep else sep).join(f'<span class="w">{E(x.strip())}</span>' + (' ' if x.endswith(' ') else '') for x in a)

def head(title, desc, url, base, s=None, og=None, ld=None, index=True, stage=True):
    p = (s or S[0])['pal']; og = og or f'https://tj-music.com/image/og/{(s or S[0])["slug"]}.jpg'
    return f'''<!DOCTYPE html>
<html lang="ja" data-base="{base}" style="{css(p)}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{'index,follow,max-image-preview:large' if index else 'noindex'}">
<meta name="theme-color" content="{p['bg']}">
<link rel="icon" href="{base}image/favicon-32.png?v={V}" sizes="32x32" type="image/png">
<link rel="icon" href="{base}image/favicon-192.png?v={V}" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="{base}image/apple-touch-icon.png?v={V}">
<meta property="og:type" content="{'music.song' if s else 'website'}">
<meta property="og:site_name" content="TJ Official">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{og}?v={V}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="ja_JP">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{base}font/dela.woff2?v={V}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}css/tj.css?v={V}">
''' + (f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(",", ":"))}</script>\n' if ld else '') + (early(base, (s or S[0])['no']) if stage else '') + '</head>\n'
def header(base, sub=False):
    r = base if sub else ''
    L = [('songs', '19曲'), ('real', '本物の海'), ('albums', 'アルバム'), ('tj', 'TJのこと'), ('listen', 'フルで聴く')]
    return f'''<a class="skip" href="#main">本文へ</a>
<header class="hd"><a class="logo" href="{base}">TJ<small>AIバーチャルシンガー</small><span class="sr">公式サイトのトップへ</span></a>
<button class="mb" type="button" aria-expanded="false" aria-controls="nav" aria-label="メニューを開く">{ic('menu')}{ic('close')}<span aria-hidden="true">メニュー</span></button>
<nav class="nav" id="nav" aria-label="メニュー">{''.join(f'<a href="{r}#{k}">{t}</a>' for k, t in L)}</nav></header>
'''
def footer(base, cc=True):
    h = footer_(base, cc); return h if cc else h[:h.index('<div class="mini"')]  # 曲のないページには、再生中のバーを置かない
def footer_(base, cc):
    return f'''<footer class="ft"><div class="in">{'<p class="cc">さいごまで、<span class="nw">1体も動いていません。</span></p>' if cc else ''}
<ul><li><a href="{base}">トップ</a></li><li><a href="{base}#songs">19曲</a></li><li><a href="{base}#albums">アルバム</a></li><li><a href="{base}contact.html">お問い合わせ</a></li><li><a href="{base}privacy.html">プライバシーポリシー</a></li></ul>
<ul><li><a href="https://aquabit-lab.com/" target="_blank" rel="noopener">制作：AquaBit LAB</a></li><li><a href="https://miura-diving.com/" target="_blank" rel="noopener">三浦 海の学校</a></li></ul>
<small>© 2025–2026 TJ Project / AquaBit LAB. All Rights Reserved.<br>Spotify は Spotify AB、Apple Music は Apple Inc.、Amazon Music は Amazon.com, Inc. の商標です。</small></div></footer>
<div class="mini" role="group" aria-label="再生中の曲"><span class="rec" aria-hidden="true"></span><div class="mm"><a href="#stage"><b data-s="title"></b><span class="sr">の舞台を見る</span></a>{full(S[0])}</div><button class="rb" type="button" data-act="play" aria-label="再生・停止">{ic('pause')}</button><button class="rb" type="button" data-act="next" aria-label="次の曲">{ic('next')}</button></div>
<p class="sr" id="live" role="status" aria-live="polite"></p>
'''
def full(s):
    return f'<details class="full"><summary>フルで聴く</summary><div><a data-h="spotify" href="https://open.spotify.com/track/{s["spotify"]}" target="_blank" rel="noopener">Spotify</a><a data-h="apple" href="{s["apple"]}" target="_blank" rel="noopener">Apple Music</a></div></details>'
def links(s):
    return f'<div class="lk"><a href="https://open.spotify.com/track/{s["spotify"]}" target="_blank" rel="noopener">Spotifyでフルを聴く</a><a href="{s["apple"]}" target="_blank" rel="noopener">Apple Musicでフルを聴く</a></div>'
def stage(s, base, h1, story=False):
    n = s['no']; sl = ''.join(f'<button type="button" data-song="{x["no"]}" {'aria-current="true" ' if x["no"] == n else ''}aria-label="{x["no"]}曲目 {E(x["title"])}" style="--c:{x["pal"]["bg"]}"><img src="{base}image/clay/{x["slug"]}-1.webp?v={V}" alt="" width="160" height="160" loading="lazy" decoding="async"></button>' for x in S)
    st = '' if not story else '<div class="story">' + ''.join(f'<div class="beat" data-p="{i + 1}"><h2>{a}</h2><p>{b}</p></div>' for i, (a, b) in enumerate(STORY)) + f'<span id="tane"></span><a class="all" href="#songs">19曲へ{ic("down")}</a></div>'
    return f'''<section id="stage" class="stage{' has-story' if story else ''}" data-song="{n}" aria-label="回るレコード">
<i class="tint t" aria-hidden="true"></i><i class="tint b" aria-hidden="true"></i><div class="pin"><picture class="poster"><source media="(max-aspect-ratio: 82/100)" srcset="{base}image/stage/{s['slug']}-tall0.webp?v={V}"><img src="{base}image/stage/{s['slug']}-wide0.webp?v={V}" alt="レコード盤の上に、ねんどのTJ16体と{E(lead(s))}の人形が輪になってならんでいる" width="1600" height="1000" fetchpriority="high"></picture><noscript><picture class="poster"><source media="(max-aspect-ratio: 82/100)" srcset="{base}image/stage/{s['slug']}-tall.webp?v={V}"><img src="{base}image/stage/{s['slug']}-wide.webp?v={V}" alt="" width="1600" height="1000"></picture></noscript>
<canvas id="cv" role="img" aria-label="レコード盤の上で、ねんどのTJと海の生き物がおどる。横にドラッグすると、盤を手で回せます"></canvas>
<div class="hud"><div class="intro">{h1}</div>
<div class="now"><p class="nt"><span class="no" data-s="no">{n:02d}</span><button class="tane" type="button" data-act="shutter" aria-pressed="false">種あかし</button></p><div class="lab"><h2 data-s="title">{T(s)}</h2><p data-s="note">{E(s['note'])}</p></div><div class="fs">{full(s)}<button class="rb l" type="button" data-act="share" aria-label="この曲を友だちに送る">{ic('share')}</button></div></div>
<div class="ctl"><button class="play" type="button" data-act="play"><span class="rec" aria-hidden="true"></span><span><span class="lbl">針を落とす</span><small>30秒の試聴</small></span></button>{'<a class="down" href="#tane">種あかし' + ic('down') + '</a>' if story else ''}
<div class="sub2"><button class="rb" type="button" data-act="prev" aria-label="前の曲">{ic('prev')}</button><button class="rb" type="button" data-act="next" aria-label="次の曲">{ic('next')}</button><p class="rpm" aria-hidden="true"><b>0</b>回転／分</p></div></div></div>
<div class="shelf" role="group" aria-label="19曲からえらぶ">{sl}</div></div>
{st}<noscript><p class="nojs"><b>{E(s['title'])}</b><audio controls preload="none" src="{base}{s['audio']}"></audio></p></noscript></section>
'''
STORY = [('実は、1体も<br>動いていません。', '人形は、ぜんぶ固まったまま。動いているのは、レコードだけです。'),
         ('となりどうしで、<br>少しだけポーズが<br>ちがう。', 'スクロールすると、盤が回ります。ゆっくり回して、見くらべてみてください。'),
         ('速く回すと、<br>おどりだす。', '1回転を16コマに分けて見せると、絵がつながって見えます。180年以上前からある「ゾートロープ」と同じしくみです。'),
         ('1体ふやすと、<br>泳ぎだす。', 'TJは16体。生き物の数を変えると、向きが変わります。</p><p class="n3" role="group" aria-label="生き物の数"><button type="button" data-n="15" aria-pressed="false">15<small>うしろへ</small></button><button type="button" data-n="16" aria-pressed="false">16<small>その場で</small></button><button type="button" data-n="17" aria-pressed="false">17<small>前へ</small></button>')]
def sleeve(s, base='', go=True):
    return f'''<li class="sleeve-w" style="--c:{s['pal']['bg']};--v:{s['pal']['disc'] if s['pal']['disc'] != '#FFFDF6' else s['pal']['t2']}"><button class="sleeve" type="button" data-song="{s['no']}" aria-label="{E(s['title'])}をかける"><span class="vn"></span><span class="jk"><img src="{base}image/sleeve/{s['slug']}-480.webp?v={V}" alt="" width="480" height="480" loading="lazy" decoding="async"></span><span class="pb">{ic('play')}</span></button>
<h3{en(s['title'])}><a href="{base}songs/{s['slug']}/">{T(s)}</a></h3><p><span lang="ja">{E(s['name']).replace('・', '・<wbr>')}</span><span>{s['dur']}</span></p></li>'''
# 文の折り返し：ひらがなから漢字・カタカナ・数字に変わる所と、句読点のあとだけで折る（言葉の途中で行を変えない）
def cuts(t):
    t = re.sub(r'(\d(?:st|nd|rd)) (?=Album)', '\\1\u00a0', t)
    t = re.sub(r'(?<=[ぁ-ん])(?=[一-龥ァ-ヴA-Za-z0-9「『“（])', '|', t); t = re.sub(r'(?<=[、。」』）”／])(?=[^、。」』）”|])', '|', t)
    t = re.sub(r'(^|\||[一-龥])([おご])\|', r'\1\2', t); t = re.sub(r'([のがはをにでともやりて])([おご])\|(?=[一-龥])', r'\1|\2', t)
    for a, b in KEEP: t = t.replace(a, b)
    return t
KEEP = [('お問い|合わせ', 'お問い合わせ'), ('お問い合わせ|', 'お問い合わせ'), ('生き|物', '生き物'), ('見た|目', '見た目'), ('その|場', 'その場'), ('行き|来', '行き来'), ('使い|方', '使い方'), ('この|一息', 'この一息'), ('取り|', '取り'), ('打ち|', '打ち'), ('噛み|砕', '噛み砕'), ('ひと|休み', 'ひと休み'), ('三浦 海の|学校', '三浦 海の学校'), ('海の|生き', '海の生き'), ('この|ページ', 'このページ')]  # 1つの言葉として見せる
def kugiri(h): return re.sub(r'<(p|dd|dt)(?: [^>]*)?>.*?</\1>', lambda m: ''.join(x if x.startswith('<') else cuts(x).replace('|', '<wbr>') for x in re.split(r'(<[^>]+>)', m[0])), h, flags=re.S)
MODS = ['app', 'stage', 'show', 'deck', 'songs', 'cast', 'cast-a', 'cast-b', 'casts', 'pose', 'wall', 'math']
def cast_files():  # 曲ごとに、最初に要る人形の名前（js/cast.js に聞く）
    js = "import { SONGS } from './js/songs.js'; import { castOf } from './js/cast.js'; const o = {}; for (const S of SONGS) { const c = castOf(S); o[S.no] = [...new Set(['tj', c.noteM || 'note', 'rod', 'bubble', 'arm', 'roof', 'pole', ...c.cast.map(x => x.m), ...c.deco.map(x => x.m)])]; } console.log(JSON.stringify(o));"
    return {int(k): v for k, v in json.loads(subprocess.run(['node', '--input-type=module', '-e', js], cwd=SITE, capture_output=True, text=True, check=True).stdout).items()}
CF = {}
def early(base, no):
    """部品のすべてに版の番号をつける（古い部品と新しい本体がまざらないように）＋最初に要る物を先に読みこむ"""
    m = json.dumps({'imports': {f'{base}js/{k}.js': f'{base}js/{k}.js?v={V}' for k in MODS}}, separators=(',', ':'))
    return f'<script type="importmap">{m}</script>\n' + ''.join(f'<link rel="modulepreload" href="{base}js/{k}.js?v={V}">' for k in MODS) + '\n' + ''.join(f'<link rel="preload" href="{base}m/{k}.bin?v={V}" as="fetch" crossorigin fetchpriority="low">' for k in CF.get(no, [])) + '\n'
def scripts(base): return f'<script>window.TJV="{V}"</script><script type="module" src="{base}js/app.js?v={V}"></script><script type="module" src="{base}js/menu.js?v={V}"></script>\n</body>\n</html>\n'
ORG = {'@type': 'MusicGroup', '@id': 'https://tj-music.com/#tj', 'name': 'TJ', 'alternateName': ['ティージェー', 'TJ - ティージェー'], 'url': 'https://tj-music.com/', 'image': 'https://tj-music.com/image/og/01-uo-uta.jpg', 'description': '最新のAIと人間のクリエイティビティが溶け合って生まれたバーチャルシンガー。海のように自由な発想でジャンルを泳ぎ回る。', 'genre': ['J-Pop', 'Electronic'], 'sameAs': [SPR, APR]}
def iso(ms): x = round(ms / 1000); return f'PT{x // 60}M{x % 60}S'
def rec(s): return {'@type': 'MusicRecording', '@id': f'https://tj-music.com/songs/{s["slug"]}/#song', 'name': s['title'], 'position': s['no'], 'duration': iso(s['ms']), 'url': f'https://tj-music.com/songs/{s["slug"]}/', 'byArtist': {'@id': 'https://tj-music.com/#tj'}, 'inAlbum': {'@id': 'https://tj-music.com/#uo-uta'}, 'sameAs': [f'https://open.spotify.com/track/{s["spotify"]}', s['apple']]}
def album(tr=True): return {'@type': 'MusicAlbum', '@id': 'https://tj-music.com/#uo-uta', 'name': '魚歌 - UO-UTA -', 'datePublished': '2026-07-30', 'numTracks': 19, 'albumProductionType': 'https://schema.org/StudioAlbum', 'byArtist': {'@id': 'https://tj-music.com/#tj'}, 'image': 'https://tj-music.com/image/covers/uo-uta-960.webp', 'sameAs': [SPA, AL, AMZ], **({'track': {'@type': 'ItemList', 'numberOfItems': 19, 'itemListElement': [{'@type': 'ListItem', 'position': s['no'], 'item': rec(s)} for s in S]}} if tr else {})}
ALB = [('魚歌 - UO-UTA -', '3rd Album／2026年7月30日／19曲・63分41秒', '海の生き物が主役の、全19曲の“海のいきもの図鑑”。', 'uo-uta', '#FF5B4A', [('Spotify', SPA), ('Apple Music', AL), ('Amazon Music', AMZ), ('ほかの配信', 'https://distrokid.com/hyperfollow/5a42201/---uo-uta--')]),
       ('Certification Symphony', '2nd Album／2025年／14曲', 'オープンウォーターからインストラクターまで。ダイバーの認定ステップを、一段ずつ歌にしたコンセプトアルバム。', 'certification-symphony', '#FFCF33', None), ('Dive Drive Collection', '1st Album／2025年／14曲', 'デビューアルバム。海へ向かう高揚から、SUP、ウェットスーツの季節、潮騒の夜まで。', 'dive-drive-collection', '#2FB9C4', None)]
def old_links():
    """前のトップにあった1枚目・2枚目の行き先（data/albums.json）"""
    return json.load(open(DEV / 'data/albums.json'))
def index():
    b = './'; o = old_links()
    h1 = '<h1>針を落とすと、<br>泳ぎだす。</h1>'
    al = ''
    for t, m, d, f, c, L in ALB:
        L = L or [tuple(x) for x in o[f]]; al += f'''<li><div class="cv" style="--l:{c}"><i></i><img src="image/covers/{f}-960.webp" srcset="image/covers/{f}-480.webp 480w, image/covers/{f}-960.webp 960w" sizes="(max-width:900px) 80vw, 340px" alt="TJ『{E(t)}』のジャケット" width="960" height="960" loading="lazy" decoding="async"></div><h3{en(t)}>{E(t)}</h3><p class="m">{m}</p><p>{d}</p><details class="full"><summary>聴く</summary><div>{''.join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in L)}</div></details></li>'''
    pd = ''.join(f'''<li><button class="pic" type="button" data-song="{n}" aria-label="{w}の曲をかける"><img src="image/real/{f}.webp" alt="{w}の写真" loading="lazy" decoding="async"><span class="clay" data-bg="image/clay/{S[n - 1]['slug']}-16.webp?v={V}" style="--c:{S[n - 1]['pal']['bg']}"></span></button><h3>{w}</h3></li>''' for n, f, w in GAL)
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'WebSite', '@id': 'https://tj-music.com/#website', 'url': 'https://tj-music.com/', 'name': 'TJ Official', 'inLanguage': 'ja'}, ORG, album()]}
    return head('TJ（ティージェー）公式｜海の生き物が主役の19曲『魚歌 - UO-UTA -』', 'AIバーチャルシンガーTJ（ティージェー）の公式サイト。レコードに針を落とすと、ねんどのTJと海の生き物が曲にあわせておどります。3rd Album『魚歌 - UO-UTA -』全19曲を試聴できます。', 'https://tj-music.com/', b, ld=ld, og='https://tj-music.com/image/og/top.jpg') + '<body>\n' + header(b) + '<main id="main">\n' + stage(S[0], b, h1, True) + f'''<section class="sec paper" id="songs"><header><h2 class="big">19曲、<span class="nw">19枚。</span></h2><p>海の生き物が主役の、3rd Album<span class="nw">『魚歌 - UO-UTA -』。</span><span class="nw">ジャケットを押すと、その場で回りだします（30秒の試聴）。</span></p></header>
<ol class="box">{''.join(sleeve(s) for s in S)}<li class="sleeve-w any" style="--c:var(--paper);--v:#2A2140;--w:{','.join(f"{s['pal']['bg']} 0 {(i + 1) * 360 / 19:.2f}deg" for i, s in enumerate(S))}"><button class="sleeve" type="button" data-act="any" aria-label="おまかせで1曲かける"><span class="vn"></span><span class="jk"><b>？</b></span><span class="pb"><svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M8 5v14l11-7z"/></svg></span></button><h3>おまかせ</h3><p><span>どの子が、出るかな</span></p></li></ol></section>
<section class="sec" id="real"><header><h2 class="big">本物も、<span class="nw">三浦の海にいる。</span></h2><p>歌の主役の多くは、神奈川・三浦の海でも暮らしています。<br>写真を押すと、ねんどの子が歌いだします。</p></header>
<ul class="pd">{pd}</ul><div class="go"><a class="btn" href="https://miura-diving.com/" target="_blank" rel="noopener">三浦の海へ、もぐりに行く</a><a class="btn w" href="https://miura-diving.com/sea-life/" target="_blank" rel="noopener">三浦 海の学校の、生き物図鑑</a></div></section>
<section class="sec paper" id="albums"><header><h2 class="big">アルバム</h2></header><ul class="lp">{al}</ul></section>
<section class="sec" id="tj"><div class="tj"><div class="sheet out" role="img" aria-label="16のポーズでおどる、ねんどのTJ"><span class="f" data-bg="image/tj-16.webp?v={V}"></span></div><div><h2><span class="nw">海のように</span><span class="nw">自由に、</span><br><span class="nw">ジャンルを</span><span class="nw">泳ぐ。</span></h2><p>TJ（ティージェー）は、最新のAIと、人の想像力から生まれたバーチャルシンガー。スカもファンクもスウィングもバラードも、海を泳ぐように行き来します。</p><p class="cc">この一息（ブレス）が、<span class="nw">世界を揺らす波になる。</span></p></div></div></section>
<section class="sec paper" id="paper"><div class="tj"><div class="pdisc"><img src="image/paper-disc.webp?v={V}" alt="16体のTJと17体の魚がならんだ、紙の盤" width="1200" height="1200" loading="lazy" decoding="async"></div><div><h2><span class="nw">おうちで、</span><span class="nw">回す。</span></h2><p>印刷して切りぬき、鏡の前で回すと、TJが動いて見えます。ふちのすきまから、片目でのぞいてください。</p><div class="go l"><a class="btn" href="paper/tj-paper-disc.pdf?v={V}" target="_blank" rel="noopener">紙の盤をもらう（PDF・A4）</a></div></div></div></section>
<section class="sec listen" id="listen"><h2>フルで聴く</h2><div class="go"><a class="btn" href="{SPR}" target="_blank" rel="noopener">Spotify</a><a class="btn" href="{APR}" target="_blank" rel="noopener">Apple Music</a><a class="btn" href="{AMZ}" target="_blank" rel="noopener">Amazon Music</a></div><p class="more"><a href="https://distrokid.com/hyperfollow/5a42201/---uo-uta--" target="_blank" rel="noopener">ほかの配信サービス</a></p><div class="obi" style="--s:url(../image/tj-16.webp?v={V})" aria-hidden="true">{''.join(f'<i style="--n:{k}"></i>' for k in range(8))}</div></section>
</main>
''' + footer(b) + scripts(b)
def lead(s): return '青い魚' if s['no'] == 1 else s['name'].split('・')[0]
def songpage(s):
    b = '../../'; i = s['no'] - 1; nx = S[(i + 1) % 19]; pv = S[i - 1]; name = s['name']; url = f'https://tj-music.com/songs/{s["slug"]}/'
    g = [x for x in GAL if x[0] == s['no']]
    h1 = f'<p class="kick">『魚歌 - UO-UTA -』{s["no"]}曲目</p><h1{en(s["title"])}>{T(s)}</h1>'
    ld = {'@context': 'https://schema.org', '@graph': [{**rec(s), 'description': s['note'], 'audio': {'@type': 'AudioObject', 'contentUrl': f'https://tj-music.com/{s["audio"]}', 'encodingFormat': 'audio/mp4', 'duration': 'PT30S', 'name': s['title'] + '（試聴30秒）'}}, ORG, album(False), {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'TJ公式サイト', 'item': 'https://tj-music.com/'}, {'@type': 'ListItem', 'position': 2, 'name': s['title'], 'item': url}]}]}
    ph = '' if not g else '<ul class="pd">' + ''.join(f'<li><span class="pic"><img src="{b}image/real/{f}.webp" alt="{w}の写真" loading="lazy" decoding="async"></span><h3>本物の{w}</h3></li>' for _, f, w in g) + '</ul>'
    return head(f'{s["title"]}｜{name}の歌｜TJ（ティージェー）', f'TJ『魚歌 - UO-UTA -』{s["no"]}曲目「{s["title"]}」。主役は{name}。{s["note"]}'[:128], url, b, s=s, ld=ld) + '<body class="sub">\n' + header(b, True) + '<main id="main">\n' + stage(s, b, h1) + f'''<section class="sec paper"><div class="tj one"><div class="sheet" style="background:{s['pal']['bg']}" role="img" aria-label="ねんどの{E(lead(s))}"><span class="f" data-bg="{b}image/clay/{s['slug']}-16l.webp?v={V}"></span></div><div><h2>{W(name.replace('・', '・｜').replace('の仲間', 'の｜仲間').split('｜'), '')}</h2><p>{E(s['note'])}</p><p>曲の長さ {s['dur']}</p>{links(s)}</div></div>{ph}<p class="more"><a href="{b}#tane">実は、1体も動いていません。</a></p></section>
<section class="sec"><header><h2 class="big">つぎは、<span class="nw">どれにする？</span></h2></header><ol class="box">{''.join(sleeve(x, b, False) for x in [S[(i + k) % 19] for k in (1, 2, 3, 4)])}</ol><div class="go"><a class="btn" href="{b}#songs">19曲ぜんぶ見る</a></div></section>
</main>
''' + footer(b) + scripts(b)
def plain(f, title, desc, body, index=True):
    body = re.sub(r'-16\.webp\?v=\w+', f'-16.webp?v={V}', body)
    s = S[0]; return head(title, desc, f'https://tj-music.com/{f}', '/' if f == '404.html' else './', index=index, stage=False, og='https://tj-music.com/image/og/top.jpg') .replace('</head>', (lambda m: f'<link rel="preload" href="{("/" if f == "404.html" else "./") + m[1]}?v={V}" as="image" fetchpriority="high">\n</head>' if m else '</head>')(re.search(r'\.\./(image/\w+-16\.webp)', body)), 1) + '<body class="sub flat">\n' + header('/' if f == '404.html' else './', True) + f'<main id="main">{body}</main>\n' + footer('/' if f == '404.html' else './', cc=False) + f'<script type="module" src="{"/" if f == "404.html" else "./"}js/menu.js?v={V}"></script>\n</body>\n</html>\n'
def fonts(pages):
    import os
    heads, allc = set('0123456789'), set()
    for h in pages.values():
        h2 = re.sub(r'<(script|style)[\s\S]*?</\1>', '', h)
        for t in re.findall(r'<h[123][^>]*>([\s\S]*?)</h[123]>', h2) + re.findall(r'class="(?:cc|logo)"[^>]*>([\s\S]*?)</(?:p|span|a)>', h2): heads |= set(html.unescape(re.sub(r'<[^>]+>', '', t)))
        allc |= set(html.unescape(re.sub(r'<[^>]+>', '', h2)))
    for s in S: heads |= set(''.join(s['wall']) + s['title'] + s['name']); allc |= set(s['title'] + s['name'] + s['note'])
    heads |= set('針を落とす上げる止める19曲本物の海アルバムTJのことフルで聴く'); allc |= set(''.join(re.findall(r"'([^'\n]*[぀-ヿ一-鿿][^'\n]*)'", re.sub(r'(?m)^\s*//.*$|/\*[\s\S]*?\*/', '', (SITE / 'js/app.js').read_text() + (SITE / 'js/menu.js').read_text()))))  # 画面に出る知らせの字も
    F = {'dela': (str(DEV / 'font/DelaGothicOne-Regular.ttf'), heads), 'zen': (str(DEV / 'font/ZenKakuGothicNew-Bold.ttf'), allc | heads)}
    for k, (src, ch) in F.items():
        ch = ''.join(sorted(c for c in ch if c >= ' ')); key = DEV / f'data/font-{k}.txt'
        if key.exists() and key.read_text() == ch and (SITE / f'font/{k}.woff2').exists(): continue
        subprocess.run([sys.executable, '-m', 'fontTools.subset', src, f'--text={ch}', '--flavor=woff2', '--layout-features=palt,kern,liga,vert', f'--output-file={SITE}/font/{k}.woff2'], check=True); key.write_text(ch); print('font', k, len(ch), (SITE / f'font/{k}.woff2').stat().st_size // 1024, 'KB')
def main():
    f = SITE / 'css/tj.css'; t = f.read_text(); n = re.sub(r'\?v=\w+', f'?v={V}', t); n != t and f.write_text(n)  # CSS の中の番号も、いっしょに上げる
    from pages import contact, privacy, notfound
    CF.update(cast_files()); P = {'index.html': index()}
    c = SITE / 'css/tj.css'; t = c.read_text(); n = re.sub(r'(font/\w+\.woff2|image/wave-16\.webp)(\?v=\w+)?', rf'\1?v={V}', t); n != t and c.write_text(n)  # 書体にも同じ番号
    for s in S: P[f'songs/{s["slug"]}/index.html'] = songpage(s)
    P['contact.html'] = plain('contact.html', 'お問い合わせ｜TJ（ティージェー）公式', 'TJ（ティージェー）へのご質問、楽曲のご利用、コラボレーション、メディア掲載のご相談はこちらから。', contact())
    P['privacy.html'] = plain('privacy.html', 'プライバシーポリシー｜TJ（ティージェー）公式', 'TJ（ティージェー）公式サイトにおける個人情報の取り扱いについて。', privacy())
    P['404.html'] = plain('404.html', 'ページが見つかりません｜TJ（ティージェー）公式', 'お探しのページは見つかりませんでした。', notfound(), False)
    for f, h in P.items(): (SITE / f).parent.mkdir(parents=True, exist_ok=True); (SITE / f).write_text(kugiri(h))
    ICN = json.load(open(DEV / 'data/icons.json'))
    for s in S: s['icon'] = {**ICN['*'], **ICN.get(str(s['no']), {})}
    for x in S: x['br'] = BR.get(x['no'], x['title'].replace(' ', ' ｜')).replace('｜', '|')
    keep = ('no', 'br', 'icon', 'slug', 'title', 'name', 'note', 'wall', 'dur', 'spotify', 'apple', 'audio', 'beat', 'bars', 'dance', 'pal')
    (SITE / 'js/songs.js').write_text("// _dev/build.py が作る（手で直さない。元は _dev/data/songs.json）\nexport const SONGS = " + json.dumps([{**{k: s[k] for k in keep}, 'note': cuts(s['note'])} for s in S], ensure_ascii=False, separators=(',', ':')) + ';\n')
    u = [('', '1.0')] + [(f'songs/{s["slug"]}/', '0.8') for s in S] + [('contact.html', '0.4'), ('privacy.html', '0.2')]
    (SITE / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>https://tj-music.com/{a}</loc><lastmod>{TODAY}</lastmod><priority>{p}</priority></url>\n' for a, p in u) + '</urlset>\n')
    fonts(P); print('ページ', len(P))
if __name__ == '__main__': sys.path.insert(0, str(DEV)); main()
