"""Validate exact-build evidence for scoped Options/latency human QA.

Requires explicit visually reviewed images, local probe dumps, and private
protected-input metadata. Never treats process completion as visual proof.
"""
from pathlib import Path
from collections import Counter
import csv,hashlib,json,re,struct,sys
from PIL import Image,ImageChops
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
import lean
from release import VERSION
SHA='6e8889cbd0f1a7fafd501aaf1ec072eb5155adc2'
P='v11f_'
def read(p):return json.loads((R/p).read_text('utf8'))
def write(p,d):(R/p).write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
def sha(b):return hashlib.sha1(b).hexdigest()
def table(p):return list(csv.DictReader((R/p).open(encoding='utf8'),delimiter='\t'))
def pic(tag,name):return Image.open(R/f'analysis/{P+tag}/{name}.png').convert('RGB')
def same(a,b):return ImageChops.difference(a,b).getbbox() is None
def rows(tag,file):return table(f'analysis/{P+tag}/{file}')
def data(tag,file):return read(f'analysis/{P+tag}/{file}')

def main():
    assert VERSION=='v0.11-options-latency-humanQA'
    binary=read('build/binary_validation.json')
    assert binary['output']['sha1']==sha((R/'build/SwordWorld2-English.sfc').read_bytes())==SHA
    assert binary['checks']['catalog_block']==0
    assert all(v=='PASS' for k,v in binary['checks'].items() if k!='catalog_block')
    review=read('analysis/v11_reviewed_images.json');assert review['release_sha1']==SHA
    expected={'field','speed','display','battleoptions','examinecancel','magic','equipment','status','save','signed','partybase','actorsreturn','walk','stats','skills','race','boot','dice','skillbase','creation_skills','selfexamine','dialogue','helpperf'}
    assert set(review['images'])=={P+t for t in expected}
    evidence=['analysis/v11_reviewed_images.json'];runs=[]
    for tag,names in review['images'].items():
        folder=R/'analysis'/tag;run=read(f'analysis/{tag}/run.json');m=read(f'analysis/{tag}/metrics.json')
        assert run['sha1']==SHA and run['exit_code']==0,tag
        assert m['initialized'] and m['overflow']==0 and m['frames']==run['frames_requested'],tag
        assert m['loaded_checkpoint']==bool(run['checkpoint_input']),tag
        if run['checkpoint_input']:
            state=Path(json.loads(run['checkpoint_input']))
            assert json.loads((state.parent/'run.json').read_text('utf8'))['sha1']==SHA
        assert hashlib.sha256((folder/'probe.lua').read_bytes()).hexdigest()==run['lua_sha256']
        assert not re.search(r'error|exception|traceback|assert|failed',(folder/'log.txt').read_text('utf8',errors='replace'),re.I),tag
        assert names and len(names)==len(set(names))
        imagehash={n:hashlib.sha256((folder/(n+'.png')).read_bytes()).hexdigest() for n in names}
        assert all(review['sha256'][f'analysis/{tag}/{n}.png']==h for n,h in imagehash.items()),tag
        runs.append(dict(tag=tag,**run,metrics=m,observed_screenshots=names,image_sha256=imagehash))
        files=['run.json','metrics.json','probe.lua','log.txt','reader_calls.tsv']+[n+'.png' for n in names]
        files += [p.name for p in folder.iterdir() if p.suffix in ('.tsv','.json') and p.name not in files and p.name!='fe_trace.tsv']
        evidence += [f'analysis/{tag}/{n}' for n in files]+[f'analysis/{tag}_schedule.json']
        if (R/f'analysis/{tag}_controller.lua').is_file():evidence.append(f'analysis/{tag}_controller.lua')

    coverage={};origins={}
    for tag,fun,wanted in [('stats','82B3C9',set(range(16))),('skills','82B975',{0,1,3,4,6,7,9,10,11,12,13,14,16}),('race','82B727',set(range(6)))]:
        samples=[r for r in rows(tag,'help_selection.tsv') if r['function']==fun]
        assert {int(r['index']) for r in samples}==wanted
        for r in samples:
            i=int(r['index']);off=int(r['cursor'],16);xy=((off%64)//2,off//64)
            xy2=((2 if i%2==0 else 11),10+(i//2)*2) if tag=='stats' else ((2,10+i*2) if tag=='race' else ([2,11,15][i%3],10+(i//3)*2))
            assert xy==xy2,(tag,i,xy,xy2)
        if tag!='race':
            nav=rows(tag,'navigation.tsv');assert {int(r['index']) for r in nav}==wanted
            assert {r['image'] for r in nav}<=set(review['images'][P+tag])
        coverage[tag]=sorted(wanted)
    master={r['id']:r['en'] for r in lean.load_master(R)}
    assert '[icon:' not in master['U01333B']
    assert '[icon:physical]' in ''.join(master.values()) and '[icon:mental]' in ''.join(master.values())

    numbers=[]
    for tag in ['equipment','status','signed','actorsreturn','dice','creation_skills']:
        n=data(tag,'numeric_checks.json');assert n['samples']>0 and n['errors']==0
        numbers.append(dict(route=tag,**n))
    assert {'-12','-9','123'}<={r['digits'] for r in rows('signed','numeric_samples.tsv')}
    for tag in ['signed','actorsreturn']:
        for r in rows(tag,'status_edges.tsv'):
            assert int(r['edge'])==(144 if 0x1EE1<=int(r['source'],16)<=0x1EE6 else (84 if int(r['edge'])==84 else 157))
    actors=rows('actorsreturn','cursor_state.tsv');valid={f'{0x66F+i*0x32:04X}' for i in range(6)}
    assert valid<={r['actor_ptr'] for r in actors if r['page']=='0'}
    assert {'0','1'}<={r['page'] for r in actors}

    hud=(176,9,247,55);ref=pic('field','02500').crop(hud)
    returns=[('examinecancel','01100'),('magic','02000'),('equipment','03200'),('status','02600'),('save','02900'),('stats','06000'),('skills','06000'),('race','04600'),('speed','04900'),('battleoptions','06400')]
    for tag,n in returns:assert same(ref,pic(tag,n).crop(hud)),tag
    frames=sorted((R/f'analysis/{P}walk').glob('walk-*.png'));assert len(frames)==651
    framehash=[]
    for f in frames:
        assert same(ref,Image.open(f).convert('RGB').crop(hud)),f.name
        framehash.append(dict(frame=int(f.stem.split('-')[1]),png_sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
    movement=rows('walk','movement.tsv');movement=[r for r in movement if 50<=int(r['frame'])<=700]
    assert len(movement)==651 and all(r['phase']=='0000' and r['window']=='B76D' for r in movement)
    assert len({(r['playerx'],r['playery']) for r in movement})>=20
    calls=[r.split('\t') for r in (R/f'analysis/{P}walk/window_calls.tsv').read_text().splitlines()]
    assert not any(r[1]=='81B676' for r in calls)
    commits=[r for r in calls if r[1]=='FEB700'];assert len(commits)>=650 and all(225<=int(r[2])<=261 for r in commits)
    write(f'analysis/{P}walk/hud_frame_hashes.json',framehash);evidence.append(f'analysis/{P}walk/hud_frame_hashes.json')
    party=(176,9,247,215)
    assert same(pic('partybase','02600').crop(party),pic('actorsreturn','04200').crop(party))
    menu=pic('actorsreturn','03700');field=pic('actorsreturn','04200')
    clipped=[(x,y) for y in range(9,215) for x in range(176,247) if menu.getpixel((x,y))!=field.getpixel((x,y))]
    assert clipped==[(176,y) for y in range(192,215)],clipped
    phases=set()
    blink=sorted((R/f'analysis/{P}examinecancel').glob('blink-002*.png'));assert len(blink)==64
    for f in blink:
        im=Image.open(f).convert('RGB');diff=ImageChops.difference(ref,im.crop(hud))
        diff.paste((0,0,0),(8,7,16,23));assert diff.getbbox() is None,f.name
        phases.add(im.crop((184,16,192,32)).tobytes())
    assert len(phases)==2
    dice=data('dice','dice_checks.json');assert dice['rounds']>=2 and dice['rolls']>=20
    assert dice['palette_errors']==dice['dice_palette_errors']==0 and dice['dice_palette_samples']>0
    bg=data('dice','dice_background_checks.json');assert bg['samples']>0 and bg['background_matches']

    settings={}
    def values(tag):return rows(tag,'settings.tsv')
    ss=values('speed');vv=[int(r['speeds_mode'],16) for r in ss]
    for shift in (0,3,6):assert {(v>>shift)&7 for v in vv}==set(range(5))
    assert {r['speeds_mode'] for r in ss if int(r['frame'])>=3600}=={'A449'}
    settings['speed']={'range_each':[0,4],'retained_after_reopen':'A449'}
    ds=values('display');vv=[int(r['speeds_mode'],16) for r in ds];cc=[int(r['color'],16) for r in ds]
    assert {(v>>12)&7 for v in vv}==set(range(5)) and {v>>15 for v in vv}=={0,1}
    for shift in (0,5,10):assert {(v>>shift)&31 for v in cc}==set(range(10))
    assert {(r['speeds_mode'],r['color']) for r in ds if int(r['frame'])>=6300}=={('1492','0421')}
    settings['display']={'brightness':[0,4],'rgb_each':[0,9],'sound':['Mono','Stereo'],'retained_after_reopen':['1492','0421']}
    for name in review['images'][P+'display']:
        if not name.isdigit() or not (1460<=int(name)<=6300):continue
        im=pic('display',name);dominant=Counter(im.crop((24,16,65,32)).getdata()).most_common(1)[0][0]
        assert dominant==im.getpixel((164,18)),('FE/native background differs',name)
    bs=values('battleoptions');vv=[int(r['speeds_mode'],16) for r in bs]
    assert {v&0xE00 for v in vv}=={0x800,0x400,0x200}
    assert {r['speeds_mode'] for r in bs if int(r['frame'])>=3200}=={'A292'}
    settings['battle_modes']=['Dice','Text','Action']

    perf=read('reports/options_v11_performance.json');assert perf['release_sha1']==SHA and perf['status']=='PASS'
    evidence+=perf['evidence_files']+['reports/options_v11_performance.json']
    protected=read('analysis/v11_baseline/protected_inputs.json')
    for name,meta in protected.items():
        if Path(name)==R/'SwordWorld2-English.sfc':continue
        b=Path(name).read_bytes();assert len(b)==meta['size'] and sha(b)==meta['sha1'],name
    fixture=(R/'analysis/creation_v03_user_report/user-save.srm').read_bytes()
    # Creation starts a new game in isolated files; all routes from the field
    # fixture must preserve its existing eight KiB save payload.
    for tag in expected-{'boot','dice','skillbase','creation_skills'}:
        assert (R/f'analysis/{P+tag}/sram.bin').read_bytes()[:8192]==fixture[:8192],tag
    assertions=dict(status='PASS',release_sha1=SHA,help_options_total=35,help_coverage=coverage,
        settings=settings,numeric_checks=numbers,known_six_member_field_bevel_clip={'pixels':23,'x':176,'y_inclusive':[192,214],'status':'OPEN FIELD-018'},
        movement={'frames':651,'changed_hud_frames':0,'vblank_commits':len(commits)},cursor_blink_phases=2,
        status_actor_positions=6,status_pages=[0,1],dice=dice,dice_background=bg,
        protected_inputs_unchanged=True,live_save_preserved_sha1='d4bf57f21b8dbc8a1004d3f5e18c12e2b436dc5f')
    write('reports/options_v11_assertions.json',assertions);evidence.append('reports/options_v11_assertions.json')
    deps=['run_v09_ui.py','run_v11_options.py','run_v11_regressions.py','run_v11_final_suite.py','run_v11_remaining.py','v11_perf_observer.lua','run_v10_complete.py','v10_help_observer.lua','v10_status_observer.lua','v09_observer.lua','v09_numeric_observer.lua','v09_signed_fixture.lua','v08_movement_observer.lua','v03_reload_controller.lua','v07_field_stress.lua','v04_boot_controller.lua','creation_dice_checks.lua','v06_manual_observer.lua','v07_dice_background_observer.lua','v06_skill_observer.lua']
    evidence += ['analysis/'+n for n in deps]
    not_run=['full playthrough; shops, battles, ending and credits','all Copy/Erase branches and save-write/reload rerun on v0.11','HP/MP above 99','Snes9x, bsnes and real hardware','English cross-audit and exhaustive game-source discovery']
    old=read('reports/runtime_validation.json')
    if old['release_sha1']!=SHA:
        assert old['release_sha1']=='9886789fac7d2b2e4fc0d97358d0e03cc18f84e2'
        write('reports/runtime_validation_v0.10.json',old)
    write('reports/runtime_validation.json',dict(release_sha1=SHA,release_crc32=binary['output']['crc32'],stage='human QA candidate',emulator='Mesen 2.2.1',current_runs=runs,evidence_files=sorted(set(evidence)),not_run=not_run,
        notes=['Only explicitly reviewed v11f exact-build images counted. Prior builds are comparison evidence only.','Adaptive Help uses controller input; actor/signed-value fixtures are isolated WRAM writes.','Six-member field HUD retains the historical one-pixel outer bevel clip FIELD-018.','Settings persistence means leaving/reopening menus, not saving/restarting the emulator.','FE white/black layers and original advances retained; Hello = 19px. Lil’ Manster translation team artwork.']))
    print(f'PASS {VERSION}: {len(runs)} routes, {sum(x["metrics"]["frames"] for x in runs)} frames, {sum(len(x) for x in review["images"].values())} reviewed images')
if __name__=='__main__':main()
