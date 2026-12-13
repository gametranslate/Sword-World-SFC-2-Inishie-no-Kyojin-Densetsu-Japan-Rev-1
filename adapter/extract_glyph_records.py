from pathlib import Path
import json,sys,collections
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'));sys.path.insert(0,str(ROOT/'adapter'))
from recon import R
from extract_messages import decode
GOOD={0x13090:'menu_desc',0x13155:'menu_desc',0x133eb:'menu_desc',0x13749:'menu_desc',0x139ab:'menu_desc',0x13fe3:'menu',0x14286:'status',0x146c4:'menu',0x197c8:'item',0x19802:'item',0x19816:'item',0x19e19:'item_desc',0x1a5dd:'skill',0x1a62d:'skill_desc',0x1a98b:'skill',0x1ab97:'skill_desc',0x1b13b:'skill',0x1b277:'skill_desc',0x1b703:'skill',0x1b967:'skill_desc',0x1bc26:'skill',0x1db09:'item',0x1db33:'item',0x1ee1b:'item_desc',0x1ee39:'item_desc',0x20026:'name'}

# Explicit table bounds, including zero and empty entries. The first target
# immediately follows each table unless noted; heuristic runs crossed those
# boundaries when the first glyph bytes happened to resemble a pointer.
TABLES = [
    (0x13090,7,'menu_desc'),(0x13155,4,'menu_desc'),
    (0x133eb,16,'menu_desc'),(0x13749,6,'menu_desc'),
    (0x13999,18,'menu_desc'),(0x13fe3,6,'menu'),
    (0x14286,17,'status'),(0x146c4,5,'menu'),
    (0x197c8,97,'item'),(0x19e19,97,'item_desc'),
    (0x1a5dd,9,'skill'),(0x1a62d,9,'skill_desc'),
    (0x1a98b,41,'skill'),(0x1ab97,41,'skill_desc'),
    (0x1b13b,29,'skill'),(0x1b277,29,'skill_desc'),
    (0x1b703,26,'skill'),(0x1b967,26,'skill_desc'),
    (0x1bc26,15,'skill'),(0x1db09,87,'item'),
    (0x1ee1b,33,'item_desc'),(0x20026,516,'name'),
]
def main():
    records={};ptrs=[]
    for base,count,kind in TABLES:
        for i in range(count):
            at=base+i*2
            word=int.from_bytes(R[at:at+2],'little')
            if word==0:continue
            assert word>=0x8000,(hex(at),hex(word))
            p=(base&~0x7fff)+(word&0x7fff)
            s,e=decode(p)
            records[p]={'id':f'G{p:06X}','scene':f'DATA_{kind}','speaker':'','kind':kind,'jp':s,'en':'','status':'todo','note':'','offset':p,'end':e,'encoding':'glyph'}
            ptrs.append({'at':at,'target':p,'table':base,'index':i})
    # Include gaps in complete contiguous name/description tables, including
    # unused entries and command-bearing entries rejected by the probe.
    ranges=[(0x19edb,0x1a0b4,'item_desc'),(0x1dbdf,0x1de5c,'item'),(0x2042e,0x20af2,'name')]
    for start,end,kind in ranges:
        p=start
        while p<end:
            s,e=decode(p)
            if e>end:raise ValueError((hex(p),hex(e),hex(end)))
            records[p]={'id':f'G{p:06X}','scene':f'DATA_{kind}','speaker':'','kind':kind,'jp':s,'en':'','status':'todo','note':'','offset':p,'end':e,'encoding':'glyph'}
            p=e
    rows=sorted(records.values(),key=lambda r:r['offset'])
    (ROOT/'analysis/glyph_records.json').write_text(json.dumps({'records':rows,'pointers':ptrs},ensure_ascii=False,indent=2),'utf8')
    (ROOT/'analysis/glyph_records.tsv').write_text('id\tkind\tjp\n'+''.join(f'{r["id"]}\t{r["kind"]}\t{r["jp"]}\n' for r in rows),'utf8')
    print('records',len(rows),collections.Counter(r['kind'] for r in rows))
if __name__=='__main__':main()
