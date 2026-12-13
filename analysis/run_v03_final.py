"""Sequential final-ROM creation regression probes; never use user SRAM directly."""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
ROM=ROOT/'build/SwordWorld2-English.sfc'
OUT=ROOT/'analysis/v03_final';OUT.mkdir(exist_ok=True)
PREFIX='SW2-V03-R23'
ONLY=set(sys.argv[1:])
assert hashlib.sha1(ROM.read_bytes()).hexdigest()==json.loads((ROOT/'build/binary_validation.json').read_text())['output']['sha1']
def run(tag,frames,spec,kind='CREATE',sram=None):
    if ONLY and tag.removeprefix('v03_final_') not in ONLY:return
    rom=OUT/f'{PREFIX}-{kind}.sfc'
    if not rom.exists():shutil.copyfile(ROM,rom)
    assert rom.read_bytes()==ROM.read_bytes()
    if sram:shutil.copyfile(ROOT/sram,ROOT/f'tools/runtime/Saves/{rom.stem}.srm')
    schedule=ROOT/f'analysis/{tag}_schedule.json';schedule.write_text(json.dumps(spec),'utf8')
    p=subprocess.run([sys.executable,'-X','utf8','tools/probe.py',tag,str(frames),str(rom),str(schedule)],cwd=ROOT,capture_output=True)
    assert p.returncode==0,p.stderr.decode(errors='replace')
    result=json.loads((ROOT/f'analysis/{tag}/run.json').read_text())
    metrics=json.loads((ROOT/f'analysis/{tag}/metrics.json').read_text())
    assert result['exit_code']==0 and metrics['frames']==frames and metrics['overflow']==0,tag
    print(tag+' finished',flush=True)
def adapt(old,checkpoint):
    spec=json.loads((ROOT/old).read_text());spec['load_state']=f'analysis/{checkpoint}/checkpoint.mss';return spec
run('v03_final_boot',3000,dict(input=[],instrument='analysis/v03_boot_final_controller.lua',save_at=2700))
run('v03_final_dice',2600,dict(input=[],instrument='analysis/creation_dice_checks.lua',load_state='analysis/v03_final_boot/checkpoint.mss',save_at=2300))
run('v03_final_finish',4000,adapt('analysis/v03_finish14_schedule.json','v03_final_dice'))
run('v03_final_reload',4000,dict(input=[],instrument='analysis/v03_reload_controller.lua'),'RELOAD',f'tools/runtime/Saves/{PREFIX}-CREATE.srm')
for suffix in ['slots','erase']:
    run('v03_final_'+suffix,2400,dict(input=[],instrument=f'analysis/v03_{suffix}_controller.lua'),suffix.upper(),'analysis/creation_v03_user_report/user-save.srm')
run('v03_final_intro',6800,dict(input=[]),'INTRO')
run('v03_final_help',1800,adapt('analysis/v03_help14_schedule.json','v03_final_boot'))
run('v03_final_choices',4400,adapt('analysis/create_qa_choices_schedule.json','v03_final_boot'))
run('v03_final_racehelp',5500,adapt('analysis/create_qa_race_help_schedule.json','v03_final_boot'))
run('v03_final_nonhuman',2200,dict(load_state='analysis/v03_final_racehelp/checkpoint.mss',input=[[100,100,1,'down'],[300,300,1,'a'],[600,1800,100,'a']]))
run('v03_final_modehelp',1700,dict(load_state='analysis/v03_final_boot/checkpoint.mss',input=[[100,100,1,'b'],[300,300,1,'down'],[400,400,1,'down'],[600,600,1,'a'],[900,900,1,'a'],[1300,1300,1,'b']]))
run('v03_final_moneyalias',3200,dict(load_state='analysis/v03_final_boot/checkpoint.mss',instrument='analysis/creation_race_checks.lua',input=[[100,100,1,'b'],[300,300,1,'b'],[500,500,1,'down'],[700,700,1,'a'],[1000,1000,1,'down'],[1200,1200,1,'a'],[1600,2800,100,'a']]))
run('v03_final_skillcheckpoint',450,dict(load_state='analysis/v03_final_dice/checkpoint.mss',input=[[100,100,1,'a']],save_at=400))
run('v03_final_skillhelp',4000,dict(load_state='analysis/v03_final_skillcheckpoint/checkpoint.mss',input=[[100,800,100,'down'],[1000,1000,1,'a'],[1300,3400,300,'a'],[3700,3700,1,'b']]))
run('v03_final_multiskill',1800,dict(load_state='analysis/v03_final_skillcheckpoint/checkpoint.mss',input=[[100,100,1,'right'],[300,300,1,'down'],[500,500,1,'right'],[700,700,1,'down'],[900,900,1,'right'],[1200,1200,1,'a']]))
