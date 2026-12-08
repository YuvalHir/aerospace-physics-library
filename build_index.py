#!/usr/bin/env python3
"""Builds index.html from pages.json. Run after adding a page."""
import json, html, re
from collections import OrderedDict
d = json.load(open("pages.json", encoding="utf-8"))
tree = OrderedDict()
for p in d["pages"]:
    course = p["file"].rsplit("/", 1)[0]
    sem = course.split("/")[0]
    tree.setdefault(sem, OrderedDict()).setdefault(course, []).append(p)
def text_of(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    return html.escape(" ".join(html.unescape(t).split())[:4000].lower())
out = []
for sem, courses in sorted(tree.items(), reverse=True):
    out.append(f'<section class="sem"><h2>{html.escape(d["semesters"].get(sem, sem))}</h2>')
    for course, pages in courses.items():
        out.append(f'<div class="course"><h3>{html.escape(d["courses"].get(course, course))}</h3><ul>')
        for p in sorted(pages, key=lambda x: x["file"]):
            out.append(f'<li data-t="{html.escape(p["title"].lower())} {text_of(p["file"])}"><a href="{html.escape(p["file"])}"><span class="k">{html.escape(p.get("kind",""))}</span><span class="n">{html.escape(p["title"])}</span></a></li>')
        out.append("</ul></div>")
    out.append("</section>")
page = """<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ספריית לימוד</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Heebo,Arial,sans-serif;background:#f6f7f9;color:#14181f}
header{padding:28px 18px 8px;max-width:760px;margin:auto}h1{margin:0 0 4px;font-size:26px}p.s{margin:0;color:#5b6573}
main{max-width:760px;margin:auto;padding:12px 18px 60px}
input{width:100%;margin:14px 0 6px;padding:13px 14px;font-size:16px;border:1px solid #d5dae1;border-radius:12px;background:#fff}
h2{font-size:14px;color:#2563eb;letter-spacing:.04em;margin:26px 0 8px}
.course{background:#fff;border:1px solid #e4e8ee;border-radius:16px;padding:14px 16px;margin-bottom:12px}
h3{margin:0 0 8px;font-size:18px}ul{list-style:none;margin:0;padding:0}
li a{display:flex;gap:10px;align-items:center;padding:12px 4px;border-top:1px solid #eef0f4;text-decoration:none;color:inherit}
li:first-child a{border-top:0}.k{font-size:12px;background:#e8efff;color:#2563eb;border-radius:999px;padding:3px 9px}.n{font-weight:600}
</style></head><body>
<header><h1>ספריית לימוד</h1><p class="s">תרגולים וסיכומים אינטראקטיביים, לפי סמסטר וקורס</p></header>
<main><input id="q" type="search" placeholder="חיפוש"><div id="list">""" + "".join(out) + """</div></main>
<script>
document.getElementById('q').addEventListener('input',e=>{const v=e.target.value.trim().toLowerCase();
document.querySelectorAll('li').forEach(li=>li.style.display=li.dataset.t.includes(v)?'':'none');
document.querySelectorAll('.course').forEach(c=>c.style.display=[...c.querySelectorAll('li')].some(l=>l.style.display!=='none')?'':'none');
document.querySelectorAll('.sem').forEach(s=>s.style.display=[...s.querySelectorAll('.course')].some(c=>c.style.display!=='none')?'':'none');});
</script></body></html>"""
open("index.html", "w", encoding="utf-8").write(page)
print("index.html built,", len(d["pages"]), "pages")
