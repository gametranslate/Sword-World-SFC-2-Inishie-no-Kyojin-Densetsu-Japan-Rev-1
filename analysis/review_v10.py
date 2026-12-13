"""Contact sheets of emulator output for visual inspection, no source image edits."""
from pathlib import Path
from PIL import Image,ImageDraw
import sys
R=Path(__file__).resolve().parents[1]
tag=sys.argv[1];names=sys.argv[2:]
if not names:names=[p.stem for p in sorted((R/'analysis'/tag).glob('selected-*.png'))]
dest=R/'analysis/v10_review';dest.mkdir(exist_ok=True)
for offset in range(0,len(names),6):
 group=names[offset:offset+6];sheet=Image.new('RGB',(768,244*((len(group)+2)//3)),(15,15,15));d=ImageDraw.Draw(sheet)
 for i,name in enumerate(group):
  x=(i%3)*256;y=(i//3)*244
  d.text((x+4,y+2),tag+'/'+name,fill='white')
  im=Image.open(R/'analysis'/tag/(name+'.png')).convert('RGB')
  assert im.size==(256,224)
  sheet.paste(im,(x,y+20))
 p=dest/f'{tag}-{offset//6}.png';sheet.resize((sheet.width*2,sheet.height*2),Image.Resampling.NEAREST).save(p)
 print(p)
