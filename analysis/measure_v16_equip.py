from pathlib import Path
from PIL import Image, ImageDraw
import json
R=Path(__file__).resolve().parents[1]
report={}
panels=[]
for tag in ['v16old_equipmulti','v16j_equipmulti']:
    measurements=[]
    for start in [1900,2300,2700,3100]:
        paths=[R/f'analysis/{tag}/frame-{n:05d}.png' for n in range(start-2,start+171)]
        # Header excludes the independently blinking party/list cursors.
        crops=[Image.open(p).convert('RGB').crop((8,8,175,79)).tobytes() for p in paths]
        final=crops[-1]
        last_wrong=max((i for i,v in enumerate(crops) if v!=final),default=-1)
        stable=start-2+last_wrong+1
        measurements.append(dict(input_frame=start,complete_frame=stable,latency_frames=stable-start,
            latency_ms=round((stable-start)*1000/60,1),header_roi=[8,8,175,79],
            method='First frame identical to settled final header for the entire remaining capture window'))
        changed=[0]+[i for i in range(1,len(crops)) if crops[i]!=crops[i-1]]
        for i in changed:
            panels.append((tag,paths[i]))
    report[tag]=measurements
out=R/'reports/equip_latency_v16.json'
out.write_text(json.dumps(report,indent=2),'utf8')
for k,v in report.items():print(k,[(a['input_frame'],a['latency_frames']) for a in v])
for base in range(0,len(panels),18):
    group=panels[base:base+18]
    canvas=Image.new('RGB',(768,248*((len(group)+2)//3)),(230,230,230));d=ImageDraw.Draw(canvas)
    for j,(tag,p) in enumerate(group):
        x=j%3*256;y=j//3*248
        d.text((x+2,y+2),tag+'/'+p.stem,fill='black')
        canvas.paste(Image.open(p).convert('RGB'),(x,y+24))
    canvas.save(R/f'analysis/equip_v16_transitions_{base//18}.png')
(R/'analysis/equip_v16_transition_selection.json').write_text(json.dumps([p.relative_to(R).as_posix() for _,p in panels]),'utf8')
