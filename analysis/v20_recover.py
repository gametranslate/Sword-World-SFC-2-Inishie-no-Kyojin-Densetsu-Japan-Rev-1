"""Recover an interrupted audit through guarded Lean apply input."""
from pathlib import Path
import sys,re,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'tools'))
import lean
baseline=lean.read_tsv(R/'analysis/v20_baseline/data/master.tsv')
current=lean.load_master(R);by={r['id']:r for r in current}
fixes=lean.read_tsv(R/'audit/v20/fixes.tsv');out=[]
for f in fixes:
    r=by[f['id']]
    assert r['en'] in (f['en_old'],f['en_new']),(f['id'],'unexpected current text')
    out.append(dict(f,en_old=r['en']))
assert len(out)==101
lean.write_tsv(R/'audit/v20/recovery.tsv',out,['id','en_new','reason','en_old'])
g=lean.read_tsv(R/'analysis/v20_baseline/data/glossary.tsv')
changes={'Ring of Magic Ward':'Magic Ward Ring','Ring of Fire Ward':'Fire Ward Ring'}
seen=[]
for x in g:
    if x['en'] in changes:seen.append(x['en']);x['en']=changes[x['en']]
assert sorted(seen)==sorted(changes)
g.extend([
    dict(jp='シア村',en='Shia Village',kind='location',note='v20 consistent with map label; Shia in dialogue.'),
    dict(jp='王国の終り',en="Kingdom's End",kind='term',note='v20 painting title matches shop choice.'),
    dict(jp='新王国暦',en='New Kingdom Calendar',kind='term',note='v20 calendar label consistency.')])
assert len({x['jp'] for x in g})==len(g)
lean.write_tsv(R/'data/glossary.tsv',g,['jp','en','kind','note'])
print('Recovery ready: 101 guarded rows; glossary restored to plain TSV with five intended changes.')
