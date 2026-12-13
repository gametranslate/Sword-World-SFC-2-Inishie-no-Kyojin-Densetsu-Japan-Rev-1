"""Scoped exact-build runtime assertions; requires private probe outputs."""
from pathlib import Path
import hashlib,json,re,sys
R=Path(__file__).resolve().parents[1]
SHA='09a4682eb560f466f59a6b30277c5ffbd65ef71a'
OLD='23e9ad79fda8a0f3320942f09f0bacbbe28c4940'
def read(p):return json.loads((R/p).read_text('utf8'))
def write(p,v):(R/p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(b):return hashlib.sha1(b).hexdigest()
def table(tag,name='frames.tsv'):
 return [s.split('\t') for s in (R/f'analysis/{tag}/{name}').read_text('utf8').splitlines() if s]
def interval(tag,a,b):return [r for r in table(tag) if a<=int(r[0])<=b]
def transitions(rows):return sum(a[5]!=b[5] for a,b in zip(rows,rows[1:]))

def main():
 b=read('build/binary_validation.json')
 assert b['version']=='v0.14-examine-hud-humanQA' and b['output']['sha1']==SHA
 assert sha((R/'build/SwordWorld2-English.sfc').read_bytes())==SHA
 review=read('analysis/v14_reviewed_images.json');assert review['release_sha1']==SHA
 runs=[];evidence=['analysis/v14_reviewed_images.json']
 for tag,names in review['images'].items():
  run=read(f'analysis/{tag}/run.json');metrics=read(f'analysis/{tag}/metrics.json')
  assert run['sha1']==SHA and run['exit_code']==0 and metrics['overflow']==0 and metrics['initialized'],tag
  assert metrics['frames']==run['frames_requested'] and metrics['loaded_checkpoint']==bool(run['checkpoint_input'])
  if run['checkpoint_input']:
   cp=Path(json.loads(run['checkpoint_input']))
   assert json.loads((cp.parent/'run.json').read_text('utf8'))['sha1']==SHA
  folder=R/'analysis'/tag
  assert hashlib.sha256((folder/'probe.lua').read_bytes()).hexdigest()==run['lua_sha256']
  assert not re.search(r'Script error|Lua error|stack traceback|assertion failed',(folder/'log.txt').read_text('utf8',errors='replace'),re.I)
  hashes={n:hashlib.sha256((folder/(n+'.png')).read_bytes()).hexdigest() for n in names}
  assert names and all(review['sha256'][f'analysis/{tag}/{n}.png']==h for n,h in hashes.items())
  runs.append(dict(tag=tag,**run,metrics=metrics,observed_screenshots=names,image_sha256=hashes))
  files=['run.json','metrics.json','probe.lua','log.txt','reader_calls.tsv']+[n+'.png' for n in names]
  files += [x for x in ['frames.tsv','window_writes.tsv','dialogue_calls.tsv'] if (folder/x).exists()]
  evidence += [f'analysis/{tag}/{n}' for n in files]+[f'analysis/{tag}_schedule.json',f'analysis/{tag}_controller.lua']
 old=interval('v14old_examine',360,500);new=interval('v14a_examine',360,500)
 assert read('analysis/v14old_examine/run.json')['sha1']==OLD
 assert len(old)==len(new)==141 and transitions(old)==26 and transitions(new)==0
 assert all(r[5]=='0' for r in new)
 stable=[]
 for tag,start,end in [('v14a_repeated',360,699),('v14a_repeated',1660,2049),('v14a_inntalk',360,1399),('v14a_inntalk',1710,2149)]:
  rows=interval(tag,start,end)
  assert len(rows)==end-start+1 and all(r[5]=='0' and r[9]=='0001' for r in rows)
  stable.append(dict(tag=tag,start=start,end=end,window_transitions=transitions(rows),dialogue_latch=1))
 hidden={}
 for tag,start,end in [('v14a_repeated',2900,3199),('v14a_examine',750,999),('v14a_inntalk',2200,2299),('v14a_nomagic',1800,1999),('v14b_values',800,999),('v14b_mapreturn',400,699),('v14b_mapreturn',1100,1499)]:
  rows=interval(tag,start,end)
  assert len(rows)==end-start+1 and all(r[1]=='0000' and r[5]=='255' and (len(r)<10 or r[9]=='0000') for r in rows)
  hidden[f'{tag}:{start}-{end}']='PASS'
 # The synchronous text renderer can yield between glyph uploads. A dense
 # HUD line legitimately keeps tracking active during those frames; it must
 # be reset once rendering completes and on every exploration endpoint.
 for tag,start,end in [('v14a_repeated',2900,3199),('v14a_inntalk',2200,2299),('v14b_values',300,749),('v14b_values',800,999),('v14b_mapreturn',1100,1499)]:
  assert all(r[10]=='0000' for r in interval(tag,start,end)),f'digit tracking leaked: {tag}'
 calls={r[1] for tag in ['v14a_repeated','v14a_inntalk'] for r in table(tag,'dialogue_calls.tsv')}
 assert {'81F717','81F66A'}<=calls
 mem=(R/'analysis/v14b_values/wram.bin').read_bytes()
 pairs=[list(mem[0x66f+i*0x32+0x10:0x66f+i*0x32+0x12]) for i in range(6)]
 assert pairs==[[44,44],[99,99],[14,18],[24,22],[0,0],[11,7]],pairs
 protected=read('analysis/v14_baseline/protected_inputs.json')
 for name,meta in protected.items():
  if Path(name)==R/'SwordWorld2-English.sfc':continue
  data=Path(name).read_bytes();assert len(data)==meta['size'] and sha(data)==meta['sha1'],name
 baseline=(R/'analysis/v14_baseline/current-save.srm').read_bytes()[:8192]
 for run in runs:
  assert (R/f'analysis/{run["tag"]}/sram.bin').read_bytes()[:8192]==baseline,run['tag']
 limitations=['Scoped regression, not a full playthrough. Brief native open/close rebuild transitions remain; continuous glyph-by-glyph flicker is the repaired defect.',
  'Both native dialogue entry paths were reached; NPC examples still display portraits, not a separate nonportrait-coverage claim.',
  'Six-member and mixed-number routes inject isolated WRAM fixtures. No live save or gameplay SRAM was changed.',
  'The earlier v14a_hudvalues fixture did not retain mixed values and is excluded; v14b_values supplies verified mixed-value coverage.']
 assertions=dict(status='PASS',release_sha1=SHA,baseline_sha1=OLD,baseline_examine_transitions=26,current_examine_transitions=0,
  measured_examine_interval=[360,500],stable_dialogue_intervals=stable,hidden_hud_intervals=hidden,
  actual_hud_pairs=pairs,hud_width_px=72,hud_interior_px=56,protected_inputs_unchanged=True,
  first_8k_probe_sram_unchanged=True,live_save_preserved_sha1='c9623b81d83dfadf1b29c9bd13e7709cb7af8043',limitations=limitations)
 write('reports/examine_v14_assertions.json',assertions)
 evidence+=['reports/examine_v14_assertions.json','tools/finalize_examine_v14.py']
 evidence += ['analysis/'+n for n in ['run_v14.py','run_v14_extra.py','run_v14_values.py','v14_observer.lua','run_v09_ui.py','v11f_field_controller.lua','v07_field_stress.lua']]
 evidence += ['analysis/v14old_examine/'+n for n in ['run.json','metrics.json','frames.tsv','window_writes.tsv','frame-00360.png','frame-00370.png','frame-00400.png']]
 previous=read('reports/runtime_validation.json')
 if previous['release_sha1']!=SHA:
  assert previous['release_sha1']==OLD
  archive=R/'reports/runtime_validation_v0.13.json'
  if archive.exists():assert json.loads(archive.read_text('utf8'))==previous
  else:write('reports/runtime_validation_v0.13.json',previous)
 write('reports/runtime_validation.json',dict(release_sha1=SHA,release_crc32=b['output']['crc32'],stage='human QA candidate',
  emulator='Mesen 2.2.1',current_runs=runs,evidence_files=sorted(set(evidence)),notes=limitations,
  not_run=['full playthrough; comprehensive battles/shops/ending/credits; every spell',
   'all Copy/Erase branches; save-write/reload; Options persistence on this candidate',
   'HP/MP above 99; other emulators/hardware; exhaustive source discovery']))
 print(f'PASS: {len(runs)} routes, {sum(r["metrics"]["frames"] for r in runs)} frames, {sum(len(r["observed_screenshots"]) for r in runs)} reviewed images')

if __name__=='__main__':main()
