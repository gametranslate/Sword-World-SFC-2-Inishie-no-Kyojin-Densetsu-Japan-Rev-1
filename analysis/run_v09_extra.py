"""Sequential field menu/creation QA. Test-only WRAM fixtures, never live saves."""
from pathlib import Path
import sys,json,shutil,hashlib,subprocess
R=Path(__file__).resolve().parents[1]
ROM=R/'build/SwordWorld2-English.sfc'
PREFIX=sys.argv[1];ONLY=set(sys.argv[2:]);SHA=hashlib.sha1(ROM.read_bytes()).hexdigest()
def text(rel):return (R/rel).read_text('utf8')
def run(name,frames,spec,controller='',save=None):
 if ONLY and name not in ONLY:return
 tag=PREFIX+'_'+name;rom=ROM.with_name('SW2-'+tag+'.sfc')
 assert not rom.exists(),tag
 shutil.copyfile(ROM,rom)
 if save:shutil.copyfile(R/save,R/f'tools/runtime/Saves/{rom.stem}.srm')
 if controller:
  rel=f'analysis/{tag}_controller.lua';(R/rel).write_text(controller,'utf8');spec['instrument']=rel
 schedule=R/f'analysis/{tag}_schedule.json';schedule.write_text(json.dumps(spec),'utf8')
 p=subprocess.run([sys.executable,'-X','utf8','tools/probe.py',tag,str(frames),str(rom),str(schedule)],cwd=R,capture_output=True)
 assert p.returncode==0,p.stderr.decode(errors='replace')
 data=json.loads((R/f'analysis/{tag}/run.json').read_text());m=json.loads((R/f'analysis/{tag}/metrics.json').read_text())
 assert data['exit_code']==0 and data['sha1']==SHA and m['frames']==frames and m['initialized'] and m['overflow']==0,tag
 log=(R/f'analysis/{tag}/log.txt').read_text(errors='replace')
 assert not any(x in log for x in ['stack traceback','Script error','Lua error','assertion failed']),tag
 print(tag+' complete '+SHA,flush=True)
def events(xs):return [[f,f,1,b] for f,b in xs]
state=f'analysis/{PREFIX}_field/checkpoint.mss'
user='analysis/creation_v03_user_report/user-save.srm'
observer=text('analysis/v09_observer.lua')
numeric=text('analysis/v09_numeric_observer.lua')
transactions=text('analysis/v09_transaction_observer.lua')
run('field',2500,dict(input=[],save_at=2300),text('analysis/v03_reload_controller.lua'),user)
inv=text('analysis/v09_inventory_fixture.lua')
base=[(100,'x'),(300,'down'),(450,'down'),(650,'a'),(1000,'a')]
run('inventory',6500,dict(load_state=state,input=events(base+[(1300,'a')]+[(f,'down') for f in range(1600,3600,150)]+[(3800,'a'),(4200,'a'),(4500,'a'),(4800,'down'),(5100,'a'),(5500,'a'),(5900,'b'),(6200,'b')])),inv+observer+numeric+transactions)
for name,slot in [('onehand',1),('shield',2),('armor',3),('accessory',4),('accessory2',5),('accessory3',6)]:
 run(name,3800,dict(load_state=state,input=events(base+[(1200+100*i,'down') for i in range(slot)]+[(1750,'a'),(2100,'down'),(2400,'down'),(2700,'a'),(3100,'a'),(3450,'b')])),inv+observer+numeric+transactions)
run('signed',2700,dict(load_state=state,input=events([(100,'x'),(300,'down'),(450,'down'),(650,'a'),(1100,'b'),(1400,'up'),(1550,'up'),(1700,'right'),(1900,'a'),(2400,'b')])),text('analysis/v09_signed_fixture.lua')+observer+numeric)
run('overview2',2600,dict(load_state=state,input=events(base+[(1300,'down'),(1450,'down'),(1600,'down'),(1750,'down'),(1900,'down'),(2050,'down'),(2250,'b')])),text('analysis/v09_overview_fixture.lua')+observer+numeric)
run('partybase',2600,dict(input=[],save_at=2500),text('analysis/v03_reload_controller.lua')+text('analysis/v07_field_stress.lua'),user)
run('actors',3000,dict(load_state=f'analysis/{PREFIX}_partybase/checkpoint.mss',input=events([(100,'x'),(300,'right'),(500,'a'),(850,'down'),(1050,'down'),(1250,'down'),(1450,'down'),(1650,'down'),(1850,'right'),(2150,'up'),(2450,'left'),(2750,'b')])),observer+numeric)
run('saveyes',3500,dict(load_state=state,input=events([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(1000,'a'),(1400,'a'),(2000,'a'),(2600,'b')]),save_at=3300),observer)
run('reload',2500,dict(input=[],save_at=2300),text('analysis/v03_reload_controller.lua'),f'tools/runtime/Saves/SW2-{PREFIX}_saveyes.srm')
run('saveno',2600,dict(load_state=state,input=events([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(1000,'a'),(1400,'down'),(1700,'a'),(2200,'b')])),observer)
for name,steps in [('formation',1),('history',2),('discard',3),('syshelp',4)]:
 seq=[(100,'x'),(300,'right'),(450,'down'),(650,'a')]+[(900+i*130,'down') for i in range(steps)]+[(1600,'a'),(2100,'b'),(2400,'b')]
 run(name,2700,dict(load_state=state,input=events(seq)),observer)
run('boot',3300,dict(input=[],save_at=3000),text('analysis/v04_boot_controller.lua'))
run('dice',2800,dict(input=[],load_state=f'analysis/{PREFIX}_boot/checkpoint.mss',save_at=2500),text('analysis/creation_dice_checks.lua')+numeric+text('analysis/v06_manual_observer.lua'))
run('skillbase',600,dict(load_state=f'analysis/{PREFIX}_dice/checkpoint.mss',input=events([(100,'a')]),save_at=400))
run('skills',2100,dict(load_state=f'analysis/{PREFIX}_skillbase/checkpoint.mss',input=events([(100,'right'),(250,'right'),(400,'left'),(550,'left'),(700,'down'),(800,'right'),(950,'left'),(1100,'down'),(1200,'right'),(1350,'left'),(1500,'down'),(1600,'right'),(1750,'left')])),numeric+text('analysis/v06_skill_observer.lua'))
