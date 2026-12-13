"""Sequential exact-build HUD regressions; private save fixture is not packaged."""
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
        rel=f'analysis/{tag}_controller.lua'
        (R/rel).write_text(controller,'utf8');spec['instrument']=rel
    schedule=R/f'analysis/{tag}_schedule.json';schedule.write_text(json.dumps(spec),'utf8')
    p=subprocess.run([sys.executable,'-X','utf8','tools/probe.py',tag,str(frames),str(rom),str(schedule)],cwd=R,capture_output=True)
    assert p.returncode==0,p.stderr.decode(errors='replace')
    data=json.loads((R/f'analysis/{tag}/run.json').read_text())
    m=json.loads((R/f'analysis/{tag}/metrics.json').read_text())
    assert data['exit_code']==0 and data['sha1']==SHA and m['frames']==frames and m['initialized'] and m['overflow']==0,tag
    log=(R/f'analysis/{tag}/log.txt').read_text(errors='replace')
    assert not any(x in log for x in ['stack traceback','Script error','Lua error','assertion failed']),tag
    print(tag+' complete '+SHA,flush=True)
user='analysis/creation_v03_user_report/user-save.srm'
assert hashlib.sha1((R/user).read_bytes()).hexdigest()=='314c99ea7f6420f532249564d424c903f81eaba8'
run('field',2500,dict(input=[],save_at=2300),text('analysis/v03_reload_controller.lua'),user)
state=f'analysis/{PREFIX}_field/checkpoint.mss'
run('stress',2600,dict(input=[],save_at=2500),text('analysis/v03_reload_controller.lua')+'\n'+text('analysis/v07_field_stress.lua'),user)
stress=f'analysis/{PREFIX}_stress/checkpoint.mss'
# The 44/44 boundary fixture exceeds this character's real maxima. Native
# follower updates restore saved HP/MP during walking; use legitimate values
# for the pixel-stability route and keep 44/44 for the separate clipping test.
party=text('analysis/v07_field_stress.lua')
party=party.replace('emu.write(base+0x10,44,emu.memType.snesMemory)','')
party=party.replace('emu.write(base+0x11,44,emu.memType.snesMemory)','')
party=party.replace('"hp":44,"mp":44','"hp":21,"mp":19')
run('stresswalkbase',2600,dict(input=[],save_at=2500),text('analysis/v03_reload_controller.lua')+'\n'+party,user)
walking_party=f'analysis/{PREFIX}_stresswalkbase/checkpoint.mss'
walk=[]
for start in [100,600,1100,1600]:
    walk.extend([[start,start+15,1,'right'],[start+50,start+80,1,'left'],[start+140,start+170,1,'right'],[start+220,start+235,1,'left']])
vertical=[]
for start in [100,600,1100,1600]:
    vertical.extend([[start,start+29,1,'up'],[start+100,start+129,1,'down']])
observer=text('analysis/v08_movement_observer.lua')
for name,checkpoint,events in [('walk',state,walk),('vertical',state,vertical),('stablepartywalk',walking_party,walk)]:
    run(name,2100,dict(load_state=checkpoint,input=events),observer)
run('menu',2100,dict(load_state=state,input=[[100,100,1,'x'],[350,350,1,'right'],[550,550,1,'down'],[750,750,1,'down'],[950,950,1,'left'],[1150,1150,1,'up'],[1350,1350,1,'up'],[1550,1550,1,'a']]))
run('examine',1100,dict(load_state=state,input=[[100,100,1,'a'],[500,500,1,'a']]))
run('stressmenu',1500,dict(load_state=stress,input=[[100,100,1,'x'],[350,350,1,'right'],[550,550,1,'down'],[750,750,1,'down'],[950,950,1,'b']]))
run('stressreturn',2100,dict(load_state=stress,input=[[100,100,1,'a'],[500,500,1,'a'],[1000,1000,1,'a'],[1500,1500,1,'b']]),observer)
run('npcreturn7',3400,dict(load_state=state,input=[[100,259,1,'up'],[400,400,1,'a'],[1600,1600,1,'a'],[1800,1800,1,'a'],[2000,2000,1,'b'],[2400,2400,1,'a'],[2700,2700,1,'b'],[3100,3100,1,'a']]))
run('begin',1900,dict(input=[]),text('analysis/v03_reload_controller.lua').replace("(phase=='main' or phase=='slot')", "phase=='main'"),user)
for name,buttons in [('items',[]),('statusreturn',['right']),('systemreturn',['right','down']),('optionsreturn',['right','down','down']),('magicreturn',['down']),('equipmentreturn',['down','down'])]:
    events=[[100,100,1,'x']]+[[300+i*150,300+i*150,1,b] for i,b in enumerate(buttons)]+[[850,850,1,'a'],[1700,1700,1,'b'],[1950,1950,1,'b']]
    run(name,2300,dict(load_state=state,input=events))
