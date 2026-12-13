"""Create review contact sheets; this does NOT mark screenshots as reviewed."""
from pathlib import Path
import sys,json,hashlib
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[1]
args=sys.argv[1:];prefix='v11e'
if args and args[0]=='--prefix':prefix=args[1];args=args[2:]
out=R/'analysis'/(prefix+'_review');out.mkdir(exist_ok=True)
for tag in args:
    folder=R/'analysis'/(prefix+'_'+tag)
    files=[];seen=set()
    for p in sorted(folder.glob('*.png')):
        if not (p.stem.isdigit() or p.stem.startswith(('selected-','transition-','result-round','choice-no'))):continue
        if p.stem.isdigit() and int(p.stem)<(900 if tag in ('speed','display','battleoptions') else 200):continue
        im=Image.open(p).convert('RGB')
        area=im.crop((0,0,176,184)) if p.stem.startswith('transition-') else im
        h=hashlib.sha256(area.tobytes()).hexdigest()
        if h in seen:continue
        seen.add(h);files.append(p)
    for i in range(0,len(files),12):
        batch=files[i:i+12]
        im=Image.new('RGB',(1024,244*((len(batch)+3)//4)),'#808080');draw=ImageDraw.Draw(im)
        for j,p in enumerate(batch):
            x=j%4*256;y=j//4*244
            draw.text((x+3,y+2),tag+'/'+p.stem,fill='white');im.paste(Image.open(p),(x,y+20))
        stem=out/f'{tag}-{i//12}'
        im.save(stem.with_suffix('.png'))
        stem.with_suffix('.json').write_text(json.dumps([p.relative_to(R).as_posix() for p in batch]),'utf8')
    print(tag,len(files),'images', (len(files)+11)//12,'sheets')
