from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit,unquote
import xml.etree.ElementTree as ET
from collections import deque
root=Path('_site').resolve()
urls={x.text for x in ET.parse(root/'sitemap.xml').findall('{*}url/{*}loc')}
class Links(HTMLParser):
 def __init__(self): super().__init__(); self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='a' and a.get('href'): self.links.append(a['href'])
def target(path):
 p=(root/unquote(path).lstrip('/')).resolve()
 if not p.is_relative_to(root): return None
 return p/'index.html' if p.is_dir() or path.endswith('/') else p
errors=[]; graph={u:set() for u in urls}
for i,u in enumerate(sorted(urls),1):
 print(f'[{i}/{len(urls)}] {u}',flush=True)
 f=target(urlsplit(u).path)
 if not f or not f.is_file(): errors.append(f'Missing page {u}'); continue
 p=Links(); p.feed(f.read_text(encoding='utf-8'))
 for href in p.links:
  v=urlsplit(urljoin(u,href))
  if v.scheme not in ('http','https'): continue
  if v.hostname=='github.com' and '/ai4mngmnt-cyber/oecumene/blob/' in v.path and u=='https://oecumene.space/': errors.append(f'GitHub source link {u}: {href}')
  if v.hostname not in ('oecumene.space','www.oecumene.space'): continue
  t=target(v.path)
  if not t or not t.is_file(): errors.append(f'Broken {u}: {href}'); continue
  canonical='https://oecumene.space/'+t.relative_to(root).as_posix()
  if canonical.endswith('/index.html'): canonical=canonical[:-10]
  if canonical in urls: graph[u].add(canonical)
seen=set(); q=deque(['https://oecumene.space/'])
while q:
 u=q.popleft()
 if u in seen: continue
 seen.add(u); q.extend(graph.get(u,()))
for u in sorted(urls-seen): errors.append(f'Unreachable {u}')
for e in sorted(set(errors)): print('FAIL',e,flush=True)
print(f'COMPLETE: {len(urls)} pages; {len(urls & seen)} reachable; {len(set(errors))} errors',flush=True)
raise SystemExit(bool(errors))
