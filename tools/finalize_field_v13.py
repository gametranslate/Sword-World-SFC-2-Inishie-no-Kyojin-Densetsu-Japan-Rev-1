"""Exact-release evidence gate. Screenshots must be reviewed before ledger creation."""
from pathlib import Path
import hashlib,json,re,sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
from release import VERSION
SHA='23e9ad79fda8a0f3320942f09f0bacbbe28c4940'
P='v13k_'
EXPECTED={'field','menu','innwalk','exit','gaius','recruitprompt','reject','accept',
 'stayframes','destination','temple','destscroll','fieldclose','party','pmagic',
 'divine','pequip','leveldeep','innnorth','templenorth','status','save','sixhud',
 'magicreopen','equipreturn','magicmatrix','magiclong'}

def read(rel):return json.loads((R/rel).read_text('utf8'))
def write(rel,value):(R/rel).write_text(json.dumps(value,ensure_ascii=False,indent=2),'utf8')
def sha(b):return hashlib.sha1(b).hexdigest()
def table(tag,name):return [line.split('\t') for line in (R/f'analysis/{P+tag}/{name}').read_text('utf8').splitlines() if line]
def memory(tag):return (R/f'analysis/{P+tag}/wram.bin').read_bytes()
def u24(b,offset):return int.from_bytes(b[offset:offset+3],'little')

def main():
 assert VERSION=='v0.13-field-menus-humanQA'
 binary=read('build/binary_validation.json')
 assert sha((R/'build/SwordWorld2-English.sfc').read_bytes())==binary['output']['sha1']==SHA
 review=read('analysis/v13_reviewed_images.json')
 assert review['release_sha1']==SHA and set(review['images'])=={P+t for t in EXPECTED}
 evidence=['analysis/v13_reviewed_images.json'];runs=[]
 for tag,names in sorted(review['images'].items()):
  folder=R/'analysis'/tag
  run=read(f'analysis/{tag}/run.json');metrics=read(f'analysis/{tag}/metrics.json')
  assert run['sha1']==SHA and run['exit_code']==0 and metrics['initialized'] and metrics['overflow']==0,tag
  assert metrics['frames']==run['frames_requested'] and metrics['loaded_checkpoint']==bool(run['checkpoint_input'])
  if run['checkpoint_input']:
   cp=Path(json.loads(run['checkpoint_input']))
   assert json.loads((cp.parent/'run.json').read_text('utf8'))['sha1']==SHA
  assert hashlib.sha256((folder/'probe.lua').read_bytes()).hexdigest()==run['lua_sha256']
  assert not re.search(r'Script error|Lua error|stack traceback|assertion failed',(folder/'log.txt').read_text('utf8',errors='replace'),re.I),tag
  assert names and len(names)==len(set(names)),tag
  hashes={n:hashlib.sha256((folder/(n+'.png')).read_bytes()).hexdigest() for n in names}
  assert all(review['sha256'][f'analysis/{tag}/{n}.png']==h for n,h in hashes.items()),tag
  runs.append(dict(tag=tag,**run,metrics=metrics,observed_screenshots=names,image_sha256=hashes))
  files=['run.json','metrics.json','probe.lua','log.txt','reader_calls.tsv']+[n+'.png' for n in names]
  files += [p.name for p in folder.iterdir() if p.suffix in ('.tsv','.json') and p.name not in files and p.name!='fe_trace.tsv']
  evidence += [f'analysis/{tag}/{n}' for n in files]+[f'analysis/{tag}_schedule.json']
  if (R/f'analysis/{tag}_controller.lua').is_file():evidence.append(f'analysis/{tag}_controller.lua')
 money={tag:u24(memory(tag),0x7a1) for tag in ['stayframes','reject','accept']}
 assert money==dict(stayframes=2980,reject=3000,accept=5000),money
 native_calls={}
 for tag in ['stayframes','accept']:
  samples=table(tag,'money.tsv')
  assert samples and max(int(row[3]) for row in samples)==0,tag
  assert min(int(row[1]) for row in samples)==min(3000,money[tag])
  assert max(int(row[1]) for row in samples)==max(3000,money[tag])
  native_calls[tag]=0
  events=table(tag,'ui_events.tsv')
  animation_entry='84E2A1' if tag=='stayframes' else '84E357'
  assert any(row[1]==animation_entry for row in events),tag
  assert not any(row[1]=='84E305' for row in events),tag
 hidden={}
 for tag in ['field','menu','destination','temple','fieldclose','party','innnorth','sixhud']:
  b=memory(tag);assert int.from_bytes(b[0x61a:0x61c],'little')==0,tag
  hidden[tag]='hidden at route end'
 for tag in ['menu','fieldclose','sixhud']:
  phases={int(row[1],16) for row in table(tag,'flags.tsv')}
  assert 0 in phases and any(p&1 for p in phases),tag
 preview=table('magicmatrix','preview.tsv')
 assert preview and len({int(row[2]) for row in preview})==4,preview
 durations=[dict(start_frame=int(a),end_frame=int(b),category=int(c),frames=int(b)-int(a)) for a,b,c in preview]
 assert all(0<=row['frames']<120 for row in durations),durations
 scroll=[dict(frame=int(f),first=int(s),count=int(c),visible=int(v)) for f,s,c,v in table('magiclong','scroll.tsv')]
 assert any(x['first']>0 and x['count']>x['visible'] for x in scroll),scroll
 protected=read('analysis/v13_baseline/protected_inputs.json')
 for name,meta in protected.items():
  if Path(name)==R/'SwordWorld2-English.sfc':continue
  b=Path(name).read_bytes();assert len(b)==meta['size'] and sha(b)==meta['sha1'],name
 expected=(R/'analysis/v13_baseline/current-save.srm').read_bytes()[:8192]
 for tag in EXPECTED:
  assert (R/f'analysis/{P+tag}/sram.bin').read_bytes()[:8192]==expected,tag
 wrap=read('reports/field_v13_wrap.json')
 assert wrap['dialogue_rows']==3731 and wrap['changed']==97
 assertions=dict(status='PASS',release_sha1=SHA,money_totals=money,
  native_currency_animation_calls=native_calls,hidden_hud_endpoints=hidden,
  magic_category_render=durations,magic_long_list_scroll=scroll,protected_inputs_unchanged=True,
  first_8k_probe_sram_unchanged=True,live_save_preserved_sha1='09affe1dde58d1c8aa12df36cc1e804532760679',
  dialogue_audit=dict(rows=3731,edits=97,body_limit_px=216),
  limitations=['Render durations are internal entry-to-return, not total input-to-visible latency.',
   'Recruitment fixture repositions the player in WRAM; background streaming artifacts are fixture-only and are not natural-map proof.',
   'Party/classes fixtures modify isolated WRAM only; first 8 KiB SRAM is compared separately from renderer scratch.'])
 write('reports/field_v13_assertions.json',assertions)
 evidence+=['reports/field_v13_assertions.json','reports/field_v13_wrap.json']
 deps=['run_v13_final.py','run_v13.py','run_v13_recruit.py','run_v13_remaining.py',
  'run_v13_extra.py','run_v13_populated.py','run_v13_follow.py','run_v13_stress.py',
  'run_v13_magicmatrix.py','run_v13_magiclong.py','v13_observer.lua','run_v09_ui.py','v09_observer.lua',
  'v11f_field_controller.lua','v07_field_stress.lua']
 evidence+=['analysis/'+name for name in deps]
 not_run=['full playthrough; comprehensive shops, battles, ending and credits',
  'all Copy/Erase branches, save-write/reload and Options save/restart on this release',
  'HP/MP above 99; every spell cast and every populated-list combination',
  'other emulators and real hardware; cross-audit and exhaustive source discovery']
 old=read('reports/runtime_validation.json')
 if old['release_sha1']!=SHA:
  assert old['release_sha1']=='808ad6796e41b1fd011ac094ca996ca0dd77425d'
  archived=R/'reports/runtime_validation_v0.12.json'
  if archived.exists():assert json.loads(archived.read_text('utf8'))==old
  else:write('reports/runtime_validation_v0.12.json',old)
 write('reports/runtime_validation.json',dict(release_sha1=SHA,release_crc32=binary['output']['crc32'],
  stage='human QA candidate',emulator='Mesen 2.2.1',current_runs=runs,evidence_files=sorted(set(evidence)),
  not_run=not_run,notes=assertions['limitations']+[
   'Only explicitly reviewed v13k exact-build screenshots count as current release evidence.',
   'Natural inn/temple transitions and menu closure tested separately from recruitment positioning fixture.',
   'FE white/black layers and natural advances retained; Hello = 19px. Artwork: Lil’ Manster translation team.']))
 print(f'PASS {VERSION}: {len(runs)} routes, {sum(x["metrics"]["frames"] for x in runs)} frames, {sum(len(x) for x in review["images"].values())} reviewed images')

if __name__=='__main__':main()
