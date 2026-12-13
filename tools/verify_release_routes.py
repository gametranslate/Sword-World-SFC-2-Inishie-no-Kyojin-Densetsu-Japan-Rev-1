"""Serial emulator regressions for the observed routes; never run concurrently."""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
def run(tag,frames,rom,schedule):
    p=subprocess.run([sys.executable,'-X','utf8','tools/probe.py',tag,str(frames),rom,schedule],cwd=ROOT,capture_output=True,text=True,encoding='utf8')
    if p.returncode:raise RuntimeError(p.stdout+'\n'+p.stderr)
    meta=json.loads((ROOT/f'analysis/{tag}/run.json').read_text('utf8'))
    metrics=json.loads((ROOT/f'analysis/{tag}/metrics.json').read_text('utf8'))
    assert meta['exit_code']==0 and meta['sha1']==hashlib.sha1((ROOT/'build/SwordWorld2-English.sfc').read_bytes()).hexdigest()
    assert metrics['initialized'] and not metrics['overflow']
    assert metrics['loaded_checkpoint']==bool(meta['checkpoint_input'])
    print(tag,json.dumps(metrics),flush=True)
def main():
    run('qa_release_reload',4000,'analysis/runtime_candidate/SW2-RELEASE3.sfc','analysis/qa_reload_schedule.json')
    shutil.copyfile(ROOT/'build/SwordWorld2-English.sfc',ROOT/'analysis/runtime_candidate/SW2-SHOPFIX.sfc')
    run('qa_shop_fixed',8000,'analysis/runtime_candidate/SW2-SHOPFIX.sfc','analysis/qa_shop_fixed_schedule.json')
    run('qa_shop_confirm',1400,'analysis/runtime_candidate/SW2-SHOPFIX.sfc','analysis/qa_shop_confirm_schedule.json')
    run('qa_release_dialogue',2400,'analysis/runtime_candidate/SW2-RELEASE3.sfc','analysis/qa_release_dialogue_schedule.json')
    run('qa_hud_verified',100,'analysis/runtime_candidate/SW2-RELEASE3.sfc','analysis/qa_hud_snapshot_schedule.json')
    run('qa_shop_no',2400,'analysis/runtime_candidate/SW2-SHOPFIX.sfc','analysis/qa_shop_no_schedule.json')
    run('qa_shop_yes',3800,'analysis/runtime_candidate/SW2-SHOPFIX.sfc','analysis/qa_shop_yes_schedule.json')
if __name__=='__main__':main()
