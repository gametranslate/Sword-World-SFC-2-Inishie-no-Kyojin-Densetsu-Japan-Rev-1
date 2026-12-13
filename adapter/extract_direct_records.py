"""Re-extract reviewed direct UI sources without overwriting the master."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'adapter'),str(ROOT/'tools')]
from extract_ui_records import parse
out=[]
for r in json.loads((ROOT/'data/direct_sources.json').read_text('utf8')):
    jp,end,nodes=parse(r['offset'],r['encoding']=='sjis')
    assert jp==r['jp'] and end==r['end'],r['id']
    out.append(dict(r,jp=jp,end=end,nodes=nodes))
(ROOT/'analysis/direct_records.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
print('Verified direct sources:',len(out))
