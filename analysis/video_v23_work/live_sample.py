from pathlib import Path
import struct,subprocess,sys
w=Path(__file__).resolve().parent
out,ts,*files=sys.argv[1:]
items=[]
for name in files:
 p=w/name/'raw.avi'
 with p.open('rb') as f: head=f.read(500)
 if head[:4]==b'RIFF':items.append(name);continue
 buf=p.read_bytes()
 h=bytearray((w/'fightA/raw.avi').open('rb').read(500))
 struct.pack_into('<I',h,4,len(buf)-8);struct.pack_into('<I',h,492,len(buf)-496)
 sd=w/('preview_'+name);sd.mkdir(exist_ok=True)
 (sd/'raw.avi').write_bytes(h+buf[500:]);items.append(sd.name)
subprocess.run([sys.executable,str(w/'contact.py'),out,ts,*items],check=True)

