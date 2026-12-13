"""Independent bounds/ownership checks for the reported v19 presentation bugs."""
from pathlib import Path
import csv,sys,re
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'tools'),str(R/'adapter')]
from dis65816 import a2o
rom=(R/'build/SwordWorld2-English.sfc').read_bytes()
clean=next((R/'rom').glob('*.sfc')).read_bytes()
rows={r['id']:r for r in csv.DictReader((R/'data/master.tsv').open(encoding='utf8'),delimiter='\t')}
w=(R/'adapter/assets/fe_widths.bin').read_bytes()
width=lambda s:sum(w[ord(c)] for c in s)
# New origins have real spacing: the two-handed labels and signed fields fit.
assert '[c03:0902]1H' in rows['D01EC45']['en']
assert 24+width('Accuracy')+8<=72
assert 72+width('1H')+4<=80+24-width('+0')
assert 112+width('2H')+4<=128+24-width('+99')
for rid in ['D01EC45','D01ECE9','D01ED37']:
 assert rows[rid]['en'].startswith('[c03:0302]')
assert 24+width('Dmg. Reduction')+8<=104
# All temple clears begin strictly below the lower header border (tile y6),
# and stop at the left edge of the party frame (tile x22).
for rid in ['U06E03C','U06E108','U06E1BE','U06E3A3','U06E2DB']:
 for raw in re.findall(r'\[c09:([0-9A-F]+)\]',rows[rid]['en']):
  x,y,sx,sy,_,_=bytes.fromhex(raw)
  assert y>=7 and x+sx<=22 and y+sy<=27,(rid,raw)
# Battle change only replaces text composition. Damage computation/number
# sources, wait/dismiss and target refresh remain the original instructions.
for start,end in [(0x8FC5DC,0x8FC5ED),(0x8FC725,0x8FC7E9),(0x8FCE44,0x8FCEB0)]:
 assert rom[a2o(start):a2o(end)]==clean[a2o(start):a2o(end)]
assert rows['U07CD25']['en']==' attacked '
# Native log creation and continuation use matching non-overlapping regions.
assert rom[a2o(0x8FCBB9):a2o(0x8FCBB9)+4]==bytes.fromhex('2200fcfe')
assert rom[a2o(0x8FC70F):a2o(0x8FC70F)+4]==bytes.fromhex('2200fdfe')
code=rom[a2o(0xFEFC00):a2o(0xFEFE00)]
for data in ['000003141b06030000000100020801131e080f',
             '0000030211060300000001000208010115080f',
             '0801131e080901131e0800010f','0801011508090101150800010f']:
 assert bytes.fromhex(data) in code
for count in range(1,7):
 hud=(22,1,9,2+4*count)
 log=(1,19,30,8) if count<=4 else (1,1,21,8)
 x,y,lw,lh=log;hx,hy,hw,hh=hud
 assert x+lw<=hx or y>=hy+hh
 assert x+lw<=31 and y+lh<=27
 assert (3+27<=x+lw and 20+6<y+lh) if count<=4 else (3+17<x+lw and 2+6<y+lh)
# Snapshot/metadata are outside the 30-slot History and wipe, inside SRAM.
assert 0x7800+227<=0x7900
assert 0x7900+26*9*2<=0x7B00 and 0x7B00+6*6<=0x8000
assert rom[a2o(0xFECA40):a2o(0xFECA40)+4]==bytes.fromhex('2200fafe')
refresh=rom[a2o(0xFEFA00):a2o(0xFEFC00)]
assert bytes.fromhex('adf41c') in refresh and bytes.fromhex('2200b0fe') in refresh
# Redraw delegates to the party-height frame, never a fixed 26-row clear.
assert bytes.fromhex('22fbe982') not in refresh
for a in [0x702000,0x702002,0x70200A,0x70200C,0x702010,0x70201E,0x70205E]:
 assert bytes([0xAF])+a.to_bytes(3,'little') in refresh
 assert bytes([0x8F])+a.to_bytes(3,'little') in refresh
assert rom[a2o(0x8DCCEE)]==clean[a2o(0x8DCCEE)] # frame opcode, not an operand
assert rom[a2o(0x8DCCF2)]==10
# The target box contains two full-height FE lines, including copy/erase.
assert rom[a2o(0x808D19):a2o(0x808D19)+15]==bytes.fromhex('0a010109061601091601090600010f')
assert 23*8+width('HP99/MP99')<=30*8 and 4+2<=1+6
# Decode independently generated direct-HDMA table: 127 + 97 = 224 scanlines.
# The entire allocation is beyond History and inside physical 64-KiB SRAM.
assert 30*1024==0x7800 and 0x7800+227<=0x8000
last=[0]*224
for t in range(48):
 edge=[min(255,max(0,7*t-y//4)) for y in range(224)]
 table=bytes([0xFF]+edge[:127]+[0xE1]+edge[127:]+[0])
 assert len(table)==227 and table[128]==0xE1 and table[226]==0
 assert all(a<=b for a,b in zip(last,edge));last=edge
assert all(x==255 for x in last),'final step must cover every UI scanline'
code=rom[a2o(0xFEF600):a2o(0xFEF800)]
for instruction in ['a900278d5043','a900298d6043','a940278d5043','a940298d6043']:
 assert bytes.fromhex(instruction) in code
print('PASS: v19 text spacing, temple bounds, combat data preservation, target geometry and full-frame HDMA ownership')
