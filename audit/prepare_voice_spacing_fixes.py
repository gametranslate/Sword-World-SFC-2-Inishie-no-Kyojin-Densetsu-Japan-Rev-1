"""One-time, guarded audit: repair identified merged selector boundaries."""
from pathlib import Path
import re,sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
import lean,layout
T=lean.Text(lean.load_cfg(ROOT),ROOT)
rows={r['id']:r for r in lean.load_master(ROOT)}
# Exact old fragments were reviewed against each named source record.
fixes={
'M00A_009': [('these ruins[c15][c18] ahead','these ruins [c15][c18]ahead')],
'M00A_01F': [('First,[c15][c18] let', 'First, [c15][c18]let')],
'M00C_008': [("That's[c15][c18] a", "That's [c15][c18]a")],
'M00C_015': [('Well,[c15][c18] let', 'Well, [c15][c18]let')],
'M00D_000': [('[c14],[c15][c18] there', '[c14], [c15][c18]there')],
'M00D_004': [('[c14],[c15][c18] doesn', '[c14], [c15][c18]doesn')],
'M00D_00B': [('But[c15][c18] I', 'But [c15][c18]I')],
'M00D_00E': [('[c14],[c15][c18] let', '[c14], [c15][c18]let')],
'M00D_012': [('Ah![c15][c18] One', 'Ah! [c15][c18]One')],
'M00D_01B': [('[c14],[c15][c18] there', '[c14], [c15][c18]there')],
'M00D_020': [('But[c15] we', 'But [c15]we')],
'M00D_029': [('[c14],[c15][c18] there', '[c14], [c15][c18]there')],
'M00D_02A': [('one[c15][c18] too', 'one [c15][c18]too')],
'M00D_034': [('went[c15][c18] straight', 'went [c15][c18]straight')],
'M00D_035': [('[c14],[c15][c18] these', '[c14], [c15][c18]these')],
'M00D_038': [('certainly[c15][c18] playing', 'certainly [c15][c18]playing')],
'M00D_039': [('of it,[c15][c18] there', 'of it, [c15][c18]there'),('Could[c15][c18] one','Could [c15][c18]one')],
'M00D_03B': [('Hmm?[c15][c18] I', 'Hmm? [c15][c18]I')],
'M00D_03E': [('follow[c15] us', 'follow [c15]us')],
'M00D_040': [('rescue[c15][c18] you','rescue [c15][c18]you')],
'M00D_041': [('Ha ha![c15][c18] You','Ha ha! [c15][c18]You')],
'M00D_046': [('Hmm?[c15][c18] Something','Hmm? [c15][c18]Something')],
'M00E_01F': [('[c14],[c15][c18] we','[c14], [c15][c18]we')],
'M00F_008': [('that[c15][c18] you', 'that [c15][c18]you')],
'M00F_00A': [('should[c15] be','should [c15]be')],
'M00F_01E': [('So[c15][c18][c17] it','So [c15][c18][c17]it')],
'M00F_022': [('about[c15] us','about [c15]us')],
'M010_00C': [('Then[c15][c18] is','Then [c15][c18]is')],
'M010_00D': [('[c14][c15] me','[c14] [c15]me'),('with[c15][c18] you','with [c15][c18]you')],
'M010_00E': [('Tack,[c15][c18] you','Tack, [c15][c18]you')],
'M010_015': [('Huh?[c15][c18] This','Huh? [c15][c18]This')],
'M010_01F': [("That's[c15] Lucas", "That's [c15]Lucas")],
'M010_021': [('are[c15] innocent','are [c15]innocent')],
'M010_022': [('believe[c15] us','believe [c15]us')],
}
semantic={
'M00C_00C': "[c15][c18]Let's save her[c16][c17]We must help her[c14]![n]Boatman, [c15][c18]get us closer[c16][c17]please take us closer[c14]![wait]",
'M010_024': "So that was it...[n][c15]If we'd[c18]If we had[c16][c17]If we'd[c14] searched the inn[n]more thoroughly...[wait]",
}
audit=[];evidence=[]
for id in sorted(set(fixes)|set(semantic)):
    r=rows[id];old=r['en'];new=old
    for a,b in fixes.get(id,[]):
        assert new.count(a)==1,(id,a)
        new=new.replace(a,b,1)
    if id in semantic:new=semantic[id]
    new=T.wrap(new,r['kind'])
    oldv=layout.variants(old);newv=layout.variants(new)
    for v,(before,after) in enumerate(zip(oldv,newv),1):
        if id not in semantic:
            clean=lambda s:re.sub(r'\s+','',s.replace('[n]',''))
            assert clean(before)==clean(after),(id,v)
        assert T.tokens(before)==T.tokens(after),(id,v,'dynamic/functional controls')
        assert all(T.width(line)<=216 for line in after.split('[n]')),(id,v,'width')
        evidence.append({'id':id,'voice':v,'before':before,'after':after})
    reason='Repair audited selector-space loss; four rendered voices and functional controls verified.'
    if id in semantic:reason+=' ok:tokens repair missing request/punctuation; selector counts intentionally changed.'
    if 'ok:tokens' in r['note']:reason+=' '+r['note']
    audit.append({'id':id,'en_old':old,'en_new':new,'reason':reason})
lean.write_tsv(ROOT/'audit/voice_spacing_fixes.tsv',audit,['id','en_old','en_new','reason'])
(ROOT/'audit/voice_spacing_evidence.json').write_text(json.dumps(evidence,indent=2,ensure_ascii=False),'utf8')
print('Prepared',len(audit),'guarded corrections;',len(evidence),'rendered voice comparisons')
