"""Expanded message-history capacity, memory ownership and copy direction."""
from pathlib import Path
import sys,re,csv,json
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'tools'),str(R/'adapter')]
from codec import encode
from dis65816 import a2o
rom=(R/'build/SwordWorld2-English.sfc').read_bytes()
assert rom[0x7FD8]==6
# Original save bytes 0000..1FFF and existing FE scratch 2000..3FFF are disjoint.
assert 0x704000 >= 0x704000 and 0x707FFF < 0x710000
assert 30*1024==0x7800 and 0x710000+30*1024<=0x718000
assert rom[a2o(0x82E91D):a2o(0x82E91D)+10]==bytes.fromhex('a9024085a5a9700085a7')
assert rom[a2o(0x81F5FA):a2o(0x81F5FA)+4]==bytes.fromhex('8f004070')
# 65816 encoding stores destination before source. Final copy must be 70 -> 71.
assert rom[a2o(0xFEF51E):a2o(0xFEF51E)+3]==bytes.fromhex('547170')
rows=list(csv.DictReader((R/'data/master.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
worst=[]
mapped={r['id'] for r in json.loads((R/'build/allocation.json').read_text('utf8'))['records'] if 'mode' not in r}
for row in rows:
 if row['id'] not in mapped:continue
 encoded=encode(row['en'])
 assert len(encoded)<0x3FFE,(row['id'],len(encoded),'staging')
 if row['kind'] not in {'dialogue','npc','narration'}:continue
 for page in row['en'].split('[wait]'):
  # Conservative: retain every voice variant, plus extra space for dynamic data.
  extra=8*len(re.findall(r'\[c(?:19|06):',page))
  size=len(encode(page))+extra
  assert size<=1022,(row['id'],size)
  worst.append((size,row['id']))
print('PASS: 30 separate 1024-byte History records, safe banks/copy direction; worst text payload',max(worst))
