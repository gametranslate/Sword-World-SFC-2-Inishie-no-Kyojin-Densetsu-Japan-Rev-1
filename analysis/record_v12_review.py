"""Record ONLY the named sheets that the reviewer has actually inspected."""
from pathlib import Path
import hashlib,json,sys
R=Path(__file__).resolve().parents[1]
prefix=sys.argv[1];tags=sys.argv[2:]
assert tags
path=R/'analysis/v12_reviewed_images.json'
sha=hashlib.sha1((R/'build/SwordWorld2-English.sfc').read_bytes()).hexdigest()
ledger=json.loads(path.read_text('utf8')) if path.exists() else {}
if ledger.get('release_sha1')!=sha:
    if ledger:
        backup=path.with_name('v12_reviewed_images_'+ledger['release_sha1'][:10]+'.json')
        assert not backup.exists() or backup.read_bytes()==path.read_bytes()
        backup.write_bytes(path.read_bytes())
    ledger=dict(release_sha1=sha,images={},sha256={})
for tag in tags:
    folder=R/f'analysis/{prefix}_{tag}'
    assert json.loads((folder/'run.json').read_text('utf8'))['sha1']==sha
    images=json.loads((R/f'analysis/{prefix}_selected/{tag}.json').read_text('utf8'))
    ledger['images'][prefix+'_'+tag]=[Path(p).stem for p in images]
    for rel in images:ledger['sha256'][rel]=hashlib.sha256((R/rel).read_bytes()).hexdigest()
path.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),'utf8')
print('Recorded reviewed sheets: '+', '.join(tags))
