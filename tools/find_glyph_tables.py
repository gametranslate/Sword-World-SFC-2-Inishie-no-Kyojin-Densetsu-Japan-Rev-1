from pathlib import Path
import sys,re,json,collections
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'));sys.path.insert(0,str(ROOT/'adapter'))
from recon import R,o2a
from extract_messages import TABLE,ARGS
def parse(p,limit=256):
    q=p;s=[];glyphs=0
    while p<min(q+limit,len(R)):
        c=R[p];p+=1
        if c==15:return ''.join(s),p
        if c>=32:s.append(TABLE[c-32]);glyphs+=1
        elif 16<=c<=19:
            ix=(c-15)*256+R[p]-32;p+=1
            if ix>=len(TABLE):raise ValueError()
            s.append(TABLE[ix]);glyphs+=1
        elif c in [4,13]:s.append('[n]' if c==4 else '[wait]')
        elif c==6:
            s.append('[c06:'+R[p:p+5].hex().upper()+']');p+=5
        else:raise ValueError()
    raise ValueError()
def main():
    cache={}
    def valid(p):
        if p not in cache:
            try:
                s,e=parse(p)
                # Non-control glyphs must form ordinary words, not decoded code.
                if not s.strip() or len(s)>160 or not re.search('[ぁ-んァ-ヶ一-龯]',s):raise ValueError()
                if re.search(r'(.)\1{4,}',s):raise ValueError()
                cache[p]=(s,e)
            except (ValueError,IndexError):cache[p]=None
        return cache[p]
    tables=[]
    for bank in range(16):
        lo=bank*0x8000;hi=lo+0x8000
        for parity in [0,1]:
            run=[];start=lo+parity
            for p in range(start,hi-1,2):
                v=int.from_bytes(R[p:p+2],'little');t=lo+(v&0x7fff)
                if v>=0x8000 and valid(t):run.append((p,t))
                else:
                    if len(run)>=4 and len({x[1] for x in run})>=3:tables.append(run)
                    run=[]
    output=[]
    for run in tables:
        output.append({'table':run[0][0],'count':len(run),'targets':[t for _,t in run],'samples':[cache[t][0] for _,t in run[:12]]})
    (ROOT/'analysis/glyph_table_candidates.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),'utf8')
    for x in output:print(hex(x['table']),x['count'],x['samples'])
if __name__=='__main__':main()
