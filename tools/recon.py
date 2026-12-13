from pathlib import Path
import collections, json, hashlib, zlib, sys, re
ROOT=Path(__file__).resolve().parents[1]
cfg=json.loads((ROOT/'data/project.json').read_text('utf8'))
R=(ROOT/cfg['clean_rom']).read_bytes()
assert hashlib.sha1(R).hexdigest()==cfg['clean_rom_sha1'],'Clean ROM identity mismatch'
out=ROOT/'analysis';out.mkdir(exist_ok=True)
def a2o(a): return ((a&0x7f0000)>>1)|(a&0x7fff)
def o2a(o): return 0x808000|((o&0x3f8000)<<1)|(o&0x7fff)
def sj(p):
    if p+1>=len(R) or not (0x81<=R[p]<=0x9f or 0xe0<=R[p]<=0xef):return None
    try:return R[p:p+2].decode('shift_jis')
    except:return None
def scan():
    runs=[];p=0
    while p<len(R):
        q=p;s=''
        while (c:=sj(p)) is not None:s+=c;p+=2
        if len(s)>=3 and any('\u3040'<=c<='\u30ff' for c in s):
            runs.append({'offset':q,'addr':f'{o2a(q):06X}','jp':s,'end':p})
        p=max(p,q+1)
    (out/'sjis_runs.json').write_text(json.dumps(runs,ensure_ascii=False,indent=2),'utf8')
    (out/'sjis_runs.tsv').write_text('offset\taddr\tjp\n'+''.join(f'{r["offset"]:06X}\t{r["addr"]}\t{r["jp"]}\n' for r in runs),'utf8')
    print('runs',len(runs),'chars',sum(len(r['jp']) for r in runs))
    print('banks',collections.Counter(r['offset']//0x8000 for r in runs))
if __name__=='__main__':scan()
