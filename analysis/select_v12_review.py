"""Create selected QA sheets and sidecars. Never records a visual review."""
from pathlib import Path
from PIL import Image, ImageDraw
import json, sys
R=Path(__file__).resolve().parents[1]
P=sys.argv[1]
SELECTION={
 'field':[800,1100,1500,2300],
 'innwalk':[200,400,700,1200],
 'level':[1000,1300,1600,1900,2300],
 'status':[800,1300,1700,2300],
 'help':[1700,2200,2500,3000,3300,3500,3800],
 'helpother':[1700,2300,3300,4000],
 'sound':[1500,2200,2300,2500],
 'stayno':[600,800,1100,1500],
 'stayyes':[600,900,1500],
 'staycancel':[600,900,1500],
 'levelbuy':[1700,2300,2700,3500,4000,4200],
 'partybase':[1100,1800,2300,2500],
 'partymenu':[200,600,1000,1600,1800,2000],
 'purchase':[1800,2100,2500,3400,3800,4100,4900],
 'skillno':[2000,2300,2600,3000],
 'abilitycancel':[2100,2400,2800,3000],
 'examinecancel':[200,800,1000],
 'magic':[600,1000,1500,1900],
 'equipment':[800,1200,1800,2200,2600,3000],
 'save':[1100,1600,2000,2200,2800],
 'walk':[100,400,700],
 'boot':[800,1000,1300,1700,1800,2000,2100,2300,2600],
 'dice':[400,700,1200,1500,2100,2600],
 'skillbase':[200,400],
 'creation_skills':[100,300,500,900,1300,1500,1700,1800,2000],
}
dest=R/'analysis'/f'{P}_selected';dest.mkdir(exist_ok=True)
for tag,frames in SELECTION.items():
 folder=R/'analysis'/f'{P}_{tag}'
 if not (folder/'run.json').exists():continue
 paths=[folder/f'{f:05}.png' for f in frames]
 assert all(p.is_file() for p in paths),tag
 target=dest/f'{tag}.png'
 if target.exists():continue
 sheet=Image.new('RGB',(1536,((len(paths)+2)//3)*472),'#444444')
 draw=ImageDraw.Draw(sheet)
 for i,p in enumerate(paths):
  x=i%3*512;y=i//3*472
  draw.text((x+5,y+4),f'{tag} / {p.stem}',fill='white')
  im=Image.open(p).convert('RGB');assert im.size==(256,224)
  sheet.paste(im.resize((512,448),Image.Resampling.NEAREST),(x,y+24))
 sheet.save(target)
 target.with_suffix('.json').write_text(json.dumps([p.relative_to(R).as_posix() for p in paths]),'utf8')
 print(tag)
