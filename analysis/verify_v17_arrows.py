"""Image-level baseline and whole-glyph regression after changing values."""
from pathlib import Path
from PIL import Image
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];tag=sys.argv[1]
shape=['........']*4+['.#.#....','.#.##...','.#.###..','.#.####.','.#.###..','.#.##...','.#.#....']+['........']*5
proof=[]
for frame in ('02400','02800','03200','03600'):
 p=R/f'analysis/{tag}/{frame}.png';im=Image.open(p).convert('RGB')
 for row in (48,64):
  actual=[''.join('#' if im.getpixel((x,y))==(214,214,214) else '.' for x in range(152,160)) for y in range(row,row+16)]
  assert actual==shape,(frame,row,actual)
  ys=[y for y in range(row,row+16) for x in range(136,152) if im.getpixel((x,y))==(214,214,214)]
  assert ys and min(ys)==row+3 and max(ys)==row+11,(frame,row,ys)
 proof.append(dict(frame=frame,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),right_arrows='whole silhouette at FE center',digit_y=[3,11],arrow_y=[4,10]))
run=json.loads((R/f'analysis/{tag}/run.json').read_text('utf8'))
out=dict(status='PASS',rom_sha1=run['sha1'],tag=tag,checks=proof,scope='Two Enchant Weapon rows before/after increase, decrease and row navigation; sampled frames only.')
prefix=tag.rsplit('_',1)[0]
related=[]
for frame in ('02800','03100'):
 p=R/f'analysis/{prefix}_dagger/{frame}.png'
 if not p.exists():continue
 same=json.loads((p.parent/'run.json').read_text('utf8'))
 assert same['sha1']==run['sha1']
 im=Image.open(p).convert('RGB')
 actual=[''.join('#' if im.getpixel((x,y))==(214,214,214) else '.' for x in range(144,152)) for y in range(48,64)]
 assert actual==shape,(p,actual)
 ys=[y for y in range(48,64) for x in range(128,144) if im.getpixel((x,y))==(214,214,214)]
 assert min(ys)==51 and max(ys)==59,(p,ys)
 related.append(dict(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),scope='Strength before/after increment, complete right arrow centered on full FE value'))
out['related_checks']=related
(R/'reports/arrow_v17_assertions.json').write_text(json.dumps(out,indent=2),'utf8')
print('PASS: complete arrows, centered on FE digits, intact after value changes')
