"""Read text by traversing the built ROM's bank directory and pointer tables.

Does not consult build allocation metadata or re-encode the master.
"""
from pathlib import Path
import argparse,json,struct,sys,unicodedata
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
from recon import a2o,o2a
from codec import read_built
import lean
from name_entry import normalize_char

def main():
    ap=argparse.ArgumentParser();ap.add_argument('rom');ap.add_argument('--out');args=ap.parse_args()
    path=Path(args.rom);rom=path.read_bytes();mapping={}
    for bank in range(64):
        base,count,_=struct.unpack_from('<IHH',rom,0x208000+bank*8)
        if not count:continue
        off=a2o(base);last=0
        assert off//0x8000==(off+count*8-1)//0x8000
        for index in range(count):
            old,new,newbank,reserved=struct.unpack_from('<HHHH',rom,off+index*8)
            assert old>last and reserved==0 and 0xc0<=newbank<=0xff
            last=old;mapping[((bank+0x80)<<16)|old]=(newbank<<16)|new
    rows=[]
    records=json.loads((ROOT/'data/records.json').read_text('utf8'))
    for r in records:
        if r.get('excluded'):
            text=r['jp']
        else:
            address=o2a(r['offset']);target=mapping.get(address,address)
            text,_=read_built(rom,a2o(target),r['encoding']=='sjis')
            if r['id']=='U03A6A1':
                normalized=''.join(normalize_char(c) for c in text)
                if all(32<=ord(c)<=126 for c in normalized):text=normalized
        rows.append({'id':r['id'],'text':text})
    out=Path(args.out) if args.out else path.parent/'readback.tsv'
    lean.write_tsv(out,rows,['id','text'])
    print(json.dumps({'records':len(rows),'map_entries':len(mapping),'output':str(out)}))
if __name__=='__main__':main()
