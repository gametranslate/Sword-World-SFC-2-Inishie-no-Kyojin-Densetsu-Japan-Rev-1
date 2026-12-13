"""Named glossary audit after English voice review. Run once before apply."""
from pathlib import Path
import sys,re
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
import lean,layout
T=lean.Text(lean.load_cfg(ROOT),ROOT)
gl=lean.read_tsv(ROOT/'data/glossary.tsv')
for r in gl:
    if r['en']=='Wicked Earth':r['en']='Tainted Earth';r['note']='Release glossary audit: same item name in inventory and vampire quest.'
    if r['en']=='Deldenga':r['note']='Only the false elder M089_002 uses this source spelling. Preserve the variant; the true village is Denderga. Intentional clue versus source typo is uncertain.'
for jp,en,kind in [('始源の巨人','Primordial Giant','lore'),('ルーファス','Rufus','name')]:
    if not any(r['jp']==jp for r in gl):gl.append(dict(jp=jp,en=en,kind=kind,note='Named release glossary audit; established English retained.'))
lean.write_tsv(ROOT/'data/glossary.tsv',gl,['jp','en','kind','note'])
out=[]
for r in lean.load_master(ROOT):
    en=r['en'];new=en.replace('Wicked Earth','Tainted Earth').replace('tainted soil','tainted earth')
    if new!=en:
        if r['kind']=='dialogue':new=layout.wrap(new.replace('[n]',' '),216,T)
        out.append(dict(id=r['id'],en_old=en,en_new=new,reason='Canonical Tainted Earth for inventory and vampire quest. '+r['note']))
lean.write_tsv(ROOT/'audit/glossary_release.tsv',out,['id','en_old','en_new','reason'])
print('Named glossary fixes',len(out),[r['id'] for r in out])
with (ROOT/'DECISIONS.md').open('a',encoding='utf8') as f:
    f.write('\n- 2026-11-09: Release glossary audit unifies Wicked Earth / tainted soil as Tainted Earth; adds Primordial Giant and Rufus. Deldenga is retained only for the false elder, matching his distinct source spelling; no global renaming.\n')
