from PIL import Image,ImageDraw
from pathlib import Path
import subprocess,io,sys
from concurrent.futures import ThreadPoolExecutor
w=Path(__file__).resolve().parent
out,ts,*files=sys.argv[1:]; ts=list(map(float,ts.split(',')))
o=Image.new('RGB',(256*len(ts),258*len(files)));d=ImageDraw.Draw(o)
def get(item):
 j,n,i,t=item
 p=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',str(w/n/'raw.avi'),'-frames:v','1','-f','image2pipe','-vcodec','png','-threads','1','pipe:1'],capture_output=True)
 return j,n,i,t,p.stdout
with ThreadPoolExecutor(5) as ex:
 for j,n,i,t,data in ex.map(get,[(j,n,i,t) for j,n in enumerate(files) for i,t in enumerate(ts)]):
  if data:o.paste(Image.open(io.BytesIO(data)).resize((256,239)),(i*256,j*258))
  d.text((i*256,j*258+239),n+' '+str(t),fill='white')
o.save(w/out)

