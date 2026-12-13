"""Report selector boundaries that join Latin words or punctuation to words."""
from pathlib import Path
import sys,re,zipfile
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
import lean,layout

z=zipfile.ZipFile(ROOT/'RPG_Translation_Standard_v2_Lean.zip')
for p in ('AGENTS.md','docs/TECH_GUIDE.md','docs/HANDOFF_SPEC.md'):
        matches=[n for n in z.namelist() if n.endswith(p)]
        print('LEAN',p,any(z.read(n)==(ROOT/p).read_bytes() for n in matches))

for r in lean.load_master(ROOT):
    if r['status']!='done' or not layout.VOICE.search(r['en']):continue
    bad=[]
    for v in (1,2,4,8):
        mask=15;adj=False;out='';cross=False
        for p in layout.PARTS.split(r['en']):
            if not p:continue
            if layout.VOICE.fullmatch(p):mask,adj=layout.select(p,mask,adj);cross=True
            else:
                if mask&v:
                    if cross and re.search(r'[A-Za-z0-9,;:.!?]$',out) and re.match(r'[A-Za-z0-9]',p):bad.append(v)
                    out+=p;cross=False
                adj=False
    if bad:print(r['id'],bad,'JP',r['jp'],'EN',r['en'],sep='\t')
