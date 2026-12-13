"""Inventory omitted direct text. Review candidates; never mutate the catalog."""
import sys,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'adapter'),str(ROOT/'tools')]
from extract_ui_records import parse
from recon import R,a2o
records=json.loads((ROOT/'data/records.json').read_text('utf8'))
inv=json.loads((ROOT/'audit/source_inventory.json').read_text('utf8'))
starts={}
for d in inv['exact_immediate_direct_callers']:
    if not d['exact'] and not d['interior']:starts[d['offset']]=d
for tag in ['qa_checkpoint2','qa_submenus']:
    for line in (ROOT/f'analysis/{tag}/reader_calls.tsv').read_text().splitlines():
        f=line.split('\t');addr=int(f[1],16)
        if 0x808000<=addr<0xC00000 and addr&0x8000:
            p=a2o(addr)
            if not any(r['offset']<=p<r['end'] for r in records):
                starts.setdefault(p,{'runtime':True,'mode':bool(int(f[2],16)&2)})
found=[]
for p,d in sorted(starts.items()):
    for mode in [d['mode']] if 'mode' in d else [False,True]:
        try:s,e,nodes=parse(p,mode)
        except (ValueError,IndexError):continue
        glyph=[n for n in nodes if n['kind']!='control' and n['text'].strip() and not n['text'].startswith('[g')]
        if not glyph or any(r['offset']<=glyph[0]['offset']<r['end'] for r in records):continue
        if any(v['offset']<=glyph[0]['offset']<v['end'] and v['mode']==mode for v in found):continue
        q=glyph[0]['offset']
        mode=glyph[0]['kind']=='sjis'
        try:s,e,nodes=parse(q,mode)
        except (ValueError,IndexError):continue
        if len(nodes)>350:continue
        row={'offset':q,'end':e,'mode':mode,'jp':s,'source':d}
        found.append(row)
        print(f'{q:06X}', 'SJIS' if mode else 'GLYPH',str(d.get('near_reader',d.get('runtime'))),s)
(ROOT/'analysis/direct_text_candidates.json').write_text(json.dumps(found,ensure_ascii=False,indent=2),'utf8')
print('TOTAL',len(found))
