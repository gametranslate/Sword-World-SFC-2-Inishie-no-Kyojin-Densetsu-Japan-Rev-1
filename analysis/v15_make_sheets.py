from pathlib import Path
import hashlib,json,sys
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[1]
dest=R/'analysis/v15_extra_review';dest.mkdir(exist_ok=True)
manifest={}
for tag in sys.argv[1:]:
 seen=set();chosen=[]
 for p in sorted((R/'analysis'/tag).glob('*.png')):
  im=Image.open(p).convert('RGB');h=hashlib.sha256(im.tobytes()).hexdigest()
  if h not in seen:seen.add(h);chosen.append(p)
 manifest[tag]=[p.stem for p in chosen]
 for start in range(0,len(chosen),12):
  page=Image.new('RGB',(4*256,3*244),(35,35,35));d=ImageDraw.Draw(page)
  for i,p in enumerate(chosen[start:start+12]):
   im=Image.open(p).convert('RGB');im.thumbnail((256,224))
   x=i%4*256;y=i//4*244;page.paste(im,(x,y+20));d.text((x+3,y+3),p.stem,fill='white')
  page.save(dest/f'{tag}-{start//12}.png')
 (dest/(tag+'.json')).write_text(json.dumps(manifest[tag]),'utf8')
 print(tag,len(chosen))
