"""Sequential same-hash creation probes. ROM/SRAM are isolated by fresh run names."""
from pathlib import Path
import sys,json,shutil,hashlib,subprocess
R=Path(__file__).resolve().parents[1]
ROM=R/'build/SwordWorld2-English.sfc'
SHA='0cb0d82cd214d092fc87d384e7387d18ed305f46'
assert hashlib.sha1(ROM.read_bytes()).hexdigest()==SHA
ONLY=set(sys.argv[1:]);PREFIX='SW2-v06-c7';TAG='v06_c7_'
def text(rel):return (R/rel).read_text('utf8')
def run(name,frames,spec,controller='',save=None):
 if ONLY and name not in ONLY:return
 tag=TAG+name;rom=ROM.with_name(PREFIX+'-'+name+'.sfc')
 assert not rom.exists(),'Use a fresh run/basename'
 shutil.copyfile(ROM,rom)
 if save is not None:
  data=save if isinstance(save,bytes) else (R/save).read_bytes()
  (R/f'tools/runtime/Saves/{rom.stem}.srm').write_bytes(data)
 if controller:
  rel=f'analysis/{tag}_controller.lua';(R/rel).write_text(controller,'utf8');spec['instrument']=rel
 schedule=R/f'analysis/{tag}_schedule.json';schedule.write_text(json.dumps(spec),'utf8')
 p=subprocess.run([sys.executable,'-X','utf8','tools/probe.py',tag,str(frames),str(rom),str(schedule)],cwd=R,capture_output=True)
 assert p.returncode==0,p.stderr.decode(errors='replace')
 data=json.loads((R/f'analysis/{tag}/run.json').read_text());m=json.loads((R/f'analysis/{tag}/metrics.json').read_text())
 assert data['exit_code']==0 and data['sha1']==SHA and m['frames']==frames and m['initialized'] and m['overflow']==0,tag
 log=(R/f'analysis/{tag}/log.txt').read_text(errors='replace')
 assert not any(x in log for x in ['stack traceback','Script error','Lua error','assertion failed']),tag
 print(tag+' complete',flush=True)
run('boot',3300,dict(input=[],save_at=3000),text('analysis/v04_boot_controller.lua'))
run('dice',2800,dict(input=[],load_state='analysis/v06_c7_boot/checkpoint.mss',save_at=2500),text('analysis/creation_dice_checks.lua')+'\n'+text('analysis/v04_numeric_observer.lua')+'\n'+text('analysis/v06_manual_observer.lua'))
run('skillbase',600,dict(load_state='analysis/v06_c7_dice/checkpoint.mss',input=[[100,100,1,'a']],save_at=400))
run('skills',2100,dict(load_state='analysis/v06_c7_skillbase/checkpoint.mss',input=[[100,100,1,'right'],[250,250,1,'right'],[400,400,1,'left'],[550,550,1,'left'],[700,700,1,'down'],[800,800,1,'right'],[950,950,1,'left'],[1100,1100,1,'down'],[1200,1200,1,'right'],[1350,1350,1,'left'],[1500,1500,1,'down'],[1600,1600,1,'right'],[1750,1750,1,'left']]),text('analysis/v04_numeric_observer.lua')+'\n'+text('analysis/v06_skill_observer.lua'))
user='analysis/creation_v03_user_report/user-save.srm'
assert hashlib.sha1((R/user).read_bytes()).hexdigest()=='314c99ea7f6420f532249564d424c903f81eaba8'
run('copy',3300,dict(input=[]),text('analysis/v04_records_controller.lua')+'\n'+text('analysis/v04_record_observer.lua'),user)
run('erase',3500,dict(input=[]),text('analysis/v04_erase_controller.lua')+'\n'+text('analysis/v04_record_observer.lua'),user)
run('begin',1800,dict(input=[]),text('analysis/v03_reload_controller.lua').replace("elseif (phase=='main' or phase=='slot') and t>=150 and t<=165 then input.a=true end", "elseif phase=='main' and t>=150 and t<=165 then input.a=true end"),user)
run('create',2100,dict(input=[]),text('analysis/v03_stress_controller.lua').split('-- Synthetic rendering stress only:')[0]+'\n'+text('analysis/v04_record_observer.lua'),user)
run('jobhelp',3600,dict(load_state='analysis/v06_c7_skillbase/checkpoint.mss',input=[]),text('analysis/v04_jobhelp_controller.lua'))

observer=text('analysis/v04_record_observer.lua')
copy=text('analysis/v04_records_controller.lua').replace("if (t>=200 and t<=230) or (t>=500 and t<=530) then input.down=true elseif t>=800 and t<=830 then input.up=true elseif t==1100 then input.a=true end", "if t==1100 then input.a=true end")
copy=copy.replace("if t==200 then input.down=true elseif t==400 then input.b=true end", "if t==200 or t==350 then input.down=true elseif t==500 then input.a=true end")
run('copyyes',3300,dict(input=[]),copy+observer,user)
run('eraseyes',3200,dict(input=[]),text('analysis/v04_erase_controller.lua').replace('if t==400 then input.down=true elseif t==600 then input.a=true end','if t==600 then input.a=true end')+observer,user)
run('erasecancel',3200,dict(input=[]),text('analysis/v04_erase_controller.lua').replace('if t==400 then input.down=true elseif t==600 then input.a=true end','if t==600 then input.b=true end')+observer,user)
save=bytearray((R/user).read_bytes())
for slot in range(3):save[slot*0xA00:(slot+1)*0xA00]=save[:0xA00]
run('stress',2400,dict(input=[]),text('analysis/v03_stress_controller.lua')+observer,bytes(save))
run('finish',4000,dict(load_state='analysis/v06_c7_dice/checkpoint.mss',input=[[100,100,1,'a'],[500,500,1,'a'],[1000,1000,1,'a'],[1500,1500,1,'a'],[2000,2000,1,'b'],[2300,2300,1,'up'],[2600,2600,1,'a'],[3000,3000,1,'a']],save_at=3700),text('analysis/creation_save_guard.lua')+observer)
run('reload',4000,dict(input=[]),text('analysis/v03_reload_controller.lua'),save=f'tools/runtime/Saves/{PREFIX}-finish.srm')

run('wide',2400,dict(input=[]),text('analysis/v03_stress_controller.lua').replace('0x99,emu.memType','0x94,emu.memType').replace(',99,emu.memType',',44,emu.memType')+observer,bytes(save))
