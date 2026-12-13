from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
import hashlib,json,os,re,subprocess,sys
from edit_list import CUTS
W=Path(__file__).resolve().parent; R=W.parents[1]; E=W/'edit';E.mkdir(exist_ok=True)
FPS=60.098811;RATE=30
FONT=Path('C:/Windows/Fonts')
def font(face,size):return ImageFont.truetype(str(FONT/face),size)
sans=lambda n:font('segoeui.ttf',n)
bold=lambda n:font('segoeuib.ttf',n)
serif=lambda n:font('cambria.ttc',n)
mono=lambda n:font('consola.ttf',n)
ink='#F4EEE0'; muted='#ABC0B8'; gold='#E5BF76'; rule='#405853'; bg='#132623'
def words(d,s,x,y,width,face,color,leading):
 line=''
 for word in s.split():
  more=(line+' '+word).strip()
  if line and d.textlength(more,font=face)>width:
   d.text((x,y),line,font=face,fill=color);line=word;y+=leading
  else:line=more
 if line:d.text((x,y),line,font=face,fill=color);y+=leading
 return y
def frame_art(i,c):
 name,start,end,title,sub,first,second,jp=c
 p=E/f'rail{i:02}.png'
 im=Image.new('RGBA',(1280,720),(0,0,0,0));d=ImageDraw.Draw(im)
 if jp:
  d.text((64,22),'SWORD WORLD SFC 2',font=bold(20),fill=gold)
  d.text((64,49),title,font=serif(46),fill=ink)
  for x,label in [(64,'BEFORE  /  JAPANESE'),(704,'AFTER  /  ENGLISH v0.23')]:
   d.text((x,113),label,font=bold(18),fill=muted)
   d.rectangle((x-2,145,x+513,596),outline=rule,width=2)
  d.line((64,621,1215,621),fill=rule,width=1)
  assert words(d,first,64,639,1153,sans(24),ink,32)<=716,(i,first)
 else:
  d.rectangle((22,22,793,697),outline=rule,width=2)
  x=830;wid=416
  d.text((x,39),'SWORD WORLD SFC 2',font=bold(20),fill=gold)
  d.text((x,78),'English patch   /   v0.23',font=mono(18),fill=muted)
  d.line((x,125,1246,125),fill=rule,width=1)
  y=words(d,title,x,144,wid,serif(47),ink,53)
  y=words(d,sub,x,y+12,wid,bold(23),gold,31)+18
  y=words(d,first,x,y,wid,sans(22),ink,31)
  if second:y=words(d,second,x,y+16,wid,sans(21),muted,30)
  assert y<=590,(i,y)
  d.line((x,606,1246,606),fill=rule,width=1)
  battle=(W/name/'take.json').is_file() and json.loads((W/name/'take.json').read_text())['scene']=='battle'
  d.text((x,623),'LATEST ACTION' if battle else 'LOCATION' if name=='guild_en' else 'MENU',font=bold(15),fill=gold)
  if not battle:d.text((x,649),"Mages' Guild" if name=='guild_en' else 'Options  /  Battle Mode',font=sans(24),fill=ink)
 im.save(p)
def stamp(s):
 h,m=divmod(int(round(s*100)),360000);m,cs=divmod(m,6000);sec,cs=divmod(cs,100);return f'{h}:{m:02}:{sec:02}.{cs:02}'
def telemetry(i,c):
 name,start,end,*_=c
 lines=['[Script Info]','ScriptType: v4.00+','PlayResX: 1280','PlayResY: 720','[V4+ Styles]','Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding','Style: Cue,Segoe UI,26,&H00E0EEF4,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1','[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
 events=[]
 roster={0x66f:'Awkz',0x6a1:'Cynthia',0x6d3:'Plum',0x705:'Gaius'}
 # Raw fixture tags predate our readback of the native text. $8F:C725
 # calls the dodge string; $8F:C779 dispatches the damage-result text.
 labels={'start battle':'Battle begins','attack':'Attack','damage':'Dodge','dodge':'Damage result','round':'Next round','endA':'Battle ends','endB':'Battle ends'}
 for l in (W/name/'route.log').read_text('utf8').splitlines():
  match=re.match(r'(\d+) (.+)$',l)
  if not match:continue
  t=int(match[1])/FPS;raw=match[2];label=labels.get(raw)
  if raw.startswith('actor menu '):label='Choose a command / '+roster.get(int(raw.split()[-1]),'Party member')
  if label and t<end:events.append((t,label))
 for n,(t,s) in enumerate(events):
  nxt=events[n+1][0] if n+1<len(events) else end
  a=max(t,start);b=min(nxt,end)
  if b-a>.16:lines.append(f'Dialogue: 0,{stamp(a-start)},{stamp(b-start)},Cue,,0,0,0,,{{\\pos(830,646)}}{s}')
 p=E/f'events{i:02}.ass';p.write_text('\n'.join(lines),'utf-8-sig')
 return len(lines)>12
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(i):
 c=CUTS[i];name,start,end,title,sub,first,second,jp=c
 dur=end-start;frame_art(i,c)
 out=E/f'part{i:02}.mkv';tmp=E/f'part{i:02}.working.mkv'
 args=['ffmpeg','-nostdin','-v','error','-y','-filter_complex_threads','1','-ss',str(start),'-i',str(W/name/'raw.avi')]
 if jp:args+=['-ss',str(start),'-i',str(W/jp/'raw.avi')]
 args+=['-i',f'rail{i:02}.png']
 if jp:
  video='[0:v]fps=30,crop=256:224:0:7,scale=512:448:flags=neighbor,setsar=1,pad=1280:720:704:147:color=0x132623[base];[1:v]fps=30,crop=256:224:0:7,scale=512:448:flags=neighbor,setsar=1[jp];[base][jp]overlay=64:147:shortest=1[pair];[pair][2:v]overlay=0:0'
 else:
  video='[0:v]fps=30,crop=256:224:0:7,scale=768:672:flags=neighbor,setsar=1,pad=1280:720:24:24:color=0x132623[base];[base][1:v]overlay=0:0'
  if telemetry(i,c):video+=f',ass=events{i:02}.ass'
 video+=',format=yuv420p[v]'
 # Each scene is encoded to a whole number of video frames and PCM samples.
 args+=['-filter_complex',video,'-map','[v]','-map','0:a:0','-t',str(dur),'-c:v','libx264','-threads','3','-preset','veryfast','-crf','18','-g','120','-c:a','pcm_s16le','-ar','48000','-ac','2','-af','asetpts=PTS-STARTPTS',str(tmp)]
 with (E/f'encode{i:02}.log').open('wb') as log:
  subprocess.run(args,cwd=E,check=True,stdout=log,stderr=log)
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(tmp)]))
 assert abs(float(probe['format']['duration'])-dur)<.06
 assert [s['codec_name'] for s in probe['streams']]==['h264','pcm_s16le']
 os.replace(tmp,out);print(i,title,dur,flush=True)
def mux():
 total=0;metadata=[';FFMETADATA1','title=Sword World SFC 2 | Battle Guide and Japanese-English Comparison','comment=Game footage and audio captured in Mesen. Arena battles use a test entry point on a copy of the save.'];edits=[]
 for i,c in enumerate(CUTS):
  src,a,b,title,*rest=c;dur=b-a
  metadata+=['[CHAPTER]','TIMEBASE=1/1000',f'START={total*1000}',f'END={(total+dur)*1000}',f'title={title}']
  edits.append(dict(start=total,duration=dur,chapter=title,source=src,source_in=a,source_out=b,pair=c[-1]))
  total+=dur
 assert total>=1200
 (E/'chapters.txt').write_text('\n'.join(metadata)+'\n','utf8')
 (E/'timeline.txt').write_text(''.join(f"file 'part{i:02}.mkv'\n" for i in range(len(CUTS))),'ascii')
 target=R/'handoff/SwordWorld2-v0.23-Gameplay-JP-ENG.mp4';pending=E/'feature.mp4'
 subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','timeline.txt','-f','ffmetadata','-i','chapters.txt','-map','0:v:0','-map','0:a:0','-map_metadata','1','-map_chapters','1','-c:v','copy','-c:a','aac','-b:a','176k','-movflags','+faststart',str(pending)],cwd=E,check=True)
 data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-show_chapters','-of','json',str(pending)]))
 v,a=data['streams'][:2];assert len(data['chapters'])==len(CUTS) and abs(float(data['format']['duration'])-total)<.15 and int(v['nb_frames'])==total*RATE and abs(float(v['duration'])-float(a['duration']))<.12
 os.replace(pending,target)
 (E/'timeline.json').write_text(json.dumps(dict(duration=total,frames=int(v['nb_frames']),sha256=digest(target),segments=edits),indent=2,ensure_ascii=False),'utf8')
 print(target,total,target.stat().st_size,flush=True)
if __name__=='__main__':
 if len(sys.argv)>1:
  for i in map(int,sys.argv[1:]):run(i)
 else:
  for i,c in enumerate(CUTS):frame_art(i,c)
  with ThreadPoolExecutor(3) as pool:list(pool.map(run,range(len(CUTS))))
  mux()

