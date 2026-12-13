"""Targeted user-requested dialogue reflow; changes are applied via lean."""
from pathlib import Path
import sys,re,json
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'tools'),str(R/'adapter')]
import lean
cfg=lean.load_cfg(R);T=lean.Text(cfg,R)
rows=lean.load_master(R);fixes=[];checked=[]
for row in rows:
    s=row['en'];new=s
    if row['id']=='U00D149':
        new=" added [c06:E91B000240] Gamel[n]to the party's funds."
    elif row['kind']=='dialogue' and row['status']=='done':
        # Retain page/voice/speaker/control boundaries, deliberate blank lines,
        # and paragraph breaks after complete sentences. Reflow only plain
        # within-sentence soft breaks. The voice-aware wrapper owns new breaks.
        new=re.sub(r'(?<=[A-Za-z0-9,])\[n\](?=[A-Za-z0-9])',' ',s)
        new=T.layout.wrap(new,216,T)
        widths=[T.width(line) for page in T.pages(new) for line in page]
        assert max(widths,default=0)<=216,(row['id'],widths)
        assert T.tokens(new)==T.tokens(s),row['id']
        for a,b in zip(T.layout.variants(s),T.layout.variants(new)):
            assert re.sub(r'\s+',' ',a.replace('[n]',' '))==re.sub(r'\s+',' ',b.replace('[n]',' '))
        checked.append(dict(id=row['id'],max_px=max(widths,default=0),changed=new!=s))
    if new != s:
        fixes.append(dict(id=row['id'],en_old=s,en_new=new,reason='User v13: measured dialogue reflow; control/paragraph boundaries retained.'))
lean.write_tsv(R/'audit/field_v13_text.tsv',fixes,['id','en_old','en_new','reason'])
(R/'reports/field_v13_wrap.json').write_text(json.dumps(dict(dialogue_rows=len(checked),changed=len(fixes),max_px=216,rows=checked),indent=2),'utf8')
print(f'Audited {len(checked)} dialogue rows; {len(fixes)} targeted changes in audit/field_v13_text.tsv')
