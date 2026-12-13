from pathlib import Path
from collections import Counter
import hashlib, json, re, subprocess, sys
import numpy as np
from PIL import Image,ImageDraw
from edit_list import CUTS
W=Path(__file__).resolve().parent;R=W.parents[1]
p=R/'handoff/SwordWorld2-v0.23-Gameplay-JP-ENG.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-show_format','-of','json',str(p)]))
v,a=probe['streams'][:2];total=sum(c[2]-c[1] for c in CUTS)
assert float(v['duration'])>=1200 and int(v['nb_frames'])==30*total
assert a['codec_name']=='aac' and v['codec_name']=='h264' and v['width']==1280 and v['height']==720
assert len(probe['chapters'])==len(CUTS) and int(a['channels'])==2
# Decode the entire movie and retain one small frame per second.
raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-i',str(p),'-map','0:v:0','-vf','fps=1,scale=320:180','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
sample=np.frombuffer(raw,np.uint8).reshape(-1,180,320,3)
pcm=np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(p),'-map','0:a:0','-ar','8000','-ac','1','-f','s16le','pipe:1']),np.int16)
end=0;combat=0;pairs=0;checks=[];spans={}
o=Image.new('RGB',(5*320,6*202));draw=ImageDraw.Draw(o)
for i,c in enumerate(CUTS):
 n,start,stop,title,_,_,_,jp=c;dur=stop-start;t=end;end+=dur
 take=json.loads((W/n/'take.json').read_text())
 assert take['rom_sha1']=='2f5344ca08fad9d8acbd49f45eb0a8b01b610e28'
 if jp:
  before=json.loads((W/jp/'take.json').read_text())
  assert before['rom_sha1']=='a90412a32828fdf02968bf7b1f2efd57453ef031' and before['source_save_sha256']==take['source_save_sha256'];pairs+=1
 if take['scene']=='battle':combat+=dur
 assert all(stop<=low or start>=high for low,high in spans.get(n,[]))
 spans.setdefault(n,[]).append((start,stop))
 imgs=sample[t:end,36:145,18:142] if jp else sample[t:end,8:173,8:194]
 assert len(imgs)==dur
 dark=(imgs.max(3)<13).mean((1,2))>.97
 assert dark.sum()<=2,(i,dark.sum())
 differences=np.abs(imgs[1:].astype(np.int16)-imgs[:-1]).sum(3)
 changed=(differences>15).mean((1,2))
 assert np.count_nonzero(changed>.002)>=min(3,dur-1),(i,title)
 cut_pcm=pcm[t*8000:end*8000].astype(float)
 rms=float(np.sqrt(np.mean(cut_pcm**2)));assert rms>75,(title,rms)
 checks.append(dict(chapter=title,from_sec=t,to_sec=end,audio_rms_dbfs=round(20*np.log10(rms/32768),1),motion_seconds=int((changed>.002).sum()),dark_samples=int(dark.sum())))
 idx=t+dur//2
 o.paste(Image.fromarray(sample[idx]),((i%5)*320,(i//5)*202));draw.text(((i%5)*320,(i//5)*202+181),f'{i+1} | {idx//60:02d}:{idx%60:02d}',fill='white')
o.save(W/'edit/final-contact.jpg',quality=93)
assert combat>total*.7 and pairs>=3
result=dict(name=p.name,duration_seconds=total,combat_seconds=combat,comparisons=pairs,video_frames=int(v['nb_frames']),video=v['codec_name'],audio=a['codec_name'],file_bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),full_decode='PASS',chapters=checks)
(W/'edit/verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),'utf8')
print(json.dumps({k:v for k,v in result.items() if k!='chapters'}))

