"""Exact-ROM sequential regression routes for the v0.9 field menu repair."""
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


obs=text('analysis/v12_observer.lua')
run('field',2500,dict(input=[],save_at=2300),text('analysis/v11f_field_controller.lua'),'analysis/v12_baseline/current-save.srm')
run('innwalk',1300,dict(load_state=f'analysis/{PREFIX}_field/checkpoint.mss',input=[[100,111,1,'left'],[200,249,1,'up'],[500,511,1,'a']],save_at=1200),obs)
seq=[(100,'a'),(400,'right'),(800,'a'),(1200,'a'),(1700,'down'),(2100,'up')]
run('level',2500,dict(load_state=f'analysis/{PREFIX}_innwalk/checkpoint.mss',input=[[f,f+11,1,b] for f,b in seq],save_at=2400),obs)
