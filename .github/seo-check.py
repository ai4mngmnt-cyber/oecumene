from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.title=''; self.in_title=False; self.desc=[]; self.canon=[]; self.alt={}; self.lang=None
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='html': self.lang=a.get('lang')
        if tag=='title': self.in_title=True
        if tag=='meta' and a.get('name')=='description': self.desc.append(a.get('content',''))
        if tag=='link' and a.get('rel')=='canonical': self.canon.append(a.get('href'))
        if tag=='link' and a.get('rel')=='alternate' and a.get('hreflang'): self.alt[a['hreflang']]=a.get('href')
    def handle_endtag(self, tag):
        if tag=='title': self.in_title=False
    def handle_data(self, data):
        if self.in_title: self.title+=data
root=Path('_site'); ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
urls=[x.text for x in ET.parse(root/'sitemap.xml').findall('s:url/s:loc',ns)]
errors=[]; pages={}; titles=set(); descs=set()
def check(ok,msg):
    if not ok: errors.append(msg); print('FAIL',msg,flush=True)
check(len(urls)==len(set(urls))==65,'Sitemap count/uniqueness')
for i,u in enumerate(urls,1):
    path=urlsplit(u).path; f=root/(path.lstrip('/')+('index.html' if path.endswith('/') else ''))
    print(f'[{i}/{len(urls)}] {u}',flush=True)
    if not f.is_file(): check(False,f'Missing {f}'); continue
    p=Page(); p.feed(f.read_text(encoding='utf-8')); pages[u]=p
    t=p.title.strip(); d=p.desc[0].strip() if len(p.desc)==1 else ''
    check(bool(t) and t not in titles,f'Title {u}'); titles.add(t)
    check(bool(d) and d not in descs,f'Description {u}'); descs.add(d)
    check(p.canon==[u],f'Canonical {u}: {p.canon}')
    check(p.lang==('en' if path.startswith('/en/') else 'ru'),f'Language {u}: {p.lang}')
for u,p in pages.items():
    if p.alt:
        check(set(p.alt)=={'ru','en'} and p.alt.get(p.lang)==u,f'Hreflang self {u}')
        for lang,v in p.alt.items():
            check(v in pages and pages[v].lang==lang and pages[v].alt==p.alt,f'Hreflang reciprocal {u} -> {v}')
check(sum(bool(p.alt) for p in pages.values())==40,'Expected 40 paired pages')
print(f'COMPLETE: {len(pages)} pages; {len(errors)} errors',flush=True)
raise SystemExit(bool(errors))
