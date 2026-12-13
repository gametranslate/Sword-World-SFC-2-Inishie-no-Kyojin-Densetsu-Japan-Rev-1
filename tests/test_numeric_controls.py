"""Guard the native four-byte scratch buffer against malformed number controls."""
from pathlib import Path
import csv,re
ROOT=Path(__file__).resolve().parents[1]
count=0
for row in csv.DictReader((ROOT/'data/master.tsv').open(encoding='utf-8-sig'),delimiter='\t'):
    if row['status']!='done':continue # Retained false-positive sources are not inserted.
    for raw in re.findall(r'\[c06:([0-9A-F]+)\]',row['en']):
        args=bytes.fromhex(raw)
        assert len(args)==5 and 1<=args[3]<=4,(row['id'],raw)
        count+=1
rom=(ROOT/'build/SwordWorld2-English.sfc').read_bytes()
for address in [0x87B375,0x87B380]:
    offset=((address&0x7f0000)>>1)|(address&0x7fff)
    op=rom[offset:offset+6]
    assert op[0]==6 and 1<=op[4]<=4,(hex(address),op.hex())
    # The pixel-field flag belongs to the final format byte, never the byte count.
    assert op[5]&0x20 and not op[4]&0x20
print(f'PASS: {count} inserted number controls and both inline creation fields respect source-read bounds')
