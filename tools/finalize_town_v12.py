"""Release-SHA runtime gate; only an explicit reviewed-image ledger is accepted."""
from pathlib import Path
import csv,hashlib,json,re,sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
from release import VERSION
SHA='808ad6796e41b1fd011ac094ca996ca0dd77425d'
P='v12m_'
EXPECTED={'field','innwalk','level','status','help','helpother','sound','stayno','stayyes','staycancel','levelbuy','partybase','partymenu','purchase','skillno','abilitycancel','examinecancel','magic','equipment','save','walk','boot','dice','skillbase','creation_skills'}
def read(rel):return json.loads((R/rel).read_text('utf8'))
def write(rel,value):(R/rel).write_text(json.dumps(value,ensure_ascii=False,indent=2),'utf8')
def sha(b):return hashlib.sha1(b).hexdigest()
def rows(tag,name):return list(csv.DictReader((R/f'analysis/{P+tag}/{name}').open(encoding='utf8'),delimiter='\t'))
def memory(tag):return (R/f'analysis/{P+tag}/wram.bin').read_bytes()
def word24(b,off):return int.from_bytes(b[off:off+3],'little')
def timings(tag,prefix=P):
 e=[l.split('\t') for l in (R/f'analysis/{prefix+tag}/events.tsv').read_text().splitlines()]
 result={}
 for start,end,name in [('84C303','84C381','skills'),('84C515','84C584','abilities')]:
  pending=None;samples=[]
  for r in e:
   if r[2]==start:pending=(int(r[0]),int(r[1]))
   elif r[2]==end and pending:
    samples.append(dict(start_frame=pending[0],end_frame=int(r[0]),frames=int(r[0])-pending[0],master_clocks=int(r[1])-pending[1]));pending=None
  assert samples,name
  result[name]=samples
 return result

def main():
 assert VERSION=='v0.12-town-levelup-humanQA'
 binary=read('build/binary_validation.json')
 assert sha((R/'build/SwordWorld2-English.sfc').read_bytes())==binary['output']['sha1']==SHA
 review=read('analysis/v12_reviewed_images.json')
 assert review['release_sha1']==SHA and set(review['images'])=={P+t for t in EXPECTED}
 evidence=['analysis/v12_reviewed_images.json'];runs=[]
 for tag,names in review['images'].items():
  folder=R/'analysis'/tag;run=read(f'analysis/{tag}/run.json');m=read(f'analysis/{tag}/metrics.json')
  assert run['sha1']==SHA and run['exit_code']==0 and m['initialized'] and m['overflow']==0,tag
  assert m['frames']==run['frames_requested'] and m['loaded_checkpoint']==bool(run['checkpoint_input'])
  if run['checkpoint_input']:
   cp=Path(json.loads(run['checkpoint_input']));assert json.loads((cp.parent/'run.json').read_text('utf8'))['sha1']==SHA
  assert hashlib.sha256((folder/'probe.lua').read_bytes()).hexdigest()==run['lua_sha256']
  assert not re.search(r'error|exception|traceback|assert|failed',(folder/'log.txt').read_text('utf8',errors='replace'),re.I),tag
  assert names and len(names)==len(set(names)),tag
  hashes={n:hashlib.sha256((folder/(n+'.png')).read_bytes()).hexdigest() for n in names}
  assert all(review['sha256'][f'analysis/{tag}/{n}.png']==h for n,h in hashes.items())
  runs.append(dict(tag=tag,**run,metrics=m,observed_screenshots=names,image_sha256=hashes))
  files=['run.json','metrics.json','probe.lua','log.txt','reader_calls.tsv']+[n+'.png' for n in names]
  files += [p.name for p in folder.iterdir() if p.suffix in ('.tsv','.json') and p.name not in files and p.name!='fe_trace.tsv']
  evidence += [f'analysis/{tag}/{n}' for n in files]+[f'analysis/{tag}_schedule.json']
  if (R/f'analysis/{tag}_controller.lua').is_file():evidence.append(f'analysis/{tag}_controller.lua')
 numbers=[]
 for tag in ['equipment','dice','creation_skills']:
  n=read(f'analysis/{P+tag}/numeric_checks.json');assert n['samples']>0 and n['errors']==0
  numbers.append(dict(route=tag,**n))
 dice=read(f'analysis/{P}dice/dice_checks.json');bg=read(f'analysis/{P}dice/dice_background_checks.json')
 assert dice['rounds']>=2 and dice['rolls']>=20 and dice['palette_errors']==dice['dice_palette_errors']==0
 assert bg['samples']>0 and bg['background_matches']
 purchase=rows('purchase','purchase.tsv')
 states={(int(r['xp']),int(r['fighter']),int(r['dex'])) for r in purchase}
 assert states=={(20000,3,15),(17000,4,15),(14000,4,16)},states
 for tag in ['skillno','abilitycancel']:
  s={(int(r['xp']),int(r['fighter']),int(r['dex'])) for r in rows(tag,'purchase.tsv')}
  assert s=={(20000,3,15)},(tag,s)
 b=memory('levelbuy');assert (word24(b,0x7c3),b[0x7b8],b[0x7b0])==(0,3,15)
 gutter={tag:read(f'analysis/{P+tag}/gutter_checks.json') for tag in ['levelbuy','purchase','skillno','abilitycancel']}
 for tag,checks in gutter.items():
  assert checks['samples']>0 and checks['errors']==0,(tag,checks)
 assert all(gutter[tag]['skills']>0 and gutter[tag]['abilities']>0 for tag in ['levelbuy','purchase'])
 confirmations={tag:read(f'analysis/{P+tag}/confirm_checks.json') for tag in ['purchase','skillno','abilitycancel','stayyes','stayno','staycancel']}
 for tag,checks in confirmations.items():
  assert checks['samples']>0 and checks['errors']==0,(tag,checks)
  if tag in {'purchase','skillno','abilitycancel'}:assert checks['level_modals']>0
 money={tag:word24(memory(tag),0x7a1) for tag in ['stayyes','stayno','staycancel']}
 assert money==dict(stayyes=2980,stayno=3000,staycancel=3000),money
 movement=rows('walk','movement.tsv');m=[r for r in movement if 50<=int(r['frame'])<=700]
 assert len(m)==651 and all(r['phase']=='0000' and r['window']=='B8E7' for r in m)
 assert len({(r['playerx'],r['playery']) for r in m})>=20
 calls=[l.split('\t') for l in (R/f'analysis/{P}walk/window_calls.tsv').read_text().splitlines()]
 assert not any(r[1]=='81B676' for r in calls)
 commits=[r for r in calls if r[1]=='FEB700'];assert len(commits)>=650 and all(225<=int(r[2])<=261 for r in commits)
 walkhash=[dict(frame=int(p.stem.split('-')[1]),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted((R/f'analysis/{P}walk').glob('walk-*.png'))]
 write(f'analysis/{P}walk/frame_hashes.json',walkhash);evidence.append(f'analysis/{P}walk/frame_hashes.json')
 perf=timings('level');base=timings('level','v12base_')
 assert [x['frames'] for x in perf['skills']]==[5,5] and [x['frames'] for x in perf['abilities']]==[4]
 assert [x['frames'] for x in base['skills']]==[84] and [x['frames'] for x in base['abilities']]==[46]
 perfreport=dict(release_sha1=SHA,status='PASS',current=perf,baseline=base,baseline_sha1=read('analysis/v12base_level/run.json')['sha1'],scope='Internal page-render entry to return, not total input-to-visible latency. Cached idle frames do not redraw either page.')
 write('reports/town_v12_performance.json',perfreport)
 evidence+=['reports/town_v12_performance.json','analysis/v12base_level/events.tsv','analysis/v12base_level/run.json','analysis/v12base_level/probe.lua','analysis/v12base_level_schedule.json','analysis/v12base_level_controller.lua']
 protected=read('analysis/v12_baseline/protected_inputs.json')
 for name,meta in protected.items():
  if Path(name)==R/'SwordWorld2-English.sfc':continue
  b=Path(name).read_bytes();assert len(b)==meta['size'] and sha(b)==meta['sha1'],name
 current=(R/'analysis/v12_baseline/current-save.srm').read_bytes()[:8192]
 original=(R/'analysis/creation_v03_user_report/user-save.srm').read_bytes()[:8192]
 for tag in EXPECTED-{'boot','dice','skillbase','creation_skills'}:
  expected=original if tag in {'partybase','partymenu'} else current
  assert (R/f'analysis/{P+tag}/sram.bin').read_bytes()[:8192]==expected,tag
 assertions=dict(status='PASS',release_sha1=SHA,numeric_checks=numbers,dice=dice,dice_background=bg,
  xp_purchase_states=sorted(states),negative_purchase_branches=['skill No','ability Cancel','insufficient XP skill/ability'],inn_money=money,level_cursor_gutter=gutter,confirmation_modals=confirmations,
  movement=dict(frames=651,hidden_hud_frames=651,vblank_commits=len(commits)),protected_inputs_unchanged=True,
  live_save_preserved_sha1=protected[str(Path.home()/'Documents/MesenCE/Saves/SwordWorld2-English.srm')]['sha1'],
  status_labels='Reviewed full P. Resist / M. Resist; 2px word gaps applied during initial offscreen rendering at 82C036 keep final t before numeric tile x144')
 write('reports/town_v12_assertions.json',assertions);evidence.append('reports/town_v12_assertions.json')
 deps=['run_v12_final.py','run_v12_candidate.py','run_v12_ui.py','run_v12_purchase.py','run_v12_branches.py','v12_observer.lua','v12_purchase_observer.lua','run_v09_ui.py','run_v11_regressions.py','run_v10_complete.py','v11_perf_observer.lua','v09_signed_fixture.lua','v11f_field_controller.lua','v03_reload_controller.lua','v07_field_stress.lua','v10_help_observer.lua','v09_observer.lua','v09_numeric_observer.lua','v10_status_observer.lua','v08_movement_observer.lua','v04_boot_controller.lua','creation_dice_checks.lua','v06_manual_observer.lua','v07_dice_background_observer.lua','v06_skill_observer.lua']
 evidence += ['analysis/'+n for n in deps]+['analysis/v12_gutter_observer.lua','analysis/v12_confirm_observer.lua']
 not_run=['full playthrough, shops, battles, ending and credits','specific Gaius recruitment encounter (shared FE confirmation hook changed; native inn and level-up confirmations tested)','all Copy/Erase branches, save-write/reload and Options save/restart','HP/MP above 99','other emulators and real hardware','cross-audit and exhaustive game-source discovery']
 old=read('reports/runtime_validation.json')
 if old['release_sha1']!=SHA:
  assert old['release_sha1']=='6e8889cbd0f1a7fafd501aaf1ec072eb5155adc2'
  write('reports/runtime_validation_v0.11.json',old)
 write('reports/runtime_validation.json',dict(release_sha1=SHA,release_crc32=binary['output']['crc32'],stage='human QA candidate',emulator='Mesen 2.2.1',current_runs=runs,evidence_files=sorted(set(evidence)),not_run=not_run,notes=['Only explicitly reviewed v12m exact-build images counted. Earlier candidates are not release proof.','Purchase XP and six-member stress cases use isolated WRAM fixtures; no live save writes.','Level Up modals hide the underlying table, use an unconditional native frame and independent glyph tiles; all native purchase/XP opcodes preserved.','Ordinary field/town HUD is intentionally hidden; battle path not tested.','FE white/black layers and natural advances retained; Hello = 19px. Artwork: Lil’ Manster translation team.']))
 print(f'PASS {VERSION}: {len(runs)} routes, {sum(x["metrics"]["frames"] for x in runs)} frames, {sum(len(x) for x in review["images"].values())} reviewed images')
if __name__=='__main__':main()
