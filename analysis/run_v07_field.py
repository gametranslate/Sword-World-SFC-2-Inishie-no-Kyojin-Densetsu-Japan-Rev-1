from pathlib import Path
import sys,json,shutil,hashlib,subprocess
R=Path(__file__).resolve().parents[1];ROM=R/'build/SwordWorld2-English.sfc'
PREFIX=sys.argv[1];ONLY=set(sys.argv[2:]);SHA=hashlib.sha1(ROM.read_bytes()).hexdigest()
def text(rel):return (R/rel).read_text('utf8')
def run(name,frames,spec,controller='',save=None):
 if ONLY and name not in ONLY:return
 tag=PREFIX+'_'+name;rom=ROM.with_name('SW2-'+tag+'.sfc');assert not rom.exists(),tag
 shutil.copyfile(ROM,rom)
 if save:shutil.copyfile(R/save,R/f'tools/runtime/Saves/{rom.stem}.srm')
 if controller:
  rel=f'analysis/{tag}_controller.lua';(R/rel).write_text(controller,'utf8');spec['instrument']=rel
 schedule=R/f'analysis/{tag}_schedule.json';schedule.write_text(json.dumps(spec),'utf8')
 p=subprocess.run([sys.executable,'-X','utf8','tools/probe.py',tag,str(frames),str(rom),str(schedule)],cwd=R,capture_output=True)
 assert p.returncode==0,p.stderr.decode(errors='replace')
 data=json.loads((R/f'analysis/{tag}/run.json').read_text());m=json.loads((R/f'analysis/{tag}/metrics.json').read_text())
 assert data['exit_code']==0 and data['sha1']==SHA and m['frames']==frames and m['initialized'] and m['overflow']==0,tag
 log=(R/f'analysis/{tag}/log.txt').read_text(errors='replace');assert not any(x in log for x in ['stack traceback','Script error','Lua error','assertion failed']),tag
 print(tag+' complete '+SHA,flush=True)
user='analysis/creation_v03_user_report/user-save.srm'
assert hashlib.sha1((R/user).read_bytes()).hexdigest()=='314c99ea7f6420f532249564d424c903f81eaba8'
run('field',2500,dict(input=[],save_at=2300),text('analysis/v03_reload_controller.lua'),user)
state=f'analysis/{PREFIX}_field/checkpoint.mss'
run('menu',2100,dict(load_state=state,input=[[100,100,1,'x'],[350,350,1,'right'],[550,550,1,'down'],[750,750,1,'down'],[950,950,1,'left'],[1150,1150,1,'up'],[1350,1350,1,'up'],[1550,1550,1,'a']],save_at=1800))
run('examine',1100,dict(load_state=state,input=[[100,100,1,'a'],[500,500,1,'a']]))
for name,buttons in [('status',['right']),('system',['right','down']),('options',['right','down','down']),('magic',['down']),('equipment',['down','down'])]:
 events=[[100,100,1,'x']]+[[300+i*150,300+i*150,1,b] for i,b in enumerate(buttons)]+[[850,850,1,'a']]
 run(name,1600,dict(load_state=state,input=events))
run('boot',3300,dict(input=[],save_at=3000),text('analysis/v04_boot_controller.lua'))
run('dice',2800,dict(input=[],load_state=f'analysis/{PREFIX}_boot/checkpoint.mss',save_at=2500),text('analysis/creation_dice_checks.lua')+'\n'+text('analysis/v04_numeric_observer.lua')+'\n'+text('analysis/v06_manual_observer.lua'))
run('diceverify',2800,dict(input=[],load_state=f'analysis/{PREFIX}_boot/checkpoint.mss'),text('analysis/creation_dice_checks.lua')+'\n'+text('analysis/v07_dice_background_observer.lua'))

run('talk',1800,dict(load_state=state,input=[[100,131,1,'right'],[220,283,1,'up'],[500,500,1,'a'],[800,800,1,'a']],save_at=1500))

run('border',1300,dict(load_state=state,input=[[100,100,1,'x'],[300,300,1,'right'],[850,850,1,'a']]),text('analysis/v07_border_observer.lua'))
run('stress',2600,dict(input=[],save_at=2500),text('analysis/v03_reload_controller.lua')+'\n'+text('analysis/v07_field_stress.lua'),user)
run('stressmenu',1500,dict(load_state=f'analysis/{PREFIX}_stress/checkpoint.mss',input=[[100,100,1,'x'],[350,350,1,'right'],[550,550,1,'down'],[750,750,1,'down'],[950,950,1,'b']]))
run('stressexamine',1500,dict(load_state=f'analysis/{PREFIX}_stress/checkpoint.mss',input=[[100,100,1,'a'],[500,500,1,'a']]))
run('stressreturn',2100,dict(load_state=f'analysis/{PREFIX}_stress/checkpoint.mss',input=[[100,100,1,'a'],[500,500,1,'a'],[1000,1000,1,'a'],[1500,1500,1,'b']]))
run('npc',1800,dict(load_state=state,input=[[100,115,1,'right'],[220,247,1,'up'],[500,500,1,'a']],save_at=1600))

run('border2',1300,dict(load_state=state,input=[[100,100,1,'x'],[300,300,1,'right'],[850,850,1,'a']]),text('analysis/v07_border_observer.lua'))

run('begin',1900,dict(input=[]),text('analysis/v03_reload_controller.lua').replace("(phase=='main' or phase=='slot')", "phase=='main'"),user)
run('npc2',1800,dict(load_state=state,input=[[100,115,1,'right'],[220,247,1,'up'],[350,350,1,'left'],[500,500,1,'b']],save_at=1600))
run('npc3',1500,dict(load_state=state,input=[[100,115,1,'right'],[220,247,1,'up'],[300,300,1,'right'],[310,310,1,'a']],save_at=1400))
run('npc4',1500,dict(load_state=state,input=[[100,115,1,'right'],[220,275,1,'up'],[285,285,1,'a']],save_at=1400))
for name,buttons in [('items',[]),('statusreturn',['right']),('systemreturn',['right','down']),('optionsreturn',['right','down','down']),('magicreturn',['down']),('equipmentreturn',['down','down'])]:
 events=[[100,100,1,'x']]+[[300+i*150,300+i*150,1,b] for i,b in enumerate(buttons)]+[[850,850,1,'a'],[1700,1700,1,'b'],[1950,1950,1,'b']]
 run(name,2300,dict(load_state=state,input=events))
