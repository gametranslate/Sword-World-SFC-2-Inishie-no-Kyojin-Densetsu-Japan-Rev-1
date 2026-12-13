"""Make labeled, nearest-neighbor QA sheets; this never marks images reviewed."""
from pathlib import Path
from PIL import Image,ImageDraw
import sys,json
R=Path(__file__).resolve().parents[1]
prefix=sys.argv[1];tags=sys.argv[2:]
dest=R/'analysis'/f'{prefix}_review';dest.mkdir(exist_ok=True)
for tag in tags:
 folder=R/'analysis'/f'{prefix}_{tag}'
 assert (folder/'run.json').is_file(),tag
 paths=[p for p in sorted(folder.glob('*.png')) if p.stem.isdigit() and (int(p.stem)%100==0 or int(p.stem)%100==60)]
 assert paths,tag
 for offset in range(0,len(paths),9):
  group=paths[offset:offset+9]
  sheet=Image.new('RGB',(3*512,((len(group)+2)//3)*472),'#444444')
  draw=ImageDraw.Draw(sheet)
  for i,p in enumerate(group):
   x=i%3*512;y=i//3*472
   draw.text((x+5,y+4),tag+' / '+p.stem,fill='white')
   im=Image.open(p).convert('RGB');assert im.size==(256,224),im.size
   sheet.paste(im.resize((512,448),Image.Resampling.NEAREST),(x,y+24))
  target=dest/f'{tag}_{offset//9+1:02}.png';sheet.save(target)
  (target.with_suffix('.json')).write_text(json.dumps([p.relative_to(R).as_posix() for p in group]),'utf8')
  print(target)
