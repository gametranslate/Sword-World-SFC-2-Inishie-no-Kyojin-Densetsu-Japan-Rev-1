from settings import *
import io,json,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
FONT=Path(sys.argv[3])
def face(n):return ImageFont.truetype(str(FONT),n)
screen={
 'title':('guild_en',9), 'dialogue':('talk_en',51), 'battle-mode':('settings',49),
 'harbor':('talk_en',31), 'creation':('fresh',3000), 'guild':('guild_en',48)}
captured={}
for label,(take,t) in screen.items():
    if take=='fresh':
        shot=Image.open(R/f'analysis/qa23_fresh_v1/{t:05}.png').convert('RGB')
        assert shot.size==(256,224)
    else:
        path=R/'analysis/video_v23_work'/take
        info=json.loads((path/'take.json').read_text())
        assert info['rom_sha1']=='2f5344ca08fad9d8acbd49f45eb0a8b01b610e28' and info['scene'] in ('guild','talk','options')
        data=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(path/'raw.avi'),'-frames:v','1','-vf','crop=256:224:0:7','-f','image2pipe','-vcodec','png','-'])
        shot=Image.open(io.BytesIO(data)).convert('RGB')
    captured[label]=shot
    shot.resize((512,448),Image.Resampling.NEAREST).save(P/'media'/f'sw2-english-patch-{label}.png')
ink=(22,35,58);blue=(26,111,224);gold=(255,194,51)
src=Image.open(T/'2_patch_post/media/oni-english-patch-featured.png').convert('RGB')
# Retain the template's CTA, header, borders and shadows. Clear its game text on the original 24 px grid.
for y in range(90,498):
    for x in range(36,814 if y<292 else 550):
        src.putpixel((x,y),(33,118,230) if x%24==0 or y%24==0 else blue)
draw=ImageDraw.Draw(src)
for y,t in [(103,'Sword World'),(168,'SFC 2')]:
    draw.text((62,y+4),t,font=face(42),fill=ink);draw.text((58,y),t,font=face(42),fill='white')
draw.text((58,244),'ENGLISH PATCH v0.23',font=face(29),fill=gold)
for i,t in enumerate(['Party commands','Four speech styles','Battle log','Guilds and shops']):
    draw.text((62,314+42*i),'+ '+t,font=face(18),fill='white')
# Paint the backmost shot first, then restore the overlapping foreground frame.
for label,x,y,w in [('title',820,44,320),('battle-mode',900,371,256),('dialogue',560,300,320)]:
    if label=='dialogue':
        draw.rectangle((554,294,886,586),fill=ink)
    src.paste(captured[label].resize((w,w*7//8),Image.Resampling.NEAREST),(x,y))
src.save(P/'media/sw2-english-patch-featured.png')
for (key,*_),label,sub in zip(PAGES,['harbor','harbor','guild','battle-mode','guild'],['English patch and guides','27 scenarios','Save at the forks','Commands and defense','Prices in Gamel']):
    og=Image.open(T/'1_guide/og/og-oni-walkthrough.png').convert('RGB')
    draw=ImageDraw.Draw(og)
    draw.rectangle((534,130,1185,508),fill=blue)
    # The reference image well is square. Letterbox gameplay to retain the complete native frame.
    draw.rectangle((46,76,505,535),fill=ink)
    shot=captured[label].resize((460,402),Image.Resampling.NEAREST)
    og.paste(shot,(46,104))
    for y,t in [(144,'Sword World'),(211,'SFC 2')]:
        draw.text((541,y+3),t,font=face(42),fill=ink);draw.text((538,y),t,font=face(42),fill='white')
    title=next(p[3] for p in PAGES if p[0]==key)
    draw.text((538,295),title,font=face(min(28,630//len(title))),fill=gold)
    draw.text((540,384),sub,font=face(20),fill='white')
    og.save(G/'og'/f'og-sw2-{key}.png')
(D/'screenshots.json').write_text(json.dumps(screen,indent=2),'utf8')
