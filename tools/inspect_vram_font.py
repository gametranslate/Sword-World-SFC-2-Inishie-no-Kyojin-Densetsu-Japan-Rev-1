from pathlib import Path
from PIL import Image,ImageDraw
import sys
p=Path(sys.argv[1]);v=p.read_bytes()
im=Image.new('RGB',(320,640),(50,65,80));d=ImageDraw.Draw(im)
pal=[(0,0,0),(45,60,75),(0,0,0),(255,255,255)]
for tile in range(512):
    x=(tile%16)*20;y=(tile//16)*20
    for row in range(8):
        a,b=v[0xc000+tile*16+row*2:0xc000+tile*16+row*2+2]
        for col in range(8):
            c=((a>>(7-col))&1)|(((b>>(7-col))&1)<<1)
            im.putpixel((x+col,y+row),pal[c])
    d.text((x,y+8),f'{tile:03x}',fill='yellow',font_size=7)
im.resize((640,1280),Image.Resampling.NEAREST).save(p.parent/'font_tiles.png')
