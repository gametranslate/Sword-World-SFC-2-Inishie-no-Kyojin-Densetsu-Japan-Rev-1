"""Prepare contact sheets for completed creation routes not yet reviewed."""
from pathlib import Path
from PIL import Image,ImageDraw
import hashlib,json,sys
R=Path(__file__).resolve().parents[1];prefix=sys.argv[1];batch=sys.argv[2]
ledger=json.loads((R/'reports/v18_reviewed_images.json').read_text('utf8'))
all_paths=[];tags=[]
for s in range(2):
 for r in range(6):
  for mode in ['boot','dice']:
   tag=f'{prefix}_{mode}_s{s}r{r}';folder=R/'analysis'/tag
   if tag in ledger or not (folder/'run.json').is_file():continue
   stems=['04400'] if mode=='boot' else ['00600','00700','result-round-1','result-round-2']
   paths=[folder/(n+'.png') for n in stems]
   assert all(p.is_file() for p in paths),tag
   rels=[p.relative_to(R).as_posix() for p in paths]
   (R/f'analysis/{tag}_review_selection.json').write_text(json.dumps(rels),'utf8')
   all_paths.extend(paths);tags.append(tag)
for i in range(0,len(all_paths),18):
 group=all_paths[i:i+18];canvas=Image.new('RGB',(768,248*((len(group)+2)//3)),(230,230,230));d=ImageDraw.Draw(canvas)
 for j,p in enumerate(group):
  x=j%3*256;y=j//3*248
  d.text((x+3,y+3),p.parent.name+'/'+p.stem,fill=(0,0,0))
  canvas.paste(Image.open(p).convert('RGB'),(x,y+24))
 path=R/f'analysis/{prefix}_matrix_{batch}_{i//18}.png';canvas.save(path);print(path)
(R/f'analysis/{prefix}_matrix_{batch}_tags.json').write_text(json.dumps(tags),'utf8')
