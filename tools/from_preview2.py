"""Builds src/index.html, src/css/site.css and src/_includes/base.njk from the approved design
(website-classic2/index.html). Run again whenever the design file changes."""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else root.parent / 'website-classic2' / 'index.html').read_text()

def sub1(pat, rep, s, flags=re.S):
    out, n = re.subn(pat, rep, s, count=1, flags=flags)
    assert n == 1, pat
    return out

css = re.search(r'<style>\n?(.*?)</style>', src, re.S).group(1)
css = css.replace('url("stone.jpg")', 'url("/images/stone.jpg")').replace('url("navy.jpg")', 'url("/images/navy.jpg")')
css = re.sub(r'\.vt[^{]*\{[^}]*\}\n', '', css)
css += '''
/* inner pages */
.block{padding-block:clamp(26px,3.5vw,44px) clamp(48px,7vw,84px)}
.serif{font-family:var(--hf)}
.post-list{list-style:none;margin:0 auto;padding:0;max-width:720px;border-top:1px solid var(--line)}
.post-list li{border-bottom:1px solid var(--line)}
.post-list a{display:block;padding:22px 0;color:var(--ink);text-decoration:none}
.post-list a:hover h2{color:var(--rose)}
.post-list h2{font:500 1.35rem/1.3 var(--hf);margin:0 0 6px;transition:color .2s}
.post-list p{margin:6px 0 0;color:var(--soft)}
.post-meta{color:var(--soft);font-size:.93rem}
.article{max-width:680px;margin-inline:auto}
.article h1{font:500 clamp(1.8rem,4vw,2.5rem)/1.25 var(--hf);margin:0 0 10px;text-align:center}
.article .post-meta{text-align:center;margin:0 0 36px}
.article .body{font-size:1.06rem;line-height:1.8}
.article .body p{margin:0 0 1.1em}
.article .body h2{font:500 1.4rem/1.3 var(--hf);margin:1.7em 0 .5em}
.article .body img{max-width:100%;height:auto;border-radius:10px}
.article .body blockquote{margin:1.4em 0;padding-inline-start:18px;border-inline-start:3px solid var(--rose);color:var(--soft)}
.article .end{text-align:center;margin-top:50px;padding-top:30px;border-top:1px solid var(--line)}
.article .end a.back{display:block;margin-bottom:20px}
.empty{text-align:center;color:var(--soft)}
.legal{max-width:680px;margin-inline:auto;line-height:1.75}
.legal h1{font:500 clamp(1.8rem,4vw,2.4rem)/1.25 var(--hf);text-align:center;margin:0 0 24px}
.legal h2{font:500 1.25rem/1.3 var(--hf);margin:1.6em 0 .4em}
.legal .upd{text-align:center;color:var(--soft);font-size:.92rem;margin:-14px 0 8px}
.article .body{position:relative}
.more{margin:8px 0 34px;padding:26px 22px;text-align:center;background:var(--paper);border:1px solid var(--line);border-radius:10px}
.more-t{font:500 1.25rem/1.3 var(--hf);margin:0 0 8px}
.more p{margin:0 auto 16px;max-width:44ch;color:var(--soft)}
'''
(root / 'src/css/site.css').write_text(css)

head = src.split('<style>', 1)[0]
head = re.sub(r'<meta name="claude:[^>]*>\n?', '', head)
title = re.search(r'<title>.*?</title>\n?', head).group(0)
fonts = head.replace(title, '').strip()

body = src.split('</style>', 1)[1]
body = sub1(r'<div dir="rtl" lang="he" id="root" class="vA">\n', '<div id="root" class="vA">\n', body)
body = sub1(r'<p class="note">.*?</p>\n', '', body)
body = sub1(r'<div class="vt".*?</div>\n', '', body)
body = sub1(r'<section class="opening pad".*?</section>\n\n', '', body)
body = sub1(r"\n  const root = document\.getElementById\('root'\).*?setV\('vB'\)\);\n", '\n', body)
body = body.replace('src="naomi.jpg"', 'src="/images/naomi.jpg"')
# client portal: waits for Naomi's choice of system
body = sub1(r'\s*<a class="btn sm portal" href="#portal">אזור אישי</a>', '', body)
body = body.replace('href="blog.html"', 'href="/blog/"').replace('href="access.html"', 'href="/access/"').replace('href="privacy.html"', 'href="/privacy/"').replace('href="terms.html"', 'href="/terms/"').replace('href="cancel.html"', 'href="/cancel/"')
# real forms via Netlify Forms
body = sub1(r'<form class="book rv" id="book-form" aria-label="טופס השארת פרטים">',
  '<form class="book rv" id="book-form" aria-label="טופס השארת פרטים" name="contact" method="POST" action="/thanks/" data-netlify="true" netlify-honeypot="bot-field">\n      <p hidden><label>לא למילוי <input name="bot-field"></label></p>', body)
body = sub1(r'\s*<div class="sent" id="sent".*?</div>', '', body)
body = sub1(r'<form class="rv" id="news-form" aria-label="הרשמה לניוזלטר">',
  '<form class="rv" id="news-form" aria-label="הרשמה לניוזלטר" name="newsletter" method="POST" action="/joined/" data-netlify="true" netlify-honeypot="bot-field">\n    <p hidden><label>לא למילוי <input name="bot-field"></label></p>', body)
body = sub1(r'<input id="n-mail" type="email"', '<input id="n-mail" name="email" type="email"', body)
body = sub1(r'\s*<p class="ok" id="news-ok".*?</p>', '', body)
body = sub1(r"  document\.getElementById\('book-form'\).*?\n", '', body)
body = sub1(r"  document\.getElementById\('news-form'\).*?\n", '', body)

header = re.search(r'<header class="site" id="site">.*?</header>', body, re.S).group(0)
footer = re.search(r'<footer class="pad">.*?</footer>', body, re.S).group(0)

meta = '<meta name="description" content="נעמי שטיינברג ג׳ושוע, עובדת סוציאלית קלינית (MSW), מ.ר. 57406. טיפול פרטני בגישה פסיכודינמית לנשים ונערות, בקליניקה בתל אביב ואונליין.">'
page = f'''<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>נעמי שטיינברג ג׳ושוע · טיפול פסיכודינמי בתל אביב ואונליין</title>
{meta}
<link rel="canonical" href="https://naomisteinberg-msw.com/">
<meta property="og:type" content="website">
<meta property="og:locale" content="he_IL">
<meta property="og:site_name" content="נעמי שטיינברג ג׳ושוע">
<meta property="og:title" content="נעמי שטיינברג ג׳ושוע · טיפול פסיכודינמי לנשים ונערות">
<meta property="og:description" content="עובדת סוציאלית קלינית (MSW). טיפול פרטני בגישה פסיכודינמית, בקליניקה בתל אביב ואונליין.">
<meta property="og:image" content="https://naomisteinberg-msw.com/images/naomi.jpg">
{fonts}
<link rel="stylesheet" href="/css/site.css">
</head>
<body>
{body.strip()}
</body>
</html>
'''
(root / 'src/index.html').write_text(page)

footer = re.sub(r'href="#(\w[\w-]*)"', r'href="/#\1"', footer)
header_site = re.sub(r'href="#(\w[\w-]*)"', r'href="/#\1"', header).replace(' aria-current="true"', '')
base = f'''<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{{% if title %}}{{{{ title }}}} · {{% endif %}}נעמי שטיינברג ג׳ושוע</title>
{{% if description %}}<meta name="description" content="{{{{ description }}}}">{{% endif %}}
<link rel="canonical" href="https://naomisteinberg-msw.com{{ page.url }}">
<meta property="og:title" content="{{ title }} · נעמי שטיינברג ג׳ושוע">
<meta property="og:image" content="https://naomisteinberg-msw.com/images/naomi.jpg">
{fonts}
<link rel="stylesheet" href="/css/site.css">
</head>
<body>
<a class="skip" href="#main">דלג לתוכן</a>
{header_site}
<div class="gap" aria-hidden="true"></div>
<main id="main" tabindex="-1">
{{{{ content | safe }}}}
</main>
{footer}
<script>
{{
  const site = document.getElementById('site');
  addEventListener('scroll', () => site.classList.toggle('stuck', site.classList.contains('stuck') ? scrollY > 20 : scrollY > 140), {{ passive: true }});
}}
</script>
</body>
</html>
'''
import re as _re
_m=_re.search(r'  /\*spk\*/.*?/\*/spk\*/\n', page, _re.S)
assert _m, 'sparkle block missing'
base=base.replace('\n}\n</script>\n</body>', '\n'+_m.group(0)+'}\n</script>\n</body>',1)
assert 'spk-layer' in base
(root / 'src/_includes/base.njk').write_text(base)
print('ok', len(page))
