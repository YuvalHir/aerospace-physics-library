#!/usr/bin/env python3
"""Builds index.html from pages.json. Run after adding a page.
pages.json: semesters{}, courses{path: name}, covers{path: cover-name in assets/covers}, pages[{file,title,kind,added,source?}]"""
import json, html, re, hashlib
from collections import OrderedDict
E = html.escape
d = json.load(open("pages.json", encoding="utf-8"))
KINDS = [("הרצאה", "הרצאות"), ("תרגול", "תרגולים"), ("סיכום", "סיכומים")]
def kind_key(k):
    for i, (s, _) in enumerate(KINDS):
        if k.startswith(s) or (s == "תרגול" and k.startswith("תרגיל")):
            return i
    return len(KINDS)
def num(t):
    m = re.search(r"\d+", t); return int(m.group()) if m else 0
tree = OrderedDict()
for p in d["pages"]:
    course = p["file"].rsplit("/", 1)[0]
    tree.setdefault(course.split("/")[0], OrderedDict()).setdefault(course, []).append(p)
def text_of(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    return E(" ".join(html.unescape(t).split())[:4000].lower())
def semnum(s):
    m = re.search(r"\d+", s); return int(m.group()) if m else 0
out = []
for sem, courses in sorted(tree.items(), key=lambda kv: -semnum(kv[0])):
    n = sum(len(v) for v in courses.values())
    out.append(f'<section class="sem"><div class="semh"><h2>{E(d["semesters"].get(sem, sem))}</h2><span>{n} דפים</span></div><div class="grid">')
    for course, pages in courses.items():
        cname = d["courses"].get(course, course)
        cov = d.get("covers", {}).get(course)
        if cov:
            img = f'<img src="assets/covers/{E(cov)}.svg" alt="" loading="lazy">'
            style = ""
        else:
            h = int(hashlib.md5(course.encode()).hexdigest()[:4], 16) % 360
            img = ""
            style = f' style="background:linear-gradient(135deg,hsl({h} 45% 22%),hsl({(h+50)%360} 50% 38%))"'
        out.append(f'<article class="course"><div class="cover"{style}>{img}<div class="shade"></div><h3>{E(cname)}</h3><span class="cnt">{len(pages)}</span></div><div class="body">')
        groups = OrderedDict()
        for p in sorted(pages, key=lambda x: (kind_key(x.get("kind", "")), num(x["title"]), x["file"])):
            groups.setdefault(kind_key(p.get("kind", "")), []).append(p)
        for ki, items in groups.items():
            label = KINDS[ki][1] if ki < len(KINDS) else "אחר"
            out.append(f'<div class="grp"><h4>{label}</h4><ul>')
            for p in items:
                title = re.sub(r"^(הרצאה|תרגול|תרגיל|סיכום|מערכה|פרק)\s*\d+\s*[:\-–]\s*", "", p["title"])
                m = re.match(r"^(הרצאה|תרגול|תרגיל|מערכה|פרק)\s*(\d+)", p["title"])
                tag = f'{m.group(1)} {m.group(2)}' if m else ""
                out.append(f'<li data-t="{E(p["title"].lower())} {E(cname)} {text_of(p["file"])}"><a href="{E(p["file"])}"><span class="num">{E(tag)}</span><span class="n">{E(title)}</span><svg viewBox="0 0 24 24" width="18" height="18"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></a></li>')
            out.append("</ul></div>")
        out.append("</div></article>")
    out.append("</div></section>")
page = """<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ספריית לימוד</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>
:root{--bg:#f4f1ec;--ink:#17191f;--mut:#6a6f7a;--card:#fff;--line:#e8e3da;--acc:#2f3fd9}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;font-family:Heebo,system-ui,-apple-system,"Segoe UI",Arial,sans-serif;background:var(--bg);color:var(--ink)}
header{max-width:1040px;margin:auto;padding:34px 18px 6px}
h1{margin:0;font-size:34px;font-weight:800;letter-spacing:-.02em}
.sub{margin:6px 0 0;color:var(--mut);font-size:16px}
.search{position:sticky;top:0;z-index:5;background:linear-gradient(var(--bg) 78%,transparent);padding:14px 18px 12px;max-width:1040px;margin:auto}
.search input{width:100%;padding:14px 18px;font:500 16px Heebo,system-ui;border:1.5px solid var(--line);border-radius:999px;background:#fff;color:var(--ink);outline:none;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.search input:focus{border-color:var(--acc)}
main{max-width:1040px;margin:auto;padding:0 18px 70px}
.semh{display:flex;align-items:baseline;justify-content:space-between;margin:26px 2px 12px;border-bottom:2px solid var(--ink);padding-bottom:8px}
.semh h2{margin:0;font-size:22px;font-weight:800}.semh span{color:var(--mut);font-size:14px}
.grid{display:grid;grid-template-columns:1fr;gap:18px}
@media(min-width:720px){.grid{grid-template-columns:1fr 1fr}}
.course{background:var(--card);border-radius:22px;overflow:hidden;box-shadow:0 1px 0 var(--line),0 10px 30px -18px rgba(20,20,40,.35)}
.cover{position:relative;height:150px;overflow:hidden}
.cover img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.shade{position:absolute;inset:0;background:linear-gradient(to top,rgba(0,0,0,.72),rgba(0,0,0,0) 62%)}
.cover h3{position:absolute;right:18px;left:60px;bottom:14px;margin:0;color:#fff;font-size:23px;font-weight:800;line-height:1.15;text-shadow:0 1px 8px rgba(0,0,0,.35)}
.cnt{position:absolute;left:14px;bottom:14px;min-width:30px;height:30px;border-radius:999px;background:rgba(255,255,255,.9);color:var(--ink);font-weight:800;font-size:14px;display:flex;align-items:center;justify-content:center}
.body{padding:6px 16px 14px}
.grp h4{margin:14px 2px 2px;font-size:12px;letter-spacing:.08em;color:var(--mut);font-weight:700}
ul{list-style:none;margin:0;padding:0}
li a{display:flex;align-items:center;gap:10px;padding:13px 2px;border-bottom:1px solid #f0ece4;text-decoration:none;color:inherit;min-height:50px}
li:last-child a{border-bottom:0}
li a svg{flex:none;color:#b3aea4}
.num{flex:none;font-size:12px;font-weight:700;color:var(--acc);background:#eceeff;border-radius:8px;padding:4px 8px;min-width:68px;text-align:center}
.num:empty{display:none}
.n{flex:1;font-weight:500;font-size:16px;line-height:1.3}
li a:active{background:#f7f5f0}
footer{max-width:1040px;margin:auto;padding:0 18px 40px;color:var(--mut);font-size:12px}
.empty{display:none;text-align:center;color:var(--mut);padding:40px}
</style></head><body>
<header><h1>ספריית לימוד</h1><p class="sub">תרגולים, הרצאות וסיכומים אינטראקטיביים, לפי סמסטר וקורס</p></header>
<div class="search"><input id="q" type="search" placeholder="חיפוש בכל הספרייה" autocomplete="off"></div>
<main><div id="list">""" + "".join(out) + """</div><div class="empty" id="empty">לא נמצאו תוצאות</div></main>
<footer>איורי השערים נוצרו במיוחד לספרייה (CC0). הדפים נוצרו בעזרת AI ואינם חומר רשמי של הקורסים.</footer>
<script>
const q=document.getElementById('q');q.addEventListener('input',()=>{const v=q.value.trim().toLowerCase();
document.querySelectorAll('li').forEach(li=>li.style.display=li.dataset.t.includes(v)?'':'none');
document.querySelectorAll('.grp').forEach(g=>g.style.display=[...g.querySelectorAll('li')].some(l=>l.style.display!=='none')?'':'none');
document.querySelectorAll('.course').forEach(c=>c.style.display=[...c.querySelectorAll('li')].some(l=>l.style.display!=='none')?'':'none');
document.querySelectorAll('.sem').forEach(s=>s.style.display=[...s.querySelectorAll('.course')].some(c=>c.style.display!=='none')?'':'none');
document.getElementById('empty').style.display=[...document.querySelectorAll('.sem')].some(s=>s.style.display!=='none')?'none':'block';});
</script></body></html>"""
open("index.html", "w", encoding="utf-8").write(page)
print("index.html built,", len(d["pages"]), "pages")
