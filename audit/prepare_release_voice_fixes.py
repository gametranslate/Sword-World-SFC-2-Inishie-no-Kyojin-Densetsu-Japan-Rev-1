"""Named audit from the single English voice pass; generates fixes, never edits master."""
from pathlib import Path
import sys,re,json
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
import lean,layout
T=lean.Text(lean.load_cfg(ROOT),ROOT)
out=lean.read_tsv(ROOT/'audit/voice_fixes.tsv')
existing={r['id'] for r in out}
evidence=[]
explicit={
 'M00A_016': {'There? We told you it was so?':"See? We told you so, didn't we?", 'You see? We told you it was so?':"You see? We told you so, did we not?"},
 'M00B_000': {"That's incredible, [c19:00]?":"Isn't that incredible, [c19:00]?"},
 'M00D_01C': {"It's completely overgrown? Of course we didn't notice it.":"It's completely overgrown. No wonder we didn't notice it."},
 'M00F_016': {'[wait]  here':'[wait] Here'},
 'M011_02B': {"shall we report back to the Smiths' Guild.":"shall we report back to the Smiths' Guild?"},
 'M011_02C': {"shall we report back to the Leatherworkers' Guild.":"shall we report back to the Leatherworkers' Guild?"},
 'M014_007': {'Even so, How':'Even so, how'},
}
def repair(id,v):
    v=v.replace('[n]',' ')
    # Preserve ellipses as discourse pauses and literal source ?? templates.
    v=re.sub(r' +([?!.,;:])(?![.?])',r'\1',v).lstrip()
    v=re.sub(r"\bLet's([^?!\[\].]*)\?",r'Shall we\1?',v)
    if v and v[0].islower():v=v[0].upper()+v[1:]
    for a,b in explicit.get(id,{}).items():v=v.replace(a,b)
    return v
for r in lean.load_master(ROOT):
    if r['kind']!='dialogue' or r['status']!='done' or r['id'] in existing:continue
    old=layout.variants(r['en']);flat=[v.replace('[n]',' ') for v in old]
    new=[repair(r['id'],v) for v in old]
    if new==flat:continue
    parts=[layout.PARTS.split(v) for v in new]
    controls=[[p for p in ps if p.startswith('[')] for ps in parts]
    assert all(c==controls[0] for c in controls),(r['id'],'functional controls differ')
    assert all(len(p)==len(parts[0]) for p in parts),r['id']
    encoded=[]
    for i in range(len(parts[0])):
        seg=[p[i] for p in parts]
        if len(set(seg))==1:encoded.append(seg[0])
        else:
            assert len(seg)==4 and not seg[0].startswith('['),r['id']
            encoded.append(''.join(f'[c{op:02X}]'+s for op,s in zip(range(0x15,0x19),seg))+'[c14]')
    en=layout.wrap(''.join(encoded),216,T)
    actual=[v.replace('[n]',' ') for v in layout.variants(en)]
    assert actual==new,(r['id'],'wrap altered visible text')
    reason='Single English pass: capitalization, stray punctuation spacing, or question phrasing. ok:tokens Voice clauses rebranched; all functional controls shared and preserved. See voice_release_evidence.json.'
    out.append(dict(id=r['id'],en_old=r['en'],en_new=en,reason=reason))
    evidence.append(dict(id=r['id'],before=flat,after=new))
lean.write_tsv(ROOT/'audit/voice_fixes.tsv',out,['id','en_old','en_new','reason'])
(ROOT/'audit/voice_release_evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),'utf8')
print('Queued named voice fixes:',len(out),[r['id'] for r in out])
