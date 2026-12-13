from pathlib import Path
from PIL import Image,ImageDraw
import sys,hashlib,json
R=Path(__file__).resolve().parents[1]
tag=sys.argv[1]
paths=sorted((R/'analysis'/tag).glob('[0-9]*.png'))
if len(sys.argv)>2:
    paths=[R/'analysis'/tag/(s+'.png') for s in sys.argv[2:]]
seen=set();selected=[]
for p in paths:
    h=hashlib.sha256(p.read_bytes()).hexdigest()
    if h not in seen:selected.append(p);seen.add(h)
for i in range(0,len(selected),18):
    group=selected[i:i+18]
    canvas=Image.new('RGB',(768,248*((len(group)+2)//3)),(230,230,230))
    d=ImageDraw.Draw(canvas)
    for j,p in enumerate(group):
        x=j%3*256;y=j//3*248
        d.text((x+3,y+3),tag+'/'+p.stem,fill=(0,0,0))
        canvas.paste(Image.open(p).convert('RGB').resize((256,224),Image.Resampling.NEAREST),(x,y+24))
    out=R/'analysis'/f'{tag}_review_{i//18}.png'
    canvas.save(out);print(out)
(R/'analysis'/f'{tag}_review_selection.json').write_text(json.dumps([p.relative_to(R).as_posix() for p in selected]),'utf8')
