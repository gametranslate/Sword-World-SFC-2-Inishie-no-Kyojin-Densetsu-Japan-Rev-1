"""Record only contact sheets already visually inspected, named explicitly by the reviewer."""
from pathlib import Path
import hashlib,json,sys
R=Path(__file__).resolve().parents[1]
p=R/'analysis/v13_reviewed_images.json'
sha=hashlib.sha1((R/'build/SwordWorld2-English.sfc').read_bytes()).hexdigest()
d=json.loads(p.read_text('utf8')) if p.exists() else dict(release_sha1=sha,images={},sha256={},sheets=[])
assert d['release_sha1']==sha
for tag in sys.argv[1:]:
 paths=json.loads((R/f'analysis/v13review_{tag}.json').read_text('utf8'))
 for rel in paths:
  name=Path(rel);route=name.parent.name
  assert route.startswith('v13k_')
  assert json.loads((R/name.parent/'run.json').read_text('utf8'))['sha1']==sha
  group=d['images'].setdefault(route,[])
  if name.stem not in group:group.append(name.stem)
  d['sha256'][rel]=hashlib.sha256((R/rel).read_bytes()).hexdigest()
 if tag not in d['sheets']:d['sheets'].append(tag)
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
print(len(d['images']),'routes;',len(d['sha256']),'reviewed images')
