"""Check wrapped staged English against the authored four voice streams."""
from pathlib import Path
import re,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
import lean,layout
from compile_batch import compile_clauses
batch=sys.argv[1]
folder=ROOT/'batches/pending'
if not (folder/f'{batch}.out.tsv').exists():folder=ROOT/'batches/done'
src=lean.read_tsv(ROOT/f'batches/authored/{batch}.tsv')
out={r['id']:r for r in lean.read_tsv(folder/f'{batch}.out.tsv')}
norm=lambda s:re.sub(r' +',' ',s.replace('[n]',' ')).strip()
count=0
for r in src:
    before=layout.variants(compile_clauses(r['en']))
    after=layout.variants(out[r['id']]['en'])
    assert len(before)==len(after),r['id']
    for a,b in zip(before,after):
        assert norm(a)==norm(b),(r['id'],a,b)
        count+=1
print('PASS:',len(src),'rows,',count,'rendered voices retain exact words and functional controls after wrapping')
