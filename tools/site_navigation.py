"""Shared site header, navigation and selected section."""
from argparse import ArgumentParser
from html import escape
from pathlib import Path
import re

LINKS = (
    ("About Me", "/"),
    ("Publications", "/publications.html"),
    ("Teachings", "/teachings.html"),
    ("Readings", "/readings.html"),
    ("Tools and Resources", "/resources.html"),
    ("Signal Insights Lab", "/signal-insights-lab.html"),
    ("Blog", "/blog/"),
)
START, END = "<!-- site-menu:start -->", "<!-- site-menu:end -->"

MASTHEAD_START = "<!-- site-masthead:start -->"
MASTHEAD_END = "<!-- site-masthead:end -->"

def render_masthead():
    return (MASTHEAD_START + '\n'
        '<header class="site-masthead">\n'
        '  <div class="site-masthead__name">Dr. Asanka P. Sayakkara</div>\n'
        '  <div class="site-masthead__credentials">PhD (UCD, Dublin), B.Sc. (Hons) (Colombo), SMIEEE</div>\n'
        '</header>\n' + MASTHEAD_END)

def render_menu(section, page=True):
    links = []
    for label, href in LINKS:
        attr = ''
        if section == href:
            attr = ' class="is-current" aria-current="' + ('page' if page else 'location') + '"'
        links.append(f'  <a href="{escape(href, quote=True)}"{attr}>{escape(label)}</a>')
    return START+'\n<nav class="site-nav" aria-label="Main navigation">\n'+'\n'.join(links)+'\n</nav>\n'+END

def sync(root):
    for p in sorted(root.rglob("*.html")):
        if any(k.startswith(".") for k in p.relative_to(root).parts):
            continue
        s = p.read_text(encoding="utf-8")
        if START not in s:
            continue
        parts = p.relative_to(root).parts
        if parts[0] == 'blog':
            section, exact = '/blog/', parts == ("blog", "index.html")
        elif parts[0].startswith('lab-research-'):
            section, exact = '/signal-insights-lab.html', False
        else:
            section = "/" if parts[0] in {"index.html","template.html"} else "/" + parts[0]
            exact = True
        result, count = re.subn(re.escape(START)+r'.*?'+re.escape(END),lambda _:render_menu(section, exact),s,flags=re.S)
        if count != 1:
            raise ValueError(f"{p} has {count} navigation blocks")
        if MASTHEAD_START in result:
            result, head_count = re.subn(
                re.escape(MASTHEAD_START)+r'.*?'+re.escape(MASTHEAD_END),
                lambda _:render_masthead(), result, flags=re.S)
            if head_count != 1:
                raise ValueError(f"{p} has {head_count} header blocks")
        if result != s:
            p.write_text(result,encoding="utf-8")

if __name__ == "__main__":
    ap = ArgumentParser(description="Refresh the shared menu on existing HTML pages.")
    ap.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    sync(ap.parse_args().root)
