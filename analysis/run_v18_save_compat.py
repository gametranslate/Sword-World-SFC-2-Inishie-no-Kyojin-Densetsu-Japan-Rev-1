"""Use the existing native Save fixture, then reload the real 64 KiB .srm."""
from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1]
source=(R/'analysis/run_v16_verify.py').read_text('utf8')
old="f'analysis/{PREFIX}_savefixture/sram.bin'"
new="f'tools/runtime/Saves/SW2-{PREFIX}_savefixture.srm'"
assert source.count(old)==1
exec(compile(source.replace(old,new).replace("run('reloadfixture'", "run('reload64'"),'run_v16_verify_with_full_sram.py','exec'))
if not ONLY or 'reload64' in ONLY:
 persisted=R/f'tools/runtime/Saves/SW2-{PREFIX}_savefixture.srm'
 saved=persisted.read_bytes()
 assert len(saved)==65536
 snapshot=(R/f'analysis/{PREFIX}_savefixture/sram.bin').read_bytes()
 assert saved[:8192]==snapshot[:8192]
 result=dict(status='PASS',sha1=SHA,persisted_bytes=len(saved),persisted_sha1=hashlib.sha1(saved).hexdigest(),gameplay_bytes_match_snapshot=True,reload_source='Actual emulator-written SRAM, not a savestate or truncated memory dump')
 (R/f'analysis/{PREFIX}_reload64/persistence.json').write_text(json.dumps(result,indent=2),'utf8')
 print(json.dumps(result),flush=True)
