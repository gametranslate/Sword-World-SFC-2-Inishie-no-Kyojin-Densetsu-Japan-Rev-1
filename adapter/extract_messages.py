from pathlib import Path
import sys,json,collections,csv
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from recon import R,a2o,o2a
TABLE=[R[0x16d3d+i:0x16d3d+i+2].decode('shift_jis') for i in range(0,2304,2)]
ARGS={0:9,1:1,2:0,3:2,4:0,5:1,6:5,7:0,8:4,9:6,10:6,11:4,12:0,13:0,14:2,15:0,20:0,21:0,22:0,23:0,24:0,25:1,26:0,27:0,28:0,29:0,30:0,31:0}
def decode(start,end=None,sjis=False):
    p=start;out=[]
    while p<len(R) and (end is None or p<end):
        c=R[p];p+=1
        if (sjis and c>=32):
            try:out.append(R[p-1:p+1].decode('shift_jis'))
            except:raise ValueError(f'SJIS {p-1:06X}')
            p+=1
        elif c>=32:out.append(TABLE[c-32])
        elif 16<=c<=19:
            d=R[p];p+=1;out.append(TABLE[(c-15)*256+d-32])
        else:
            args=R[p:p+ARGS[c]];p+=ARGS[c]
            if c==15:break
            if c==4:out.append('[n]')
            elif c==13:out.append('[wait]')
            else:out.append(f'[c{c:02X}'+(':'+args.hex().upper() if args else '')+']')
            if c==14:
                v=int.from_bytes(args,'little')
                if v&2:sjis=bool(v&0x8000)
    return ''.join(out),p
def main():
    groups={};records={};aliases=[]
    for g in range(1024):
        v=int.from_bytes(R[0x80000+g*3:0x80003+g*3],'little')
        base=a2o(0x908000+v)
        n=int.from_bytes(R[base:base+2],'little')//2
        if n>1024:raise ValueError((g,base,n))
        ptrs=[base+int.from_bytes(R[base+i*2:base+i*2+2],'little') for i in range(n)]
        groups[g]={'base':base,'count':n,'pointers':ptrs}
        for i,p in enumerate(ptrs):
            aliases.append((g,i,p))
            if p in records:continue
            s,e=decode(p)
            records[p]={'id':f'M{g:03X}_{i:03X}','scene':f'M{g:03X}','speaker':'','kind':'dialogue','jp':s,'en':'','status':'todo','note':'','offset':p,'end':e,'encoding':'glyph'}
    rows=list(records.values())
    (ROOT/'analysis/messages.json').write_text(json.dumps({'groups':groups,'aliases':aliases,'records':rows},ensure_ascii=False,indent=2),'utf8')
    with (ROOT/'analysis/messages.tsv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
    print('groups',len({d['base'] for d in groups.values()}),'unique messages',len(rows),'chars',sum(len(d['jp']) for d in rows),'aliases',len(aliases))
    print('controls',collections.Counter(t.split(':')[0] for d in rows for t in __import__('re').findall(r'\[([^]]+)\]',d['jp'])))
if __name__=='__main__':main()
