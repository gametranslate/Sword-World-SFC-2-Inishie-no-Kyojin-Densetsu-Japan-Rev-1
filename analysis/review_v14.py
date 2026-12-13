"""Create lossless screenshot contact sheets; review them before adding a ledger."""
from pathlib import Path
from PIL import Image,ImageDraw
import sys
R=Path(__file__).resolve().parents[1]
for arg in sys.argv[1:]:
    tag,frames=arg.split(':')
    names=frames.split(',')
    sheet=Image.new('RGB',(512*3,472*((len(names)+2)//3)),(42,42,42))
    draw=ImageDraw.Draw(sheet)
    for i,name in enumerate(names):
        p=R/'analysis'/tag/(name+'.png')
        im=Image.open(p).convert('RGB')
        im=im.resize((512,448),Image.Resampling.NEAREST)
        x=(i%3)*512;y=(i//3)*472
        draw.text((x+6,y+4),tag+' / '+name,fill='white')
        sheet.paste(im,(x,y+24))
    target=R/'analysis'/tag/'review-contact.png'
    sheet.save(target)
    print(target)
