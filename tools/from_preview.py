"""Builds src/index.html, src/css/site.css and src/_includes/base.njk from the approved design
(website-classic/index.html). Run again whenever the design file changes."""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else root.parent / 'website-classic' / 'index.html').read_text()

css = re.search(r'<style>\n?(.*?)</style>', src, re.S).group(1)
css = css.replace('url("stone.jpg")', 'url("/images/stone.jpg")')
css = re.sub(r'\.sound\{.*?\}\n\.sound\[aria-pressed=true\]\{.*?\}\n', '', css, flags=re.S)
css += '''
/* articles */
.post-list{list-style:none;margin:0 auto;padding:0;max-width:760px;border-top:1px solid var(--line)}
.post-list li{border-bottom:1px solid var(--line)}
.post-list a{display:block;padding:26px 0;color:var(--ink);text-decoration:none}
.post-list a:hover h2{color:var(--terra)}
.post-list h2{font:500 1.5rem/1.3 "Frank Ruhl Libre",serif;margin:0 0 6px;text-align:right;transition:color .2s}
.post-list p{margin:6px 0 0;color:var(--soft)}
.post-meta{color:var(--soft);font-size:.95rem}
.article{max-width:720px;margin-inline:auto}
.article h1{font:500 clamp(2rem,4.6vw,2.9rem)/1.2 "Frank Ruhl Libre",serif;margin:0 0 10px;text-align:center}
.article .post-meta{text-align:center;margin:0 0 40px}
.article .body{font-size:1.1rem;line-height:1.9}
.article .body p{margin:0 0 1.2em}
.article .body h2{font:500 1.5rem/1.3 "Frank Ruhl Libre",serif;margin:1.8em 0 .6em;text-align:right}
.article .body img{max-width:100%;height:auto}
.article .body blockquote{margin:1.5em 0;padding-inline-start:20px;border-inline-start:3px solid var(--terra);color:var(--soft)}
.article .end{text-align:center;margin-top:56px;padding-top:32px;border-top:1px solid var(--line)}
.article .end a.back{display:block;margin-bottom:22px;color:var(--ink)}
.empty{text-align:center;color:var(--soft)}
'''
(root / 'src/css/site.css').write_text(css)

head = src.split('<style>', 1)[0]
head = re.sub(r'<meta name="claude:[^>]*>\n?', '', head)
title = re.search(r'<title>.*?</title>\n?', head).group(0)
fonts = head.replace(title, '').strip()

body = src.split('</style>', 1)[1]
body = body.replace('<div dir="rtl" lang="he">', '', 1)
body = re.sub(r'<p class="note">.*?</p>\n', '', body)
body = re.sub(r'<button class="sound".*?</button>\n', '', body)
body = body.rsplit('</div>', 1); body = body[0] + body[1]
body = body.replace('src="naomi.jpg"', 'src="/images/naomi.jpg"')
body = body.replace('    <a class="nav" href="#contact">יצירת קשר</a>', '    <a class="nav mh" href="/blog/">מאמרים</a>\n    <a class="nav" href="#contact">יצירת קשר</a>')
body = body.replace('<div class="em">', '<div><a href="/blog/" style="color:#fff">מאמרים</a> · <a href="https://www.instagram.com/therapywithnaomi/" style="color:#fff" target="_blank" rel="noopener">אינסטגרם</a></div>\n    <div class="em">')
# real form via Netlify Forms
body = body.replace('<form class="rv d3" id="book-form">', '<form class="rv d3" id="book-form" name="contact" method="POST" action="/thanks/" data-netlify="true" netlify-honeypot="bot-field">\n        <p hidden><label>לא למילוי <input name="bot-field"></label></p>')
body = re.sub(r'\s*<div class="sent" id="sent" hidden>.*?</div>', '', body)
body = re.sub(r"  document\.getElementById\('book-form'\)\.addEventListener\('submit'.*?\n", '', body)
# drop the sound toggle script
body = re.sub(r"\n  const btn = document\.getElementById\('sound'\);.*?\n  \}\);\n", '\n', body, flags=re.S)

top = re.search(r'<div class="top pad">.*?</nav>', body, re.S).group(0)
footer = re.search(r'<footer class="pad">.*?</footer>', body, re.S).group(0)

meta = '<meta name="description" content="נעמי שטיינברג ג׳ושוע, עובדת סוציאלית קלינית (MSW). טיפול דינאמי לנשים ולמבוגרים, בקליניקה בתל אביב ובאונליין.">'
page = f'''<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>נעמי שטיינברג ג׳ושוע · טיפול דינאמי בתל אביב ובאונליין</title>
{meta}
{fonts}
<link rel="stylesheet" href="/css/site.css">
</head>
<body>
{body.strip()}
</body>
</html>
'''
(root / 'src/index.html').write_text(page)

# shared header/footer for article pages: section links point back to the home page
top_site = re.sub(r'href="#(\w[\w-]*)"', r'href="/#\1"', top).replace(' on"', '"')
base = f'''<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{% if title %}}{{{{ title }}}} · {{% endif %}}נעמי שטיינברג ג׳ושוע</title>
{{% if description %}}<meta name="description" content="{{{{ description }}}}">{{% endif %}}
{fonts}
<link rel="stylesheet" href="/css/site.css">
</head>
<body>
{top_site}
<main>
{{{{ content | safe }}}}
</main>
{footer}
<script>
{{
  const bar = document.getElementById('bar');
  addEventListener('scroll', () => bar.classList.toggle('stuck', bar.getBoundingClientRect().top <= 1 && scrollY > 40), {{ passive: true }});
}}
</script>
</body>
</html>
'''
(root / 'src/_includes/base.njk').write_text(base)
print('ok', len(page))
