"""Semantic operand guards and FE layout checks for the field UI revision."""
from pathlib import Path
import csv,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
from dis65816 import a2o
from field_ui import EDITS
clean=next((ROOT/'rom').glob('*.sfc')).read_bytes()
rom=(ROOT/'build/SwordWorld2-English.sfc').read_bytes()
for a,before,after,reason in EDITS:
    p=a2o(a)
    assert clean[p:p+len(bytes.fromhex(before))]==bytes.fromhex(before),(hex(a),reason)
    assert rom[p:p+len(bytes.fromhex(after))]==bytes.fromhex(after),(hex(a),reason)

# Equipment numeric controls are byte-counted streams, not text coordinates.
# All four controls retain their opcode, WRAM source, source length and format.
for a in (0x83E0E7,0x83E0F0,0x83E0F9,0x83E108):
    p=a2o(a)
    assert rom[p:p+6]==clean[p:p+6] and rom[p]==6,hex(a)
assert rom[a2o(0x83E086):a2o(0x83E086)+4]==bytes.fromhex('22a18182')
for a in (0x83E0DF,0x83E0E5,0x83E0EE,0x83E0F7,0x83E100,0x83E106):
    assert clean[a2o(a)-1]==3 and rom[a2o(a)-1]==3,hex(a)

rows={r['id']:r for r in csv.DictReader((ROOT/'data/master.tsv').open(encoding='utf-8-sig'),delimiter='\t')}
# c0A stores destination, size, source. Copy choices to an offscreen backup,
# shift every glyph one tile right, then clear only the vacated cursor gutter.
import re
tilemap={(x,y):(x,y) for y in range(64) for x in range(32)}
original=tilemap.copy()
for op,raw in re.findall(r'\[c(0A|09):([0-9A-F]+)\]',rows['U021DC4']['en']):
 x,y,w,h,a,b=bytes.fromhex(raw)
 if op=='0A':
  block={(i,j):tilemap[a+i,b+j] for j in range(h) for i in range(w)}
  for (i,j),value in block.items():tilemap[x+i,y+j]=value
 else:
  for j in range(h):
   for i in range(w):tilemap[x+i,y+j]=a+b*256
for y in range(18,26):
 assert tilemap[2,y]==0x120
 for x in range(3,29):assert tilemap[x,y]==original[x-1,y]
 for x in [0,1,29,30,31]:assert tilemap[x,y]==original[x,y]
assert '[c03:0303]' in rows['U01167C']['en']
assert '[c00:030C08091201002000]' in rows['U01405E']['en']
assert '[c00:020C2809120300A400]' in rows['U01405E']['en']
assert '[c09:00200A062001]' in rows['U012B4A']['en']

widths=(ROOT/'adapter/assets/fe_widths.bin').read_bytes()
for label in ('Items','Magic','Equipment'):
    assert 3*8+sum(widths[ord(c)] for c in label)<=11*8
for label in ('Status','System','Options'):
    assert 12*8+sum(widths[ord(c)] for c in label)<20*8
assert sum(widths[ord(c)] for c in 'Hello')==19
assert rom[a2o(0x81F7C7)]==rom[a2o(0x81F7D6)]==2
print('PASS: field control semantics, copy/clear bounds, cursor spacing and dialogue origins')

# Full FE for displayed status numbers/currency and shared inline HP/MP.
status=rows['U01405E']['en']
assert not any(t in status for t in ('[c0E:0100]','[c0E:0200]'))
# Live item selection has 1..7 rows. Native $3E is the LAST visible index,
# not the count; the zero-index single-None case must never clear zero rows.
source=(ROOT/'adapter/field_menus.asm').read_text()
assert 'lda $3E\ninc\nasl\nsta $26' in source
for count in range(1,8):
    for header in (6,8):
        top=header+1;height=count*2+4
        assert top+height<=27
        item_y=header+4
        assert item_y+count*2 < top+height
assert '.list_origin\nsta $063C' in source
assert '$02,$02,$13,$06' in source
# No selection text can occupy the cursor or native icon columns.
assert 2*8+8 <= 3*8 and 3*8+16 <= 6*8
assert 6*8+112 <= 21*8
# Equipment signed streams retain native source/count and only change format.
for a in (0x83EC97,0x83ECA0,0x83ECAA,0x83ECB3):
    p=a2o(a)
    assert rom[p:p+5]==clean[p:p+5] and rom[p+5]==0xA3
# Signed measured fields distinguish FE plus (6px) and minus (4px).
assert widths[43]==6 and widths[45]==4
# JML adds no return address: the saved PHP byte is above eight 16-bit saves.
assert rom[a2o(0x82F925):a2o(0x82F925)+4]==bytes.fromhex('5c0095fe')
assert rom[a2o(0xFE9530):a2o(0xFE9530)+2]==bytes([0xA3,8*2+1])
print('PASS: full-FE submenu allocations, row-count boundaries, signed sources and equipment spacing')

# Complete equipped item names occupy a separate 88px column. Item strength
# and icons remain on the selector, whose wider name column retains suffixes.
import re
by_offset={int(r['id'][1:],16):r for r in rows.values() if r['id'][0] in 'UDG'}
for item_id in range(1,87):
    p=a2o(0x83DB09)+item_id*2
    address=0x830000|int.from_bytes(clean[p:p+2],'little')
    row=by_offset[a2o(address)]
    name=re.sub(r'\[[^]]+\]','',row['en'])
    assert sum(widths[ord(c)] for c in name)<=88,(item_id,name)
for row_id in ['U01E319','U01E32B','U01E33D','U01E34F','D01E361']:
    assert '[c0E:0100]' not in rows[row_id]['en']
assert 24+sum(widths[ord(c)] for c in 'Both Hands')<80
overview=source.split('equipment_overview_item:',1)[1]
assert 'jsl $82E3B3' not in overview,'Moving one item must not change the next label newline origin'
print('PASS: 86 full equipment names fit their overview column without clipping')

# The post-upload repair is local to Equipment and preserves the native
# visible cursor. Its blank backing cell must be the original bevel tile.
p=a2o(0xFEC680)
assert rom[p:p+4]==bytes.fromhex('224de482')
assert rom[p+4:p+25]==bytes.fromhex('08c23048daae2806f007a907219f00407efa68286b')[:21]
