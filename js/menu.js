// メニューと「聴く」の開け閉め（全ページ）
const $ = q => document.querySelector(q), $$ = q => [...document.querySelectorAll(q)];
const mb = $('.mb'), nav = $('#nav'), men = o => { nav.classList.toggle('open', o); mb.setAttribute('aria-expanded', o); mb.setAttribute('aria-label', o ? 'メニューを閉じる' : 'メニューを開く'); }; mb?.addEventListener('click', () => men(!nav.classList.contains('open'))); nav?.addEventListener('click', () => men(false));
addEventListener('keydown', e => { if (e.key !== 'Escape') return; if (nav?.classList.contains('open')) { men(false); mb.focus(); } $$('details[open]').forEach(d => { d.open = false; }); }); document.addEventListener('click', e => { $$('details[open]').forEach(d => { if (!d.contains(e.target)) d.open = false; }); });
