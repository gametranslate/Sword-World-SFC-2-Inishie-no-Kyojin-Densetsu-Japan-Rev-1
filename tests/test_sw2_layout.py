"""Meaningful boundary checks for four-voice line wrapping and FE controls."""
from pathlib import Path
import sys,json,re
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'adapter'),str(ROOT/'tools')]
import lean
from layout import variants
from codec import encode,read_built

cfg=lean.load_cfg(ROOT);T=lean.Text(cfg,ROOT)
assert variants('[c15][c18]A[c16]B[c17]C[c14]!')==['A!','B!','C!','A!']
s='Shared [c15]one long voice[c16]second voice[c17]third voice[c18]fourth voice[c14] ending.'
w=T.layout.wrap(s,45,T)
def words(s):
    return re.sub(r' +',' ',s.replace('[n]',' ')).strip()
for original,wrapped in zip(variants(s),variants(w)):
    assert words(original)==words(wrapped),(original,wrapped)
    assert all(T.width(line)<=45 for line in wrapped.split('[n]'))
assert T.tokens(s)==T.tokens(w)
for s in (
    'Someone is certainly [c15]playing[c16]playing[c17]playing[c18]playing[c14] nasty tricks.',
    'Boatman, [c15][c18]please[c16]come closer[c17]over here[c14]!',
    '[c15]First [c16]Second [c17]Third [c18]Fourth [c14]word.',
    'A [c19:00] very long journey.',
):
    for limit in (45,216):
        w=T.layout.wrap(s,limit,T)
        for original,wrapped in zip(variants(s),variants(w)):
            assert words(original)==words(wrapped),(limit,original,wrapped)
            assert all(T.width(line)<=limit for line in wrapped.split('[n]')),(limit,wrapped)
assert T.layout.wrap(' suffix.[wait]',216,T)==' suffix.[wait]'
g='[c0E:0100][c0E:0200][gED][gEE][gEF]'
assert read_built(encode(g),0)[0]==g
assert sum(T.fw[c] for c in 'Hello')==19
print('PASS: all four voice paths, wrapping, token retention, native gauge encoding, FE advances')
