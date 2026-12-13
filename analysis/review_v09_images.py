"""Make image contact sheets; record only explicitly viewed sheets."""
from pathlib import Path
from PIL import Image,ImageDraw
import argparse,json,sys
parser=argparse.ArgumentParser()
parser.add_argument('action',choices=['prepare','record','finish'])
parser.add_argument('sheets',nargs='*')
parser.add_argument('--candidate',default='c12',choices=['c12','c13'])
args=parser.parse_args()
R=Path(__file__).resolve().parents[1]
OUT=R/f'analysis/v09_{args.candidate}_visual_review';OUT.mkdir(exist_ok=True)
PLAN=R/f'analysis/v09_{args.candidate}_review_plan.json'
LEDGER=R/f'analysis/v09_{args.candidate}_reviewed.json'
plan=json.loads(PLAN.read_text())
seen=json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
if args.action=='prepare':
    existing=set()
    for f in OUT.glob('sheet-*.json'):
        existing.update(map(tuple,json.loads(f.read_text())))
    entries=[]
    for tag,names in plan['images'].items():
        for n in names:
            f=R/'analysis'/tag/(n+'.png')
            if n not in seen.get(tag,[]) and (tag,n) not in existing and f.exists():
                entries.append((tag,n,f))
    start=len(list(OUT.glob('sheet-*.json')))
    for offset in range(0,len(entries),9):
        chunk=entries[offset:offset+9]
        im=Image.new('RGB',(1536,474*((len(chunk)+2)//3)),(40,40,40));d=ImageDraw.Draw(im)
        for i,(tag,n,f) in enumerate(chunk):
            x=i%3*512;y=i//3*474
            src=Image.open(f).convert('RGB').resize((512,448),Image.Resampling.NEAREST)
            im.paste(src,(x,y+26));d.text((x+4,y+5),tag.replace(f'v09_{args.candidate}_','')+'/'+n,fill='white')
        name=f'sheet-{start+offset//9:02}'
        im.save(OUT/(name+'.png'))
        (OUT/(name+'.json')).write_text(json.dumps([(t,n) for t,n,f in chunk],indent=2))
        print(name,[(t.replace(f'v09_{args.candidate}_',''),n) for t,n,f in chunk])
elif args.action=='record':
    for name in args.sheets:
        for tag,n in json.loads((OUT/(name+'.json')).read_text()):
            if n not in seen.setdefault(tag,[]):seen[tag].append(n)
    LEDGER.write_text(json.dumps(seen,indent=2))
    print('Recorded',sum(map(len,seen.values())),'viewed images')
elif args.action=='finish':
    missing=[(t,n) for t,names in plan['images'].items() for n in names if n not in seen.get(t,[])]
    assert not missing,missing
    assert set(seen)==set(plan['images'])
    plan['images']=seen
    (R/'analysis/v09_reviewed_images.json').write_text(json.dumps(plan,indent=2))
    print('Final reviewed manifest ready')
