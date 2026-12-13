"""Compile reviewed English clause variants to SW2 selectors, with evidence.

Authoring format: id TAB English TAB optional note. {{a|b|c}} selects
casual/elderly, feminine, polite; four alternatives select 1,2,4,8.
Functional controls must match the source. Waits and insertions stay shared.
This is translation staging, never an automatic translation of the source.
"""
from pathlib import Path
import sys,re,json,collections
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
import lean,layout

def compile_clauses(s):
    def clause(m):
        p=m[1].split('|')
        assert len(p) in (3,4),p
        assert not any('[' in x for x in p),'Keep functional controls shared'
        heads=['[c15][c18]','[c16]','[c17]'] if len(p)==3 else ['[c15]','[c16]','[c17]','[c18]']
        return ''.join(a+b for a,b in zip(heads,p))+'[c14]'
    return re.sub(r'\{\{([^{}]*)\}\}',clause,s)

def main(batch):
    source={r['id']:r for r in lean.read_tsv(ROOT/f'batches/pending/{batch}.tsv')}
    staged=lean.read_tsv(ROOT/f'batches/authored/{batch}.tsv')
    cfg=lean.load_cfg(ROOT);T=lean.Text(cfg,ROOT);out=[];evidence=[]
    seen=set()
    for r in staged:
        id=r['id'];assert id not in seen,id;seen.add(id)
        src=source[id];assert not src['ctx'] and not src['dup_of'],id
        en=compile_clauses(r['en']);assert not re.search('[{}]',en),id
        functional=lambda s:T.tokens(layout.VOICE.sub('',s))
        assert functional(en)==functional(src['jp']),(id,'functional controls',functional(src['jp']),functional(en))
        variants=layout.variants(en)
        for v in variants:
            assert functional(v)==functional(en),(id,'hidden functional control')
        note=r.get('note','')
        if T.tokens(en)!=T.tokens(src['jp']):
            note+=' ok:tokens English clauses rebranched; functional controls retained and shared across all four voices. See batch voice evidence.'
        out.append({'id':id,'en':en,'note':note.strip()})
        evidence.append({'id':id,'source':src['jp'],'english_voices':variants,'functional_controls':dict(functional(en))})
    lean.write_tsv(ROOT/f'batches/pending/{batch}.out.tsv',out,['id','en','note'])
    (ROOT/f'audit/{batch}_voice_evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),'utf8')
    print('Compiled',len(out),'reviewed translations')

if __name__=='__main__':main(sys.argv[1])
