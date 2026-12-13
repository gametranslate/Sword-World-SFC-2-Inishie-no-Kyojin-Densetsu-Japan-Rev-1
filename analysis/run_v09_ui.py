"""Exact-ROM sequential regression routes for the v0.9 field menu repair."""
from pathlib import Path
import sys,json,shutil,hashlib,subprocess
R=Path(__file__).resolve().parents[1]
ROM=R/'build/SwordWorld2-English.sfc'
PREFIX=sys.argv[1];ONLY=set(sys.argv[2:]);SHA=hashlib.sha1(ROM.read_bytes()).hexdigest()
def text(rel):return (R/rel).read_text('utf8')
def run(name,frames,spec,controller='',save=None):
    if ONLY and name not in ONLY:return
    if (R/f'analysis/{PREFIX}.stop').exists():raise SystemExit('Probe queue stopped before next ROM copy')
    tag=PREFIX+'_'+name;rom=ROM.with_name('SW2-'+tag+'.sfc')
    if rom.exists() and (R/f'analysis/{tag}/run.json').exists():
        data=json.loads((R/f'analysis/{tag}/run.json').read_text())
        metrics=json.loads((R/f'analysis/{tag}/metrics.json').read_text())
        assert data['sha1']==SHA==hashlib.sha1(rom.read_bytes()).hexdigest(),tag
        assert data['exit_code']==0 and metrics['frames']==frames and metrics['overflow']==0,tag
        log=(R/f'analysis/{tag}/log.txt').read_text(errors='replace')
        assert not any(x in log for x in ['stack traceback','Script error','Lua error','assertion failed']),tag
        print(tag+' already completed on exact SHA',flush=True)
        return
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
user='analysis/creation_v03_user_report/user-save.srm'
run('field',2500,dict(input=[],save_at=2300),text('analysis/v03_reload_controller.lua'),user)
state=f'analysis/{PREFIX}_field/checkpoint.mss'
def events(buttons):return [[f,f,1,b] for f,b in buttons]
observer=text('analysis/v09_observer.lua')
run('examinecancel',1100,dict(load_state=state,input=events([(100,'a'),(650,'b')])),observer)
run('magic',2000,dict(load_state=state,input=events([(100,'x'),(300,'down'),(500,'a'),(800,'a'),(1400,'b'),(1700,'b')])),observer)
run('equipment',3200,dict(load_state=state,input=events([(100,'x'),(300,'down'),(450,'down'),(650,'a'),(1000,'a'),(1500,'a'),(2100,'b'),(2400,'b'),(2800,'b')])),observer)
run('status',2600,dict(load_state=state,input=events([(100,'x'),(300,'right'),(500,'a'),(1100,'right'),(1600,'left'),(2100,'b'),(2350,'b')])),observer)
run('save',2900,dict(load_state=state,input=events([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(1000,'a'),(1500,'down'),(1800,'up'),(2100,'b'),(2400,'b'),(2650,'b')])),observer)
