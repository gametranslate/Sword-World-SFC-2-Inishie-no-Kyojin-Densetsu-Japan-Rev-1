"""Assert exact-build menu regressions; private fixtures/dumps are not shipped."""
from pathlib import Path
import hashlib, json, re

R = Path(__file__).resolve().parents[1]
SHA = '1fba1144afa5ff346cc8ee1ad0f2ddf8be4e5610'
OLD = '09a4682eb560f466f59a6b30277c5ffbd65ef71a'
VERSION = 'v0.15-menu-stability-humanQA'
FRAMES = dict(field=2500, examine=1000, innwalk=1300, innsleep=2400,
              formation=2600, exit=2100, mapreturn=1500, transition=600,
              repeated=3200, distinct=2700, sixhud=2200, inntalk=2300,
              nomagic=2000, equipment=2400, onset=800, sleepedge=1800,
              boot=3300, dice=2800)

def read(p): return json.loads((R / p).read_text('utf8'))
def write(p, v): (R / p).write_text(json.dumps(v, ensure_ascii=False, indent=2)+'\n', 'utf8')
def sha(data): return hashlib.sha1(data).hexdigest()
def table(tag, name='frames.tsv'):
    return [s.split('\t') for s in (R / f'analysis/{tag}/{name}').read_text('utf8').splitlines() if s]
def interval(tag, a, b):
    rows = [r for r in table(tag) if a <= int(r[0]) <= b]
    assert len(rows) == b-a+1, (tag, a, b)
    return rows
def transitions(rows): return sum(a[5] != b[5] for a, b in zip(rows, rows[1:]))
def latency(tag, start, end):
    rows = interval(tag, start, end)
    # Swapping includes a native animation between two HUD rebuilds. Measure
    # completion after the final rebuild, not the temporary idle in between.
    last_build = max(int(r[0]) for r in table(tag,'calls.tsv')
                     if start <= int(r[0]) <= end and r[1] == 'FEB000')
    ready = next(int(r[0]) for r in rows if int(r[0]) >= last_build
                 and r[1] == '0002' and r[4] == '0003')
    return ready-start

def main():
    binary = read('build/binary_validation.json')
    assert binary['version'] == VERSION and binary['output']['sha1'] == SHA
    assert sha((R/'build/SwordWorld2-English.sfc').read_bytes()) == SHA
    assert binary['checks']['catalog_block'] == 0
    assert all(v == 'PASS' for k, v in binary['checks'].items() if k != 'catalog_block')
    review = read('analysis/v15_reviewed_images.json')
    assert review['release_sha1'] == SHA
    assert set(review['images']) == {'v15f_'+s for s in FRAMES}
    runs, evidence, warnings = [], ['analysis/v15_reviewed_images.json'], {}
    for suffix, count in FRAMES.items():
        tag = 'v15f_'+suffix
        names = review['images'][tag]
        run, metrics = read(f'analysis/{tag}/run.json'), read(f'analysis/{tag}/metrics.json')
        folder = R/'analysis'/tag
        assert run['sha1'] == SHA and run['exit_code'] == 0
        assert metrics['frames'] == run['frames_requested'] == count
        assert metrics['overflow'] == 0 and metrics['initialized']
        assert metrics['loaded_checkpoint'] == bool(run['checkpoint_input'])
        assert metrics['max_compact_tiles'] <= metrics['capacity'] == 186
        if run['checkpoint_input']:
            checkpoint = Path(json.loads(run['checkpoint_input']))
            assert json.loads((checkpoint.parent/'run.json').read_text('utf8'))['sha1'] == SHA
        assert hashlib.sha256((folder/'probe.lua').read_bytes()).hexdigest() == run['lua_sha256']
        log = (folder/'log.txt').read_text('utf8', errors='replace')
        assert not re.search(r'Script error|Lua error|stack traceback|assertion failed', log, re.I), tag
        warning_lines = [line for line in log.splitlines() if re.search('uninitialized|warning', line, re.I)]
        warnings[tag] = dict(count=len(warning_lines), examples=warning_lines[:3])
        assert names and len(names) == len(set(names))
        hashes = {n:hashlib.sha256((folder/(n+'.png')).read_bytes()).hexdigest() for n in names}
        assert all(review['sha256'][f'analysis/{tag}/{n}.png'] == h for n,h in hashes.items())
        runs.append(dict(tag=tag, **run, metrics=metrics, observed_screenshots=names, image_sha256=hashes))
        files = ['run.json','metrics.json','probe.lua','log.txt','reader_calls.tsv']+[n+'.png' for n in names]
        files += [n for n in ['frames.tsv','calls.tsv','party.tsv','stress.json'] if (folder/n).exists()]
        evidence += [f'analysis/{tag}/{n}' for n in files]
        evidence += [f'analysis/{tag}_schedule.json', f'analysis/{tag}_controller.lua']
    assert sum(len(r['observed_screenshots']) for r in runs) == 553
    assert sum(r['metrics']['frames'] for r in runs) == 37500

    stable = []
    for tag,a,b in [('examine',106,708),('formation',112,2599),('distinct',112,2550),
                    ('onset',505,799),('repeated',1406,2058),('inntalk',1420,2158),
                    ('equipment',107,2100),('nomagic',107,1700)]:
        rows = interval('v15f_'+tag,a,b)
        assert all(r[5] == '0' and r[12] == '0001' for r in rows), tag
        stable.append(dict(tag='v15f_'+tag,start=a,end=b,endpoint_transitions=transitions(rows)))
    onset = interval('v15f_onset',0,504)
    assert all(r[5]=='255' and r[12]=='0000' for r in onset)
    assert all(r[9]=='0001' for r in interval('v15f_onset',505,799))
    hidden = []
    for tag,a,b in [('innsleep',990,1513),('sleepedge',990,1513),('examine',710,999),
                    ('mapreturn',321,706),('mapreturn',1005,1499),('transition',321,599),
                    ('repeated',2605,3199),('distinct',2560,2699)]:
        assert all(r[5]=='255' and r[12]=='0000' for r in interval('v15f_'+tag,a,b)), tag
        hidden.append(dict(tag='v15f_'+tag,start=a,end=b))
    assert read('analysis/v15base_formation/run.json')['sha1'] == OLD
    perf = {}
    for label,start,end in [('entry',1100,1350),('swap',1850,2190)]:
        old = latency('v15base_formation',start,end)
        new = latency('v15f_formation',start,end)
        assert new < old, (label,old,new)
        perf[label] = dict(baseline_frames=old,current_frames=new,
                           baseline_ms_at_60fps=round(old*1000/60,1),current_ms_at_60fps=round(new*1000/60,1))
    assert perf['entry']['baseline_frames'] == 20 and perf['entry']['current_frames'] == 12
    assert perf['swap']['baseline_frames'] == 182 and perf['swap']['current_frames'] == 39
    assert latency('v15f_distinct',1850,2190) == 55
    baseline_rows = interval('v15base_formation',1090,1400)
    assert transitions(baseline_rows) == 2
    party = table('v15f_distinct','party.tsv')
    original = ['11/7','22/14','33/21','44/28','55/35','66/42']
    swapped = [original[i] for i in [0,2,1,3,4,5]]
    assert party == [['1300']+original,['1800']+original,['2000']+swapped,['2500']+swapped]

    protected = read('analysis/v15_baseline/protected_inputs.json')
    live = read('analysis/v15_baseline/resume_live_save.json')
    for name, meta in protected.items():
        path = Path(name)
        if path == Path(live['path']): meta = live
        data = path.read_bytes()
        assert len(data)==meta['size'] and sha(data)==meta['sha1'], name
    assert hashlib.sha256(Path(live['path']).read_bytes()).hexdigest() == live['sha256']
    fixture = (R/'analysis/v15_baseline/current-save.srm').read_bytes()
    assert sha(fixture) == 'c9623b81d83dfadf1b29c9bd13e7709cb7af8043'
    for run in runs:
        if run['tag'] in {'v15f_boot','v15f_dice'}: continue
        assert (R/f'analysis/{run["tag"]}/sram.bin').read_bytes()[:8192] == fixture[:8192], run['tag']
    boot_sram = (R/'analysis/v15f_boot/sram.bin').read_bytes()[:8192]
    assert (R/'analysis/v15f_dice/sram.bin').read_bytes()[:8192] == boot_sram
    limits = [
        'Scoped exact-build regression, not a full playthrough or proof of every menu.',
        'Formation entry and swap timings include native work; distinct-value six-member swap takes 55 frames. No zero-latency claim.',
        'Short native close transitions remain, including sleep-route endpoint 176 at1773, 0 at1775, 255 at1777.',
        'Six-member fixtures inject isolated WRAM. 16 fixture routes preserve gameplay SRAM; fresh boot/dice use separate initial SRAM and match each other. Current live save is independently preserved.',
        'Screenshot review is sampled. NPC onset and sleep coverage do not establish every dialogue/event path.',
        'Mesen logs include uninitialized-memory warnings; no script errors, overflow or abnormal exit were observed.'
    ]
    assertions = dict(status='PASS',release_sha1=SHA,baseline_sha1=OLD,
        stable_intervals=stable,hidden_intervals=hidden,npc_onset_first_publish_frame=505,
        formation_latency=perf,distinct_swap_frames=55,formation_reorder=party,
        hud_width_px=72,hud_interior_px=56,portrait_dialogue_x=[8,248],right_margin_px=8,
        protected_inputs_unchanged=True,fixture_routes_first_8k_unchanged=16,
        fresh_boot_dice_first_8k_equal=True,fresh_boot_gameplay_sram_sha1=sha(boot_sram),
        live_save_preserved_sha1=live['sha1'],probe_fixture_sha1=sha(fixture),warnings=warnings,limitations=limits)
    write('reports/menu_v15_assertions.json',assertions)
    evidence += ['reports/menu_v15_assertions.json','tools/finalize_menu_v15.py']
    evidence += ['analysis/'+n for n in ['run_v15.py','run_v15_extra.py','run_v15_targeted.py',
        'run_v15_final_transition.py','v15_observer.lua','run_v09_ui.py','v11f_field_controller.lua','v07_field_stress.lua']]
    evidence += ['analysis/v15base_formation/'+n for n in ['run.json','metrics.json','frames.tsv','calls.tsv']]
    previous = read('reports/runtime_validation.json')
    if previous['release_sha1'] != SHA:
        assert previous['release_sha1'] == OLD
        archive = R/'reports/runtime_validation_v0.14.json'
        if archive.exists(): assert json.loads(archive.read_text('utf8'))==previous
        else: write('reports/runtime_validation_v0.14.json',previous)
    write('reports/runtime_validation.json',dict(release_sha1=SHA,release_crc32=binary['output']['crc32'],
        stage='human QA candidate',emulator='Mesen 2.2.1',current_runs=runs,
        evidence_files=sorted(set(evidence)),notes=limits,
        not_run=['full playthrough; comprehensive battle/shop/ending/credits; all spells',
            'all Copy/Erase branches; save-write/reload; Options persistence',
            'HP/MP above99; other emulators/hardware; exhaustive source discovery']))
    print('PASS: 18 routes, 37,500 frames, 553 reviewed images; Formation entry20->12 / swap182->39 frames')

if __name__ == '__main__': main()
