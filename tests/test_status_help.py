"""Check the independent geometry/encoding contracts of Status and Help."""
from pathlib import Path
import csv,re,sys
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'tools'),str(R/'adapter')]
from dis65816 import a2o
from codec import encode,read_built
from ui_icons import ICON_BYTES,glyphs
rom=(R/'build/SwordWorld2-English.sfc').read_bytes()
widths=(R/'adapter/assets/fe_widths.bin').read_bytes()
font=(R/'adapter/assets/fe_white_shadow.bin').read_bytes()
assert len(widths)==128 and sum(widths[ord(c)] for c in 'Hello')==19
for token,raw in ICON_BYTES.items():
    assert encode(token)==raw+b'\x0f'
    assert read_built(encode('A'+token+'Z'),0)[0]=='A'+token+'Z'
for code,g in glyphs().items():
    assert widths[code]==g['advance']
    for y,row in enumerate(g['rows']):
        for x,p in enumerate(row):
            assert p in '023'
            assert (font[32*code+2*y]>>(7-x))&1 == (p=='2')
            assert (font[32*code+2*y+1]>>(7-x))&1 == (p=='3')
assert widths[28]+widths[29]==widths[30]+widths[31]==9
rows={r['id']:r for r in csv.DictReader((R/'data/master.tsv').open(encoding='utf8'),delimiter='\t')}
for a in (0x82B32B,0x82B6AD,0x82B8C3):assert rom[a2o(a)]==3
for a,h in [(0x82B337,18),(0x82B6B9,14),(0x82B8CF,14)]:
    assert rom[a2o(a):a2o(a)+4]==bytes([1,9,21,h])
for base,n in [(0x82B2F7,16),(0x82B697,6),(0x82B889,18)]:
    table=rom[a2o(base)+2:a2o(base)+2+n*3]
    for i in range(n):
        flag,x,y=table[3*i:3*i+3]
        if not flag&0x10:assert x in (2,11,15) and 10<=y<=24
for id in ('U01333B','U0136BD','U0138D3'):
    assert rows[id]['en'].endswith('[c00:000302120601000000][c01:00][c02][c08:01011508]')
    assert '[c0E:0100]' not in rows[id]['en']
for row in rows.values():
    if row['id'][0]=='G' and 0x1340B<=int(row['id'][1:],16)<=0x13BD9:
        lines=row['en'].split('[n]')
        assert len(lines)<=3,row['id']
        for line in lines:
            size=sum(widths[ord(c)] for c in re.sub(r'\[[^]]*\]','',line))+9*line.count('[icon:')
            assert size<=144,(row['id'],size)
for kind,id in [('physical','G01360B'),('mental','G013635')]:
    assert '[icon:'+kind+']' in rows[id]['en']
    assert '[icon:'+kind+']' in rows['U01405E']['en']
assert '[icon:' not in rows['U01333B']['en']
# The left measured field begins at x56: do not erase a label's final tile.
labels=rows['U01405E']['en'].split('[c00:',1)[0].split('[n]')
assert all(sum(widths[ord(c)] for c in label)<=48 for label in labels),labels
assert 'Bonus Dmg' in labels and 'Dmg Reduc.' in labels
assert 56+4+24==32+4+48==84 < 11*8
assert 136+16+widths[ord('/')]+8 == 144+5+16 == 112+5+48 == 165
assert 165+3<=21*8 # three clear pixels before page arrow
print('PASS: shared resistance icons, FE advances, Help cursor/header margins, three-line descriptions and Status numeric insets')
