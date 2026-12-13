"""Plan the same regression coverage for c13; does not mark images reviewed."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1]
p=json.loads((R/'analysis/v09_c12_review_plan.json').read_text())
def tag(s):return s.replace('v09_c12_recheck_','v09_c13_extra_').replace('v09_c12_','v09_c13_')
p['groups']={k:[tag(t) for t in v] for k,v in p['groups'].items()}
p['images']={tag(k):v for k,v in p['images'].items()}
for k in ['hud_prefix','ui_prefix','extra_prefix']:p[k]=tag(p[k])
p['extra_routes']={k:tag(v) for k,v in p['extra_routes'].items()}
p['excluded_runs']['v09_c12_*']='Superseded ROM: signed-field padding read the wrong stack byte. All final routes rerun on c13.'
p['release_sha1']=hashlib.sha1((R/'build/SwordWorld2-English.sfc').read_bytes()).hexdigest()
dest=R/'analysis/v09_c13_review_plan.json'
assert not dest.exists()
dest.write_text(json.dumps(p,indent=2),'utf8')
print(len(p['images']),'routes planned',sum(map(len,p['images'].values())),'images')
