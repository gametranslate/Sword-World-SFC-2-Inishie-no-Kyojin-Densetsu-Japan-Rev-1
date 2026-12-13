import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'adapter'))
from extract_messages import R,decode,TABLE
p=int(sys.argv[1],16);end=int(sys.argv[2],16)
while p<end:
    q=p
    try:s,p=decode(p,end)
    except Exception:p=q+1;continue
    print(f'{q:06X}\t{s}')
