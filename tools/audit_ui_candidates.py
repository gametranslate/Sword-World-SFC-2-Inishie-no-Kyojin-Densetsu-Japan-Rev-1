from pathlib import Path
import json,sys,re
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'adapter'),str(ROOT/'tools')]
from extract_ui_records import parse
from recon import R

records=json.loads((ROOT/'data/records.json').read_text('utf8'))
spans=json.loads((ROOT/'analysis/ui_spans.json').read_text('utf8'))
left=[]
for r in spans:
    p=r['offset']
    if len(r['jp'])>2 or any(x['offset']<=p<x['end'] for x in records):continue
    try:
        s,e,nodes=parse(p)
    except (ValueError,IndexError):continue
    if e-p>2048:continue
    # 99% of accidental decodes fail the strict grammar. Retain the remainder
    # for explicit review; do not automatically append them to master.
    left.append({'offset':p,'end':e,'jp':s,'before':R[max(0,p-16):p].hex(),'nodes':nodes})
(ROOT/'analysis/short_ui_review.json').write_text(json.dumps(left,ensure_ascii=False,indent=2),'utf8')
for r in left:print(f'{r["offset"]:06X}\t{r["before"]}\t{r["jp"]}')
print('TOTAL',len(left))
