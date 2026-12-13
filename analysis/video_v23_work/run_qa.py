from pathlib import Path
import sys,subprocess,shutil,json,hashlib
R=Path.cwd(); E=R/'reports/v23_layout';E.mkdir(exist_ok=True)
temp=Path.home()/'AppData/Local/Temp'
W=temp/'sw2-repeat-audit-2ui5w7bv'; old=temp/'sw2-audit-5c8d91650c814e22aa9d7c94dd5aa251'
rom=R/'build/SwordWorld2-English.sfc';sha=hashlib.sha1(rom.read_bytes()).hexdigest()
def run(short,instrument,spec,frames,save=None):
 tag='qa23_'+sha[:6]+'_'+short
 path=W/'build'/(tag+'.sfc'); shutil.copyfile(rom,path)
 if save:shutil.copyfile(save,W/'tools/runtime/Saves'/(tag+'.srm'))
 lua=W/'analysis'/(tag+'.lua'); lua.write_text(instrument,'utf8')
 spec['instrument']=lua.as_posix()
 cfg=W/'analysis'/(tag+'.json');cfg.write_text(json.dumps(spec))
 probe=W/'analysis'/tag
 if not (probe/'metrics.json').exists():
  subprocess.run([sys.executable,'-X','utf8','tools/probe.py',tag,str(frames),str(path),str(cfg)],cwd=W,check=True,stdout=subprocess.DEVNULL)
 run=json.loads((probe/'run.json').read_text())
 assert run['sha1']==sha and run['exit_code']==0,(short,run)
 assert 'stack traceback' not in (probe/'log.txt').read_text(errors='replace')
 metrics=json.loads((probe/'metrics.json').read_text());assert metrics['frames']==frames and not metrics['overflow']
 print(short,'OK',flush=True)
 return probe
def buttons(xs):return [[f,f+4,1,b] for f,b in xs]
native=(R/'handoff/four_step_v22/recheck/recheck_v22/instrument.lua').read_text('utf8')
fixture=R/'analysis/v18_baseline/live.srm'
panel=run('shop',native,{'input':buttons([(2300,'x'),(2500,'b'),(2800,'x'),(3000,'a'),(3900,'down'),(4200,'a')])},4400,fixture)
for f,n in [('02400.png','hud.png'),('03500.png','prices.png'),('04000.png','cursor.png'),('audit.tsv','shop.tsv')]:shutil.copyfile(panel/f,E/n)
field=run('dungeon',(R/'analysis/v11f_field_controller.lua').read_text('utf8'),{'input':[],'save_at':2300},2450,old/'tools/runtime/Saves/SW2-ring4audit_field.srm')
for slots in [4,5,6]:
 lua=(old/'analysis'/f'ring4audit_playergiantCapture{slots}_controller.lua').read_text('utf8')
 battle=run('battle'+str(slots),lua,{'input':buttons([(100,'x'),(300,'a')]),'load_state':(field/'checkpoint.mss').as_posix()},1850)
 for seq in [1,2]:
  shutil.copyfile(battle/f'sentence-{seq:02}-50.png',E/f'battle{slots}-{seq}.png')
for n,count in [(0x26,3),(0x28,2),(0x29,3),(0x2A,3),(0x2C,4),(0x2D,2),(0x31,2)]:
 lua=native.replace('0x2B,m','0x%02X,m'%n).replace('0x20,3,m','0x20,%d,m'%count)
 shop=run('price%02X'%n,lua,{'input':buttons([(2300,'x'),(2500,'b'),(2800,'x'),(3000,'a')])},3550,fixture)
 shutil.copyfile(shop/'03500.png',E/('price%02X.png'%n))

