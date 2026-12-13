"""Record only explicitly supplied, already visually inspected sheets/images."""
from pathlib import Path
import hashlib,json,sys
R=Path(__file__).resolve().parents[1]
SHA='6e8889cbd0f1a7fafd501aaf1ec072eb5155adc2'
target=R/'analysis/v11_reviewed_images.json'
d=json.loads(target.read_text('utf8')) if target.exists() else dict(release_sha1=SHA,images={},sha256={})
assert d['release_sha1']==SHA
for arg in sys.argv[1:]:
    if arg.endswith('.png'):paths=[arg]
    else:paths=json.loads((R/'analysis/v11f_review'/f'{arg}.json').read_text('utf8'))
    for rel in paths:
        p=R/rel;tag=p.parent.name;name=p.stem
        assert tag.startswith('v11f_')
        digest=hashlib.sha256(p.read_bytes()).hexdigest()
        if rel in d['sha256']:assert d['sha256'][rel]==digest,rel
        d['sha256'][rel]=digest
        names=d['images'].setdefault(tag,[])
        if name not in names:names.append(name)
target.write_text(json.dumps(d,indent=2),'utf8')
print(len(d['images']),'routes;',sum(len(n) for n in d['images'].values()),'reviewed images')
