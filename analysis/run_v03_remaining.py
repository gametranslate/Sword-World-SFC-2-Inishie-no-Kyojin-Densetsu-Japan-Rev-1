from pathlib import Path
import json, shutil, subprocess, sys
ROOT=Path(__file__).resolve().parents[1]
candidate=ROOT/'analysis/v03_candidate20'
rom=candidate/'SwordWorld2-English.sfc'
def schedule(old,new,**kwargs):
    data=json.loads((ROOT/old).read_text('utf8'));data.update(kwargs)
    (ROOT/new).write_text(json.dumps(data),'utf8');return new
def run(tag,frames,spec,basename='SW2-V03T-CREATE'):
    target=candidate/(basename+'.sfc')
    if not target.exists():shutil.copyfile(rom,target)
    p=subprocess.run([sys.executable,'-X','utf8','tools/probe.py',tag,str(frames),str(target),spec],cwd=ROOT,capture_output=True)
    if p.returncode:raise RuntimeError(p.stdout.decode(errors='replace')+p.stderr.decode(errors='replace'))
    record=json.loads((ROOT/'analysis'/tag/'run.json').read_text())
    assert record['exit_code']==0,record
    print(tag+' finished',flush=True)
for name in ['LIST','ERASE']:
    shutil.copyfile(ROOT/'analysis/creation_v03_user_report/user-save.srm',ROOT/f'tools/runtime/Saves/SW2-V03T-{name}.srm')
run('v03_slots20',2400,'analysis/v03_slots_schedule.json','SW2-V03T-LIST')
run('v03_erase20',2400,'analysis/v03_erase_schedule.json','SW2-V03T-ERASE')
run('v03_intro20',6800,'analysis/v03_intro_schedule.json','SW2-V03T-INTRO')
run('v03_help20',1800,schedule('analysis/v03_help14_schedule.json','analysis/v03_help20_schedule.json',load_state='analysis/v03_boot20/checkpoint.mss',save_at=1700))
run('v03_choices20',4400,schedule('analysis/create_qa_choices_schedule.json','analysis/v03_choices20_schedule.json',load_state='analysis/v03_boot20/checkpoint.mss'))
run('v03_racehelp20',5500,schedule('analysis/create_qa_race_help_schedule.json','analysis/v03_racehelp20_schedule.json',load_state='analysis/v03_boot20/checkpoint.mss'))
