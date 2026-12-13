from pathlib import Path
import json, subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
def run(tag,frames,spec,basename='SW2-V03T-CREATE'):
    schedule=ROOT/f'analysis/{tag}_schedule.json';schedule.write_text(json.dumps(spec),'utf8')
    rom=ROOT/f'analysis/v03_candidate20/{basename}.sfc'
    p=subprocess.run([sys.executable,'-X','utf8','tools/probe.py',tag,str(frames),str(rom),str(schedule)],cwd=ROOT,capture_output=True)
    assert p.returncode==0,p.stderr.decode(errors='replace')
    record=json.loads((ROOT/f'analysis/{tag}/run.json').read_text());assert record['exit_code']==0,record
    print(tag+' finished',flush=True)
run('v03_hudstress20',2400,dict(input=[],instrument='analysis/v03_stress_controller.lua'),'SW2-V03T-STRESS')
run('v03_reloadfinal20',4000,dict(input=[],instrument='analysis/v03_reload_controller.lua'),'SW2-V03T-RELOAD')
run('v03_modehelp20',1600,dict(load_state='analysis/v03_boot20/checkpoint.mss',input=[[100,100,1,'b'],[300,300,1,'down'],[500,500,1,'a'],[800,800,1,'a'],[1100,1100,1,'b']]))
run('v03_skillcheckpoint20',450,dict(load_state='analysis/v03_dice20/checkpoint.mss',input=[[100,100,1,'a']],save_at=400))
run('v03_skillhelp20',4000,dict(load_state='analysis/v03_skillcheckpoint20/checkpoint.mss',input=[[100,800,100,'down'],[1000,1000,1,'a'],[1300,3400,300,'a'],[3700,3700,1,'b']]))
