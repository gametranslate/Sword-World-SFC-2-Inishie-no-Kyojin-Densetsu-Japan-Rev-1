"""Whole-corpus passes 3/4: screening, not a claim of four manual rereads."""
from pathlib import Path
import csv,json,re,sys,unicodedata,hashlib,collections
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'adapter'),str(R/'tools')]
import layout,lean
A=R/'audit/v20'; rr=lean.load_master(R);cfg=lean.load_cfg(R);T=lean.Text(cfg,R)
def norm(s):return unicodedata.normalize('NFKC',s.replace('゛','\u3099').replace('゜','\u309a'))
def plain(s):return T.strip_tokens(s)
records={r['id']:r for r in json.loads((R/'data/records.json').read_text('utf8'))}
patterns={
 'literal_voice':r'\b(?:I ask|may I ask|imperiously|poetic feeling|return upward|invaded people|troubled feelings|enormous story|very great while|vampiric transformation|qualification for knighthood|exchange things|stand talking|exhausts all his prey|appears before you|reporting my return)\b',
 'question_period':r', (?:isn\x27t it|aren\x27t (?:they|there)|did(?:n\x27t)? (?:it|you|they)|don\x27t you|wouldn\x27t you|can\x27t (?:we|you))\.',
 'duplicate_word':r'\b(\w+)\s+\1\b',
 'formal_awkward':r'\b(?:we have no choice|it cannot be helped|we cannot afford|in any event|at this juncture|in order to|with regard to|in the event that)\b',
}
hits=[];voice_ids=[];short=[]
for r in rr:
 if r['status']=='keep':continue
 vs=layout.variants(r['en']);js=layout.variants(r['jp'])
 if len(vs)==4:
  voice_ids.append(r['id']);lens=[len(plain(v).strip()) for v in vs]
  if min(lens)<max(lens)*.48:short.append(dict(id=r['id'],lengths=lens))
 for label,pat in patterns.items():
  found=[(i+1,plain(v)) for i,v in enumerate(vs) if re.search(pat,plain(v),re.I)]
  if found:hits.append(dict(id=r['id'],rule=label,variants=found))
p3=dict(method='Whole-corpus voice/style screening plus manual contextual resolution of flagged rows and companion/story arcs; not a third line-by-line reread.',rows=len(rr),voice_rows=len(voice_ids),voice_ids=voice_ids,short_variants=short,hits=hits)
(A/'pass3_screen.json').write_text(json.dumps(p3,ensure_ascii=False,indent=2),'utf8')
jp=[];placeholder=[];issues=lean.check_rows(rr,T,lean.load_gloss(R))+lean.consistency(rr,cfg)
gloss=lean.read_tsv(R/'data/glossary.tsv');g={norm(x['jp']):x for x in gloss if x.get('kind') in ('term','name','location') and len(norm(x['jp']))>=3}
rx=re.compile('|'.join(re.escape(x) for x in sorted(g,key=len,reverse=True)))
terms=[]
for r in rr:
 e=r['jp'] if r['en']=='=' else r['en'];ex=records.get(r['id'],{}).get('excluded',False)
 if re.search('[\u3040-\u30ff\u3400-\u9fff\uff66-\uff9f]',plain(e)):jp.append(dict(id=r['id'],excluded=ex,status=r['status'],reason=records.get(r['id'],{}).get('exclusion_reason')))
 if '??' in e:placeholder.append(dict(id=r['id'],jp=r['jp'],en=e,record=records.get(r['id'])))
 if r['status']=='keep':continue
 for term in set(rx.findall(norm(r['jp']))):
  target=g[term]['en']
  if not any(v.strip().lower() in e.lower().replace('[n]',' ') for v in target.split('|')):terms.append(dict(id=r['id'],jp=term,expected=target,en=e))
p4=dict(method='Whole-corpus Japanese, placeholder, normalized glossary, control/pixel and duplicate checks with manual adjudication.',rows=len(rr),japanese=jp,active_japanese=sum(not x['excluded'] for x in jp),placeholders=placeholder,issues=issues,normalized_terms=terms)
(A/'pass4_screen.json').write_text(json.dumps(p4,ensure_ascii=False,indent=2),'utf8')
print('pass3',len(voice_ids),'voice rows;',len(short),'short branches;',collections.Counter(x['rule'] for x in hits))
print('pass4',len(jp),'Japanese hits;',p4['active_japanese'],'active;',len(placeholder),'source placeholders;',len(terms),'normalized term candidates;',collections.Counter((x['severity'],x['code']) for x in issues))
print('Short branches',short)
print('Nonroutine voice candidates',[(x['id'],x['rule']) for x in hits if x['rule']!='formal_awkward'])
print('Term candidates',[(x['id'],x['jp'],x['expected']) for x in terms])
