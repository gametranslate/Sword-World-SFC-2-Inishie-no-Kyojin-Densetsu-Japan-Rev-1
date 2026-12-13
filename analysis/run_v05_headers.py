"""Sequential, isolated v0.5 header probes. Select named runs; no live user-save writes."""
from pathlib import Path
import sys,json,shutil,hashlib,subprocess
R=Path(__file__).resolve().parents[1]
ROM=R/'build/SwordWorld2-English.sfc'
SHA='92641597905fdbb212c4847e24e5b8848a77e7a1'
assert hashlib.sha1(ROM.read_bytes()).hexdigest()==SHA
ONLY=set(sys.argv[1:]); PREFIX='SW2-v05-headers4'
def run(name,frames,spec,controller=None,save=None):
 if ONLY and name not in ONLY:return
 tag='v05_'+name+'4';rom=ROM.with_name(PREFIX+'-'+name+'.sfc')
 assert not rom.exists(),'Use a fresh run/basename; do not reuse prior test SRAM'
 shutil.copyfile(ROM,rom)
 if save is not None:
  data=save if isinstance(save,bytes) else (R/save).read_bytes()
  (R/f'tools/runtime/Saves/{rom.stem}.srm').write_bytes(data)
 controller=(controller or (R/spec.pop('instrument')).read_text('utf8') if spec.get('instrument') else controller) or ''
 controller+='\n'+(R/'analysis/v05_header_observer.lua').read_text('utf8')
 if controller:
  rel=f'analysis/{tag}_controller.lua';(R/rel).write_text(controller,'utf8');spec['instrument']=rel
 schedule=R/f'analysis/{tag}_schedule.json';schedule.write_text(json.dumps(spec),'utf8')
 p=subprocess.run([sys.executable,'-X','utf8','tools/probe.py',tag,str(frames),str(rom),str(schedule)],cwd=R,capture_output=True)
 assert p.returncode==0,p.stderr.decode(errors='replace')
 data=json.loads((R/f'analysis/{tag}/run.json').read_text());m=json.loads((R/f'analysis/{tag}/metrics.json').read_text())
 assert data['exit_code']==0 and data['sha1']==SHA and m['frames']==frames and m['initialized'] and m['overflow']==0,tag
 print(tag+' complete',flush=True)
def adapt(rel,checkpoint='v05_boot4'):
 o=json.loads((R/rel).read_text());o['load_state']=f'analysis/{checkpoint}/checkpoint.mss';return o
def text(rel):return (R/rel).read_text('utf8')
run('boot',3300,dict(input=[],save_at=3000),text('analysis/v04_boot_controller.lua'))
run('dice',2600,dict(input=[],load_state='analysis/v05_boot4/checkpoint.mss',save_at=2300),text('analysis/creation_dice_checks.lua')+'\n'+text('analysis/v04_numeric_observer.lua'))
run('skillbase',600,dict(load_state='analysis/v05_dice4/checkpoint.mss',input=[[100,100,1,'a']],save_at=400))
run('special',2300,dict(load_state='analysis/v05_skillbase4/checkpoint.mss',input=[[t,t,1,'down'] for t in [100,180,260,340,500,580,660]]+[[420,420,1,'right'],[740,740,1,'right'],[900,900,1,'a'],[1200,1200,1,'a'],[1600,1600,1,'a']]))
run('modehelp',1700,dict(load_state='analysis/v05_boot4/checkpoint.mss',input=[[100,100,1,'b'],[300,300,1,'down'],[400,400,1,'down'],[600,600,1,'a'],[900,900,1,'a'],[1300,1300,1,'b']]))
run('jobhelp',3600,dict(load_state='analysis/v05_skillbase4/checkpoint.mss',input=[],instrument='analysis/v04_jobhelp_controller.lua'))
run('help',1800,adapt('analysis/v03_help14_schedule.json'))
run('choices',4400,adapt('analysis/v03_final_choices_schedule.json'))
run('automatic',1900,dict(load_state='analysis/v05_boot4/checkpoint.mss',input=[[100,100,1,'b'],[300,300,1,'up'],[500,500,1,'a']]))
user='analysis/creation_v03_user_report/user-save.srm'
assert hashlib.sha1((R/user).read_bytes()).hexdigest()=='314c99ea7f6420f532249564d424c903f81eaba8'
run('copy',3300,dict(input=[]),text('analysis/v04_records_controller.lua')+'\n'+text('analysis/v04_record_observer.lua'),user)
run('erase',3500,dict(input=[]),text('analysis/v04_erase_controller.lua')+'\n'+text('analysis/v04_record_observer.lua'),user)
run('begin',1800,dict(input=[]),text('analysis/v03_reload_controller.lua').replace("elseif (phase=='main' or phase=='slot') and t>=150 and t<=165 then input.a=true end", "elseif phase=='main' and t>=150 and t<=165 then input.a=true end"),user)

run('empty',2400,dict(input=[]),text('analysis/v05_empty_controller.lua'),user)
run('copyoccupied',3300,dict(input=[]),text('analysis/v04_records_controller.lua').replace("[0x829856]='destination'", "[0x829856]='destination',[0x829881]='occupied_error'").replace("if t==200 then input.down=true elseif t==400 then input.b=true end", "if t==200 then input.a=true end"),user)
