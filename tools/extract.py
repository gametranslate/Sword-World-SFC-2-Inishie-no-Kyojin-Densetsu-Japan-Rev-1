"""Re-extract every cataloged source record, without overwriting translations.

This is the safe repeatable extraction entrypoint for the delivered project.
It deliberately does not claim discovery of all remaining graphics/computed callers.
"""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
import lean
from recon import R
from codec import read_built
from roundtrip import tokens
rows=[]
for r in json.loads((ROOT/'data/records.json').read_text('utf8')):
    if r.get('excluded'):
        text=r['jp']
    else:
        nodes=r.get('nodes') or tokens(r['offset'],r['end'])
        assert b''.join(bytes.fromhex(n['bytes']) for n in nodes)==R[r['offset']:r['end']],r['id']
        text,end=read_built(R,r['offset'],r['encoding']=='sjis')
        assert end==r['end'] and text==r['jp'],(r['id'],text,r['jp'])
    rows.append(dict(id=r['id'],scene=r['scene'],speaker=r['speaker'],kind=r['kind'],jp=text))
lean.write_tsv(ROOT/'build/extracted_source.tsv',rows,['id','scene','speaker','kind','jp'])
print('Extracted',len(rows),'catalog source records; master unchanged')
