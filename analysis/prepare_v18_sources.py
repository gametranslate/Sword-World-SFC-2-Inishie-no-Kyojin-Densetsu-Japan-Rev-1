"""Apply the specifically reported v18 text/layout corrections, once."""
from pathlib import Path
import sys,csv,struct
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'tools'),str(R/'adapter')]
import lean
from dis65816 import a2o
rows=lean.load_master(R);by={r['id']:r for r in rows}
changes=[]
for rid in ['G0198CF','U00E781','U00ED06','U06EE0A','U06FA3A']:
 changes.append(dict(id=rid,en=by[rid]['en'].replace("Thief's Wit","Thief's Wisdom"),note='v18: 盗賊の知恵; Wisdom is the more direct rendering of 知恵.'))
changes.append(dict(id='U03AF84',en=by['U03AF84']['en'].replace('[c03:0E14]','[c03:0E13]'),note='v18: no-Background Money label shares dice/result slot 8 at row19. ok:tokens'))
changes.append(dict(id='U06F42B',en=by['U06F42B']['en'].replace('[c03:0C02]','[c03:0D02]').replace('[c03:0C04]','[c03:0D04]'),note='v18: reserve a clear cursor gutter between Buy Instrument and the right column. ok:tokens'))
lean.write_tsv(R/'audit/v18_reported_text.tsv',changes,['id','en','note'])
p=R/'data/glossary.tsv';s=p.read_text('utf8');s=s.replace("盗賊の知恵\tThief's Wit\titem\tB0001 canonical label.","盗賊の知恵\tThief's Wisdom\titem\t2026-11-12: direct rendering of 知恵; item effect does not redefine its name.");p.write_text(s,'utf8')
p=R/'adapter/field_v16.asm';s=p.read_text('utf8');s=s.replace('magic_description_origin:\njsl $82DFF8\nlda #$0205','magic_description_origin:\njsl $82DFF8\nlda #$0203');p.write_text(s,'utf8')
clean=next((R/'rom').glob('*.sfc')).read_bytes()
def edit(a,new,reason):
 n=bytes.fromhex(new);return f"    ({hex(a)}, '{clean[a2o(a):a2o(a)+len(n)].hex()}', '{new}', '{reason}'),\n"
new=''
for a in [0x829F14,0x829F18]:new+=edit(a,'b0','v18 record wipe stops at the widened HUD left edge')
p=R/'adapter/creation_ui.py';s=p.read_text('utf8');s=s.replace('EDITS = [\n','EDITS = [\n'+new,1);p.write_text(s,'utf8')
new=''
for a in [0x8DECFB,0x8DED34]:new+=edit(a,'2200d8fe','v18 Thief shop currency uses bounded full FE')
new+=edit(0x8DECD9,'2240ebfe','v18 Thief shop clears bounded header')
new+=edit(0x8DECEB,'2200e5fe','v18 Thief shop name and description full FE')
new+=edit(0x8DED1E,'2200dbfe','v18 Thief purchase owns its modal')
# Right column text x13, cursor x12. Original item indices remain unchanged.
for a in [0x8DF489,0x8DF48F]:
 # Actual cursor table consists of count, then three-byte records.
 pass
for a in [0x8DF488,0x8DF48E]:new+=edit(a,'0c','v18 shop second-column cursor x12')
# All six icon origins and highlight origins move as one group, one tile left.
for i in range(6):
 new+=edit(0x8DF4A8+2*i,struct.pack('<H',3+3*i).hex(),'v18 six shop sprites fit before panel bevel')
 new+=edit(0x8DF493+3*i,bytes([2+3*i]).hex(),'v18 shop sprite selection frame follows icon origin')
p=R/'adapter/field_ui.py';s=p.read_text('utf8');s=s.replace('EDITS = [\n','EDITS = [\n'+new,1);p.write_text(s,'utf8')
p=R/'adapter/field_v13.asm';s=p.read_text('utf8').replace('cmp #$E6E6\nbeq .fe','cmp #$ED77\nbeq .fe\ncmp #$E6E6\nbeq .fe');p.write_text(s,'utf8')
with (R/'DECISIONS.md').open('a',encoding='utf8') as f:f.write('\n- 2026-11-12: 盗賊の知恵 → Thief\'s Wisdom; căn mô tả Magic theo icon x3; giữ hiệu ứng cuộn Begin Adventure, giới hạn x176 theo HUD mới.\n')
print('Prepared seven targeted audit rows and guarded layout operands; run lean apply separately.')
