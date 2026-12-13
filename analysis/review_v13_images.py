from pathlib import Path
from PIL import Image,ImageDraw
import json,sys,os
R=Path(__file__).resolve().parents[1]
tag=sys.argv[1]
prefix=os.environ.get('SW2_REVIEW_PREFIX','v13g')
paths=[]
for spec in sys.argv[2:]:
    route,names=spec.split(':',1)
    paths.extend(f'analysis/{prefix}_{route}/{n}.png' for n in names.split(','))
cols=3;w=512;h=472
sheet=Image.new('RGB',(cols*w,((len(paths)+cols-1)//cols)*h),'#202020')
d=ImageDraw.Draw(sheet)
for i,rel in enumerate(paths):
    im=Image.open(R/rel).convert('RGB')
    im=im.resize((512,448),Image.Resampling.NEAREST)
    x=(i%cols)*w;y=(i//cols)*h
    sheet.paste(im,(x,y+24));d.text((x+6,y+5),rel.replace('analysis/'+prefix+'_',''),fill='white')
dest=R/f'analysis/v13review_{tag}.png';sheet.save(dest)
(R/f'analysis/v13review_{tag}.json').write_text(json.dumps(paths,indent=2),'utf8')
print(dest)
