# TJ（ティージェー）公式サイト — tj-music.com

AIバーチャルシンガー TJ の公式サイト。`main` に push すると GitHub Actions が Xserver へ FTP で反映する（`_dev/` は上げない）。

## 「針を落とすと、泳ぎだす。」（2026-12-25〜）

レコード盤の上に、少しずつ形のちがうねんどの人形がならんでいる。盤が 1/16 回転するごとに1コマだけ見せると、動いて見える（ゾートロープ）。
**人形は1体も動かしていない。動かしているのは盤の角度だけ。**

- シャッターは 1回転16コマ。TJ は16体（その場で動く）、生き物は17体（少しずつ前へ進む）
- 1つの輪は、必ず同じ種類・同じ色だけ（ちがう物をまぜると、コマごとに入れかわって見える）
- 1回転＝`beat.loop` 拍。曲の速さと動きが合う

| 場所 | 中身 |
|---|---|
| `_dev/data/songs.json` | **19曲の正本**（曲名・折ってよい所 `|`・色・生き物・拍・一言・Spotify/Apple Music） |
| `_dev/data/albums.json` | 3枚のアルバム |
| `_dev/build.py` `_dev/pages.py` | 全23ページ・sitemap・`js/songs.js`・書体を作る |
| `js/app.js` | 進行（再生・曲がえ・種あかし・一覧のジャケットの中で回す `dock`・曲ページの説明とURLの入れかえ `turn`・共有）。見る高さは `VIEW`、カメラは `layout()` の `App.lay` |
| `js/menu.js` | メニュー（3Dを使わないページでも動く） |
| `js/stage.js` `js/show.js` `js/wall.js` | 自作の WebGL2（外の部品は使っていない） |
| `js/deck.js` | レコードプレーヤー（AudioWorklet。手で回すと音も回る。種あかし中は音がこもる） |
| `js/cast*.js` `js/pose.js` | どの曲に何をならべるか・骨の動き |
| `m/*.bin` | ねんどの人形（形・骨・色）。作り方は `_dev/model/` |
| `audio/uo-uta/` | 『魚歌』の試聴（各30秒） |

`songs/*/index.html`・`index.html`・`js/songs.js`・`sitemap.xml`・`font/*.woff2` は作られる物。**手で直さず、元を直して作り直す。**

## 直し方

```bash
python3 -m venv ~/tj-venv && source ~/tj-venv/bin/activate && pip install fonttools brotli pillow numpy
python _dev/build.py            # ページを作り直す
python _dev/serve.py . 8991     # 見る → http://127.0.0.1:8991/
```

- 絵（ジャケット・OGP・静止画）を撮り直す：`serve.py` を動かしたまま `python _dev/images.py sleeve`（`clay` `og` `tj` `sub` `stage`、`--no 1,5` で曲をえらぶ）
  - `clay/*-1.webp`＝棚の小さい絵、`-16.webp`＝16コマのぱらぱら、`-16l.webp`＝曲ページの大きいぱらぱら
  - `stage/*-wide0.webp` `-tall0.webp`＝3Dの前に出る1枚（人形はまだ）、`-wide.webp` `-tall.webp`＝3Dが出ない時の絵。**カメラか針を変えたら `sub` と `stage` を撮り直す**
- 印刷して回せる紙の盤：`python _dev/paper.py`
- CSS・JS・画像・人形を変えたら `_dev/build.py` の `V` を新しくして、もう一度 build（サーバーが長くおぼえているため。CSSの中の `?v=` もそろう）
- 書体は、画面の字と `js/app.js` `js/menu.js` の「' '」の中の日本語から自動で作る。JSに新しい字を足したら build する
- 人形を直す：`_dev/model/` の Python（形の式 → 骨と色つきの `.bin`）。例 `cd _dev/model && python fish_a.py nekozame`
- 曲を足す：`songs.json` に1件・`audio/` に試聴・`js/cast-*.js` に人形 → build → images

確認用：`?gl=off` で3Dなしの見え方。

## 気をつけること

- 生き物の名前は、曲の表記のまま。人形の色やもようは、おもちゃとしての形で、図鑑ではない
- 本物の写真（`image/real/`・`_dev/real.py` で切りぬく）は、三浦 海の学校「海の生き物図鑑」から
- `.tint`（画面の上と下のふちの細い帯）は、iPhoneのSafariの上下のバーを曲の色にそろえるための物。Safariは、この帯の**高さが変わって、新しい物に取りかわった時だけ**色を取り直す（`js/app.js` の `ui()`。片方だけでは効かない）
- 書体は Dela Gothic One と Zen Kaku Gothic New（どちらも SIL Open Font License・`font/OFL.txt`）。使う字だけを入れている
- `google84f73b6f1bf7d2af.html` は Search Console の確認用。消さない

© 2025–2026 TJ Project / AquaBit LAB
