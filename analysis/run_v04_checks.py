"""Sequential, isolated v0.4 probes. Select named runs; no live user-save writes."""
from pathlib import Path
import sys,json,shutil,hashlib,subprocess
R=Path(__file__).resolve().parents[1]
ROM=R/'analysis/v04_candidate5/SwordWorld2-English.sfc'
SHA='d3046295e95329557e2fc5e060389cb9079f40af'
assert hashlib.sha1(ROM.read_bytes()).hexdigest()==SHA
ONLY=set(sys.argv[1:]); PREFIX='SW2-v04-r5b'
def run(name,frames,spec,controller=None,save=None):
 if ONLY and name not in ONLY:return
 tag='v04_'+name+'5b';rom=ROM.with_name(PREFIX+'-'+name+'.sfc')
 assert not rom.exists(),'Use a fresh run/basename; do not reuse prior test SRAM'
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
 print(tag+' complete',flush=True)
def adapt(rel,checkpoint='v04_boot5'):
 o=json.loads((R/rel).read_text());o['load_state']=f'analysis/{checkpoint}/checkpoint.mss';return o
def text(rel):return (R/rel).read_text('utf8')
observer=text('analysis/v04_record_observer.lua')
user='analysis/creation_v03_user_report/user-save.srm'
if not (R/user).exists():
 shutil.copyfile((Path.home()/'Documents/MesenCE/Saves/SwordWorld2-English.srm'),R/user)
run('records',3300,dict(input=[]),text('analysis/v04_records_controller.lua')+observer,user)
copy=text('analysis/v04_records_controller.lua')
copy=copy.replace("if (t>=200 and t<=230) or (t>=500 and t<=530) then input.down=true elseif t>=800 and t<=830 then input.up=true elseif t==1100 then input.a=true end", "if t==1100 then input.a=true end")
copy=copy.replace("if t==200 then input.down=true elseif t==400 then input.b=true end", "if t==200 or t==350 then input.down=true elseif t==500 then input.a=true end")
copy+="\nlocal copies=0\nemu.addMemoryCallback(function() copies=copies+1;local f=assert(io.open(out..'copy_checks.json','w'));f:write('{\"copies\":'..copies..'}');f:close() end,emu.callbackType.exec,0x82D86A)\n"
run('copy',3300,dict(input=[]),copy+observer,user)
for action in ['no','yes','cancel']:
 c=text('analysis/v04_erase_controller.lua')
 if action=='yes':c=c.replace('if t==400 then input.down=true elseif t==600 then input.a=true end','if t==600 then input.a=true end')
 if action=='cancel':c=c.replace('if t==400 then input.down=true elseif t==600 then input.a=true end','if t==600 then input.b=true end')
 run('erase_'+action,3500,dict(input=[]),c+observer,user)
stress=text('analysis/v03_stress_controller.lua').replace('0x665+i*2,0x99','0x665+i*2,0x94')
data=(R/user).read_bytes();data=data[:0xA00]*3+data[0x1E00:]
run('stress',3000,dict(input=[]),stress+observer,data)
run('finish',4000,adapt('analysis/v03_finish14_schedule.json','v04_dice5'))
run('reload',4000,dict(input=[],instrument='analysis/v03_reload_controller.lua'),save=f'tools/runtime/Saves/{PREFIX}-finish.srm')
run('help',1800,adapt('analysis/v03_help14_schedule.json'))
run('moneyalias',3200,adapt('analysis/v03_final_moneyalias_schedule.json'))
run('choices',4400,adapt('analysis/v03_final_choices_schedule.json'))
run('modehelp',1700,dict(load_state='analysis/v04_boot5/checkpoint.mss',input=[[100,100,1,'b'],[300,300,1,'down'],[400,400,1,'down'],[600,600,1,'a'],[900,900,1,'a'],[1300,1300,1,'b']]))
run('skillhelp',4000,dict(load_state='analysis/v04_skills5/checkpoint.mss',input=[[100,600,100,'down'],[800,800,1,'a'],[1100,3200,300,'a'],[3500,3500,1,'b']]))
run('intro',6800,dict(input=[]))
