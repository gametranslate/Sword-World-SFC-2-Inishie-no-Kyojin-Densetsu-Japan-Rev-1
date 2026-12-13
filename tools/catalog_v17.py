"""Append the three verified equipment-description targets; never edit old rows."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
import lean
from extract_ui_records import parse

def main():
    records=json.loads((ROOT/'data/records.json').read_text('utf8'))
    direct=json.loads((ROOT/'data/direct_sources.json').read_text('utf8'))
    rows=lean.load_master(ROOT)
    for off in (0x1EE5E,0x1EE68,0x1EE75,0x19BE7,0x19BEB,0x19BF3,0x19BF7,0x19BFB):
        rid=f'D{off:06X}'
        if any(r['id']==rid for r in records):continue
        jp,end,nodes=parse(off,False)
        r=dict(id=rid,scene='DIRECT_03',speaker='',kind='menu' if off<0x1A000 else 'item_desc',jp=jp,
               offset=off,end=end,nodes=nodes,encoding='glyph',
               evidence='83ED95 descriptions or 839B20 quantity-unit table; verified v17 runtime')
        records.append(r);direct.append(r)
        rows.append(dict(id=rid,scene=r['scene'],speaker='',kind=r['kind'],jp=jp,
                         en='',status='todo',note='v17 verified computed description pointer'))
    lean.save_master(ROOT,rows)
    for path,value in [('data/records.json',records),('data/direct_sources.json',direct)]:
        (ROOT/path).write_text(json.dumps(value,ensure_ascii=False,indent=2),'utf8')
    print('Verified description records:',len(rows))

if __name__=='__main__':main()
