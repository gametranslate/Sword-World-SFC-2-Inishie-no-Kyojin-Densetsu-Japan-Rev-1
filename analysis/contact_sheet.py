from pathlib import Path
from PIL import Image,ImageDraw
import sys
R=Path(__file__).resolve().parents[1]
paths=[R/p for p in sys.argv[2:]]
canvas=Image.new('RGB',(1024,472*((len(paths)+1)//2)),(235,235,235))
d=ImageDraw.Draw(canvas)
for i,p in enumerate(paths):
    x=(i%2)*512;y=(i//2)*472
    d.text((x+4,y+4),p.parent.name+'/'+p.name,fill=(0,0,0))
    canvas.paste(Image.open(p).convert('RGB').resize((512,448),Image.Resampling.NEAREST),(x,y+24))
canvas.save(R/sys.argv[1])
