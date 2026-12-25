"""お問い合わせ・プライバシー・404 の中身（文は 2026-09-27 版から引きつぎ）"""
def contact():
    return '''<section class="sec lead duo"><div class="flip" role="img" aria-label="手をふる、ねんどのTJ" style="--s:url(../image/wave-16.webp?v=1)"></div><header><h1 class="big">お問い合わせ</h1><p>TJ（ティージェー）へのご質問、楽曲のご利用、コラボレーション、メディア掲載のご相談は、メールでお気軽にどうぞ。</p></header>
<div class="go"><a class="btn" href="mailto:info@tj-music.com?subject=TJ%E5%95%8F%E3%81%84%E5%90%88%E3%82%8F%E3%81%9B">info@tj-music.com</a></div></section>
<section class="sec paper txt"><h2>お返事について</h2><p>ボタンを押すと、件名の入ったメールが開きます。通常3〜5営業日以内にお返事します（平日 10:00〜18:00、土日祝を除く）。</p>
<h2>公式SNS</h2><p>お知らせは、同じ AquaBit LAB のダイビングスクール「三浦 海の学校」のSNSで出しています。</p><div class="lk"><a href="https://x.com/mumigaku" target="_blank" rel="noopener">X @mumigaku</a><a href="https://www.instagram.com/tj_official_umigaku/" target="_blank" rel="noopener">Instagram @tj_official_umigaku</a></div>
<h2>よくあるご質問</h2><dl><dt>TJの曲を使いたいのですが。</dt><dd>用途を書いて、メールでご相談ください。使い方に合わせてご案内します。</dd><dt>ライブやイベントの予定はありますか。</dt><dd>公式SNSでお知らせします。</dd><dt>TJをメディアで紹介したいのですが。</dt><dd>歓迎です。資料をご用意しますので、お気軽にご連絡ください。</dd></dl></section>'''
def privacy():
    return '''<section class="sec lead"><header><h1 class="big">プライバシー<span class="nw">ポリシー</span></h1><p>TJ（ティージェー）プロジェクトが、このサイトで個人情報をどう扱うかをご説明します。</p></header></section>
<section class="sec paper txt long"><h2>1. お預かりする情報</h2><ul><li>お問い合わせのメール：お名前、メールアドレス、お問い合わせの内容など、ご自身で書いてくださった情報</li><li>アクセスの記録：IPアドレス、ブラウザの種類、アクセス日時、見たページなど、サーバーに残る技術的な情報</li></ul>
<h2>2. Cookieについて</h2><p>いまのところ、このサイトはCookieもアクセス解析の道具も使っていません。使うときは、このページでお知らせします。</p>
<h2>3. 外部サービスについて</h2><p>サイト内の試聴（各曲30秒）は当サイトから直接配信しており、外部サービスには接続しません。Spotify・Apple Music・Amazon Musicなどへは、リンクを押したときだけ移動します。移動先での取り扱いは、各サービスのプライバシーポリシーをご確認ください。</p>
<h2>4. 情報の利用目的</h2><ul><li>サイトの運営・改善</li><li>お問い合わせへの対応</li></ul>
<h2>5. 第三者提供について</h2><p>収集した個人情報は、法令に基づく場合を除き、ご本人の同意なく第三者に提供することはありません。</p>
<h2>6. お問い合わせ</h2><p>ご質問やご要望は、<a href="./contact.html">お問い合わせページ</a>よりご連絡ください。</p><p>最終更新日：2026年12月25日</p></section>'''
def notfound():
    return '''<section class="sec lead duo nf"><div class="flip" role="img" aria-label="からっぽの盤の上で、曲をさがしている針" style="--s:url(../image/lost-16.webp?v=1);--t:3.2s"></div><header><h1 class="big">この盤は、<span class="nw">見つかりません。</span></h1><p>ページが移動したか、なくなったようです。棚から、べつの1枚をえらんでください。</p></header><div class="go"><a class="btn" href="/">トップへ</a><a class="btn w" href="/#songs">19曲を見る</a></div></section>'''
