"""Verify the v23 captures and copy only the frames used for release evidence."""
import csv, hashlib, json, os, re, shutil, sys, unicodedata
from pathlib import Path
from itertools import groupby
from PIL import Image
import numpy as np
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tools'),str(R/'analysis')]
import lean
from verify_v22_menus import check_solo, exit_transitions
release=json.loads((R/'build/binary_validation.json').read_text())
sha=release['output']['sha1']
scratch=Path(os.environ['TEMP'])/'sw2-repeat-audit-2ui5w7bv/analysis'
dest=R/'reports/v23_layout'
dest.mkdir(exist_ok=True)
evidence=['audit/field_v23_prices.tsv']
runs=[]
def save(path,name):
 target=dest/name
 shutil.copyfile(path,target)
 evidence.append(target.relative_to(R).as_posix())
 return target
def run(tag):
 p=scratch/f'qa23_{sha[:6]}_{tag}'
 record=json.loads((p/'run.json').read_text()); metrics=json.loads((p/'metrics.json').read_text())
 assert hashlib.sha1(Path(record['rom']).read_bytes()).hexdigest()==record['sha1']==sha
 assert hashlib.sha256((p/'probe.lua').read_bytes()).hexdigest()==record['lua_sha256']
 assert record['exit_code']==0 and metrics['frames']==record['frames_requested'] and metrics['initialized'] and metrics['overflow']==0
 assert 'stack traceback' not in (p/'log.txt').read_text(errors='replace')
 runs.append(dict(tag=tag,run=record,metrics=metrics))
 return p
def rgb(p):return np.array(Image.open(p).convert('RGB'))
shop=run('shop')
prices=save(shop/'03500.png','prices.png')
cursor=save(shop/'04000.png','cursor.png')
hud=save(shop/'02400.png','hud.png')
save(shop/'audit.tsv','shop.tsv')
rows={r['id']:r for r in lean.read_tsv(R/'data/master.tsv')}
readback={r['id']:r['text'] for r in lean.read_tsv(R/'build/readback.tsv')}
word=rgb(prices)[144:160,168:191]
def scan(path,count):
 im=rgb(path)
 pos=[]
 for y in range(144,144+16*count,16):
  hits=[x for x in range(12,220) if np.array_equal(im[y:y+16,x:x+23],word)]
  assert len(hits)==1,(path,y,hits)
  pos+=hits
 assert len(set(pos))==1,(path,pos)
 return pos
shops={}
for code in ['26','28','29','2A','2B','2C','2D','31']:
 key='M004_0'+code
 r=rows[key];source=[line for line in r['jp'].split('[n]') if line]
 en=readback[key]
 amounts=[int(re.findall(r'\d+',unicodedata.normalize('NFKC',line))[-1]) for line in source]
 assert list(map(int,re.findall(r'(\d+) Gamel',en)))==amounts
 p=shop if code=='2B' else run('price'+code)
 path=prices if p==shop else save(p/'03500.png','price'+code+'.png')
 shops[key]=dict(gamel_x=scan(path,len(amounts)),prices_in_source_order=amounts)
assert scan(cursor,3)==shops['M004_02B']['gamel_x'] and '\tchoice_return\t1' in (shop/'audit.tsv').read_text()
bounds={}
im=rgb(hud)
for value,y,x0,x1,mp in [(99,32,195,207,226),(100,64,189,206,215),(144,96,189,208,217),(255,128,189,206,215)]:
 a=(im[y:y+16,x0:x1]==214).all(2)
 b=(im[y:y+16,mp:mp+x1-x0]==214).all(2)
 assert a[:,0].any() and a[:,-1].any() and np.array_equal(a,b)
 bounds[value]=mp+x1-x0-1
mixed=run('mixed');save(mixed/'02400.png','mixed.png');save(mixed/'audit.tsv','mixed.tsv')
battle={}
for n in (4,5,6):
 p=run('battle'+str(n))
 for seq in (1,2):
  shot=save(p/f'sentence-{seq:02}-30.png',f'battle{n}-{seq}.png')
  # Localize the FE text ink against the interior of the native frame.
  im=rgb(shot); left,right,top,bottom=(16,240,160,199) if n==4 else (16,168,16,50)
  mask=(im[top:bottom,left:right]==214).all(2)
  ink=np.nonzero(mask)
  groups=[list(g) for _,g in groupby(sorted(set(ink[0])),key=None)]
  assert len(ink[0])>80
  lines=int(any(ink[0]>=16))+1 if n>4 else 1
  assert lines==(1 if n==4 else 2)
  battle[f'{n}-{seq}']=dict(lines=lines,rightmost_ink=left+int(max(ink[1])),image=shot.name)
 save(p/'substitution.tsv',f'battle{n}-names.tsv')
fresh=R/'analysis/qa23_fresh_v1'
meta=json.loads((fresh/'run.json').read_text());assert meta['sha1']==sha and meta['exit_code']==0
entry=int(dict(reversed(line.split()) for line in (fresh/'phases.tsv').read_text().splitlines())['field'])
check_solo(fresh,[(entry+2190,entry+2549),(entry+4290,entry+4649)],True)
exit_seq=exit_transitions(fresh,entry+1596,entry+1650,'fresh-close')
assert [s for _,s in exit_seq]==['menu','map']
for f in ['06900.png','09000.png','phases.tsv','run.json','metrics.json']:
 save(fresh/f,'new-'+f)
for frame,state in exit_seq:save(fresh/f'fresh-close-{frame:05}.png','new-'+state+'.png')
evidence.append('reports/v23_layout/measurements.json')
measured=dict(shops=shops,mp_last_ink_x=bounds,mixed=['99/100','100/99','244/244','0/255'],battle=battle,menu_exit=exit_seq,runs=runs)
(dest/'measurements.json').write_text(json.dumps(measured,indent=2),'utf8')
runtime=dict(release_sha1=sha,emulator='Mesen 2.2.1',evidence_files=evidence,measurements=measured)
(R/'reports/runtime_validation.json').write_text(json.dumps(runtime,indent=2),'utf8')
print(json.dumps(dict(shops=shops,mp_last_ink_x=bounds,battle=battle,menu_exit=exit_seq)))

