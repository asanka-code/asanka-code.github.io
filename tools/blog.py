#!/usr/bin/env python3
"""Add a dated HTML post to the static asayakkara.org blog."""
import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re
from xml.etree.ElementTree import Element, SubElement, tostring

BLOG = Path(__file__).resolve().parents[1] / "blog"
HOST = "https://asayakkara.org"
FEED = BLOG / "posts.json"
LINKS = [("About Me","/"),("Publications","/publications.html"),("Teachings","/teachings.html"),("Readings","/readings.html"),("Tools and Resources","/resources.html"),("Signal Insights Lab","/signal-insights-lab.html"),("Blog","/blog/")]

def frame(title, content, canonical, math=False):
    nav = "".join('<a href="' + url + '"' + (' class="current" aria-current="page"' if label == 'Blog' else '') + '>' + label + '</a>' for label, url in LINKS)
    scripts = '<script defer src="/blog/assets/math-config.js"></script><script defer src="/blog/assets/mathjax/es5/tex-chtml-full.js"></script>' if math else ''
    policy = "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; base-uri 'none'; form-action 'none'; frame-src 'none'"
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="{policy}"><link rel="canonical" href="{HOST}{canonical}"><link rel="stylesheet" href="/blog/assets/recolog.css">{scripts}<title>{escape(title)} | Asanka Sayakkara</title></head>
<body><header><div class="brand">Dr. Asanka P. Sayakkara</div><div class="degree">PhD (UCD, Dublin), B.Sc. (Hons) (Colombo), SMIEEE</div></header>
<div class="layout"><nav class="nav" aria-label="Site">{nav}</nav><main>{content}</main></div><footer>© Asanka Sayakkara</footer></body></html>
'''

def records():
    return json.loads(FEED.read_text(encoding="utf-8"))

def ordered(posts):
    return sorted(posts, key=lambda p:(p["date"],p["path"]), reverse=True)

def post_link(p):
    return f'<a href="{escape(p["path"], quote=True)}">{escape(p["title"])}</a>'

def rebuild():
    posts = ordered(records())
    years = {}
    for p in posts:
        years.setdefault(p["date"][:4], []).append(p)
    jump = "".join(f'<a href="#y{y}">{y}</a>' for y in years)
    sections=[]
    for y, group in years.items():
        lines = "".join(f'<li><time datetime="{p["date"]}">{p["date"][5:]}</time>{post_link(p)}</li>' for p in group)
        sections.append(f'<section id="y{y}"><h3>{y} <small>{len(group)} {"post" if len(group)==1 else "posts"}</small></h3><ul class="posts">{lines}</ul></section>')
    recent = "".join(f'<li><time datetime="{p["date"]}">{date.fromisoformat(p["date"]).strftime("%d %b %Y").lstrip("0")}</time>{post_link(p)}</li>' for p in posts[:6])
    intro = '<h1>Blog</h1><p class="subtitle">fetch( ); decode( ); execute( );</p><p>Notes on computing, research, and the things I learn along the way.</p>'
    content=(intro + f'<section><h2>Recent posts</h2><ul class="recent posts">{recent}</ul></section>'
        + f'<section><h2>Browse by year</h2><nav class="years" aria-label="Browse by year">{jump}</nav>{"".join(sections)}</section>'
        + '<p class="crumb"><a href="https://recolog.blogspot.com/">Original Recolog on Blogspot</a> (older comments and pages).</p>')
    (BLOG / "index.html").write_text(frame("Blog", content, "/blog/"), encoding="utf-8")
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    val = Element("urlset", xmlns=ns)
    for path in ["/blog/"] + [p["path"] for p in posts]:
        SubElement(SubElement(val,"url"),"loc").text = HOST+path
    (BLOG/"sitemap.xml").write_bytes(tostring(val,encoding="utf-8",xml_declaration=True))

def add(args):
    day = date.fromisoformat(args.date)
    title = args.title.strip()
    if not title: raise SystemExit("Supply a post title.")
    slug = args.slug or re.sub(r"[^a-z0-9]+","-",title.lower()).strip("-")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",slug):
        raise SystemExit("Use lowercase letters, numbers and hyphens for the slug.")
    path = f"/blog/{day:%Y/%m}/{slug}.html"
    target = BLOG / path.removeprefix("/blog/")
    posts = records()
    if target.exists() or any(p["path"]==path for p in posts):
        raise SystemExit(f"Already exists: {path}")
    body = args.body.read_text(encoding="utf-8")
    time = day.strftime("%d %B %Y").lstrip("0")
    top = f'<p class="crumb"><a href="/blog/">Blog</a> / <a href="/blog/#y{day:%Y}">{day:%Y}</a></p>'
    content = f'{top}<article><h1>{escape(title)}</h1><p class="date"><time datetime="{day}">{time}</time></p><div class="entry">{body}</div></article>'
    page = frame(title,content,path,args.math)
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text(page,encoding="utf-8")
    posts.append(dict(date=str(day),title=title,path=path))
    FEED.write_text(json.dumps(ordered(posts),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    rebuild()
    print(path)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="command",required=True)
    a=sub.add_parser("add",help="Create a post from an HTML body and refresh the blog index.")
    a.add_argument("--title",required=True)
    a.add_argument("--date",required=True,help="YYYY-MM-DD as it should appear on the blog")
    a.add_argument("--body",required=True,type=Path,help="File containing the trusted HTML body; do not include html/head/body tags.")
    a.add_argument("--slug",help="Optional fixed lowercase permalink slug")
    a.add_argument("--math",action="store_true",help="Load the local equation renderer")
    sub.add_parser("rebuild",help="Rebuild index and sitemap from blog/posts.json.")
    args=ap.parse_args()
    add(args) if args.command=="add" else rebuild()
if __name__=="__main__":
    main()
