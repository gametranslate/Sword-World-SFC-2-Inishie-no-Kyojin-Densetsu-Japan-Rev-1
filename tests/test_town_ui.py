"""Bounds and gameplay invariants for the compact town UI."""
from pathlib import Path
import sys,csv,re
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'tools'),str(R/'adapter')]
from dis65816 import a2o
rom=(R/'build/SwordWorld2-English.sfc').read_bytes()
clean=next((R/'rom').glob('*.sfc')).read_bytes()
w=(R/'adapter/assets/fe_widths.bin').read_bytes()
width=lambda s:sum(w[ord(c)] for c in s)
assert width('Hello')==19
# Every pair fits the restored 72px native frame's 56px interior. Ordinary
# pairs keep natural tracking; dense pairs only consume blank digit columns.
bitmap=(R/'adapter/assets/fe_white_shadow.bin').read_bytes()
for digit in '0123456789':
    advance=w[ord(digit)]-1
    ink=0
    for value in bitmap[ord(digit)*32:(ord(digit)+1)*32]:ink|=value
    assert ink & ((1 << (8-advance))-1)==0,(digit,advance,ink)
for hp in range(100):
    for mp in range(100):
        glyphs=width(f'HP{hp}/MP{mp}')
        if glyphs>54:glyphs-=len(str(hp))+len(str(mp))
        gap=min(4,(56-glyphs)//2)
        assert 1<=gap<=4 and glyphs+2*gap<=56,(hp,mp,glyphs,gap)
assert width('HP44/MP44')==58
assert width('HP 11/MP 7')==55
# Exact encoded HUD text has spaces after the labels, none beside the slash.
from codec import encode
hud=bytes.fromhex('13a813b0138006e605000240138f13ad13b0138006e8050002400f')
assert rom.count(hud)==1
# FE costs/levels must fit separate columns without changing the font.
for label in ('Fighter','Thief','Ranger','Sage','Bard','Sorcerer','Shaman','Priest'):
    assert 24+width(label)<80
for label in ('Dexterity','Agility','Intelligence','Strength','Vitality','Spirit'):
    assert 24+width(label)<96
assert 112+5*8<=168 and 120+5*8<=168
# Preserve all eligibility, purchase and XP opcodes byte-for-byte. The sole
# differences within these spans are explicitly checked control-only header
# templates (x and width), never instructions or native calculation data.
expected=bytearray(clean)
for address in (0x84C6E5,0x84C99E,0x84CA7D,0x84CADE,
                0x84CB21,0x84CC55,0x84CEB9,0x84CFC6):
    offset=a2o(address)
    old=bytes.fromhex('00000202150403000000')
    new=bytes.fromhex('00000302120403000000')
    assert clean[offset:offset+10]==old
    assert rom[offset:offset+10]==new
    expected[offset:offset+10]=new
for lo,hi in [(0x84C29D,0x84C303),(0x84C74C,0x84C964),
              (0x84C964,0x84CBE7),(0x84CC92,0x84CE00)]:
    assert rom[a2o(lo):a2o(hi)]==expected[a2o(lo):a2o(hi)],hex(lo)
rows={r['id']:r['en'] for r in csv.DictReader((R/'data/master.tsv').open(encoding='utf8'),delimiter='\t')}
# Selection prompts clear the complete cursor gutter. Transparent tile 0100
# exposes the map in every unselected row; use the native cursor erase tile.
for row_id in ('U0246F2','U024C62'):
    rect=bytes.fromhex(re.search(r'\[c09:([0-9A-Fa-f]+)\]',rows[row_id])[1])
    x,y,width_tiles,height=rect[:4]
    tile=int.from_bytes(rect[4:],'little')
    assert (x,y,width_tiles,height)==(2,8,1,16)
    assert y>7 and y+height<=26  # Never erase either horizontal bevel.
    assert tile==0x2120,(row_id,hex(tile))
labels=rows['U01405E']
assert 'Bonus Dmg' in labels and 'Dmg Reduc.' in labels
assert '[icon:physical] P. Resist' in labels and '[icon:mental] M. Resist' in labels
# Tail numbers start clearing at x144, before their visible right-aligned
# digits. The complete labels must fit before that tile, not just the digits.
for label in (' P. Resist',' M. Resist'):
    assert 96+9+sum(2 if c==' ' else w[ord(c)] for c in label)<=144
# Spacing must be applied to the initial offscreen draw, not its later
# tile-copy stream. Guard the actual installed call and its scoped reset.
assert rom[a2o(0x82C036):a2o(0x82C03A)]==bytes.fromhex('2200c7fe')
assert rom[a2o(0xFEC700):a2o(0xFEC713)]==bytes.fromhex('a902008f1e207022f8df82a900008f1e20706b')
# The header viewport must not erase either native side border.
x,y,width_tiles,height=rom[a2o(0x84C11A):a2o(0x84C11E)]
assert (x,y,height)==(3,2,4) and x+width_tiles==21
# Allocate top tiles only; each full-height FE tile also owns tile+32.
right=labels.split('[c00:020C2809120300A400][c01:02][c02]')[1]
start=0x2348
owned=set()
for line in right.split('[n]'):
    pixels=width(re.sub(r'\[[^]]*\]','',line))+9*line.count('[icon:')
    for _ in range((pixels+7)//8):
        if start&32:start=(start+32)&~31
        owned.update([start,start+32]);start+=1
assert max(owned)<0x23C0,hex(max(owned))
assert min(owned)>=0x2348
print('PASS: 10,000 HUD pairs; full-FE columns; native XP/purchase logic; separate Status label/header allocations')
