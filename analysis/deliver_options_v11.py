"""Publish only the exact reviewed v0.11 candidate after isolated ZIP rebuild."""
from pathlib import Path
import hashlib
import json
import sys
import zipfile

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / 'tools'))
from apply_bps import apply

V = 'v0.11-options-latency-humanQA'
SHA = '6e8889cbd0f1a7fafd501aaf1ec072eb5155adc2'
OLD = '9886789fac7d2b2e4fc0d97358d0e03cc18f84e2'
OLD_ZIP = '23e95a01476c3875fe526a5d5d568b4208a6bb2fd480b37a797bc1ce3d9bb437'


def sha(data):
    return hashlib.sha1(data).hexdigest()


def read(rel):
    return json.loads((R / rel).read_text('utf8'))


def main():
    binary = read('build/binary_validation.json')
    runtime = read('reports/runtime_validation.json')
    package = read('reports/package_validation.json')
    checks = read('reports/options_v11_assertions.json')
    perf = read('reports/options_v11_performance.json')
    assert binary['version'] == V
    assert runtime['release_sha1'] == binary['output']['sha1'] == checks['release_sha1'] == perf['release_sha1'] == SHA
    assert package['status'] == checks['status'] == perf['status'] == 'PASS'
    assert package['output'] == binary['output'] and package['patch'] == binary['patch']
    assert binary['checks']['catalog_block'] == 0
    assert all(v == 'PASS' for k, v in binary['checks'].items() if k != 'catalog_block')
    assert all(package[k] == 'PASS' for k in ('extract_zip_crc', 'fresh_tool_download', 'extracted_release_command', 'rom_identical', 'bps_identical'))
    assert package['master_unchanged']
    assert checks['help_options_total'] == 35
    assert checks['movement']['frames'] == 651 and checks['movement']['changed_hud_frames'] == 0
    assert checks['dice']['rounds'] == 2 and checks['dice']['rolls'] == 20
    assert checks['dice_background']['samples'] == 124 and checks['dice_background']['background_matches']
    assert checks['cursor_blink_phases'] == 2
    assert checks['known_six_member_field_bevel_clip']['pixels'] == 23
    assert checks['protected_inputs_unchanged']
    runs = runtime['current_runs']
    assert len(runs) == 23 and all(x['sha1'] == SHA and x['exit_code'] == 0 and x['metrics']['overflow'] == 0 for x in runs)
    frames = sum(x['metrics']['frames'] for x in runs)
    images = sum(len(x['observed_screenshots']) for x in runs)
    assert (frames, images) == (75501, 485)
    assert [(x['before'], x['after']) for x in perf['visible_timings']] == [(33, 10), (35, 11), (31, 9), (51, 15), (9, 4), (7, 4), (11, 6), (9, 6)]

    rom = R / 'build/SwordWorld2-English.sfc'
    patch = R / f'build/SwordWorld2-English-{V}.bps'
    ready = R / 'SwordWorld2-English.sfc'
    ready_patch = R / patch.name
    rom_data, patch_data = rom.read_bytes(), patch.read_bytes()
    assert sha(rom_data) == SHA and sha(patch_data) == binary['patch']['sha1']
    assert sha(ready.read_bytes()) in {OLD, SHA}, 'Unexpected root ROM; no overwrite'
    assert not ready_patch.exists() or ready_patch.read_bytes() == patch_data
    backup = R / 'analysis/v11_baseline/SwordWorld2-English-v0.10.sfc'
    assert sha(backup.read_bytes()) == OLD
    if sha(ready.read_bytes()) == OLD:
        assert ready.read_bytes() == backup.read_bytes()
    old_zip = R / 'handoff/SwordWorld2-English-v0.10-status-help-humanQA.zip'
    assert hashlib.sha256(old_zip.read_bytes()).hexdigest() == OLD_ZIP
    protected = read('analysis/v11_baseline/protected_inputs.json')

    def check_protected():
        for name, meta in protected.items():
            path = Path(name)
            if path == ready:
                continue
            data = path.read_bytes()
            assert sha(data) == meta['sha1'] and len(data) == meta['size'], name

    check_protected()
    zpath = R / f'handoff/SwordWorld2-English-{V}.zip'
    assert zpath.stat().st_size < 30 * 1024 * 1024
    with zipfile.ZipFile(zpath) as z:
        assert z.testzip() is None
        manifest = json.loads(z.read('SHA256SUMS.json'))
        assert len(z.namelist()) == len(set(z.namelist()))
        assert set(z.namelist()) == set(manifest) | {'SHA256SUMS.json'}
        for name, meta in manifest.items():
            path = Path(name)
            assert not path.is_absolute() and '..' not in path.parts
            assert path.suffix.lower() not in {'.sfc', '.smc', '.srm', '.mss', '.state', '.dmp', '.dump'}
            assert 'runtime' not in path.parts and '__pycache__' not in path.parts
            data = z.read(name)
            assert len(data) == meta['bytes'] and hashlib.sha256(data).hexdigest() == meta['sha256']
            assert sha(data) not in {binary['clean']['sha1'], SHA, OLD}
            if path.suffix.lower() == '.bin':
                assert name.startswith('adapter/assets/'), name
        assert [n for n in manifest if n.endswith('.bps')] == ['build/' + patch.name]
        assert z.read('build/' + patch.name) == patch_data
        for rel in ('reports/runtime_validation.json', 'reports/options_v11_assertions.json', 'reports/options_v11_performance.json',
                    'reports/package_validation.json', f'reports/REPORT_{V}.md', 'README_VI.md', 'KNOWN_ISSUES.md',
                    'reports/HUMAN_QA.md', 'docs/REBUILD.md', 'bugs.tsv', 'DECISIONS.md', 'data/master.tsv'):
            assert z.read(rel) == (R / rel).read_bytes(), f'ZIP has stale {rel}'
    ziphash = hashlib.sha256(zpath.read_bytes()).hexdigest()
    assert zpath.with_suffix('.zip.sha256').read_text('ascii').split()[0] == ziphash
    clean = R / 'rom/Sword World SFC 2 - Inishie no Kyojin Densetsu (Japan) (Rev 1).sfc'
    clean_data = clean.read_bytes()
    assert sha(clean_data) == binary['clean']['sha1']
    replayed = apply(clean_data, patch_data)
    assert replayed == rom_data

    # Exact known targets only; old ROM is already preserved and verified above.
    for target, data in ((ready_patch, patch_data), (ready, rom_data)):
        pending = target.with_name(target.name + '.v011-pending')
        assert pending.parent.resolve() == R.resolve() and not pending.exists()
        pending.write_bytes(data)
        assert pending.read_bytes() == data
        pending.replace(target)
    assert ready.read_bytes() == rom_data == replayed and ready_patch.read_bytes() == patch_data
    check_protected()
    assert hashlib.sha256(old_zip.read_bytes()).hexdigest() == OLD_ZIP
    proof = dict(status='PASS', version=V, output=binary['output'], patch=binary['patch'],
                 ready_rom=str(ready), ready_patch=str(ready_patch), zip=str(zpath), zip_bytes=zpath.stat().st_size,
                 zip_sha256=ziphash, root_rom_equals_build_and_replay=True, manifest_members=len(manifest),
                 prior_root_backup=str(backup), runtime_routes=len(runs), runtime_frames=frames,
                 reviewed_screenshots=images, stable_walking_frames=651, protected_inputs_unchanged=True,
                 live_save_preserved_sha1=checks['live_save_preserved_sha1'],
                 known_six_member_field_bevel_clip='OPEN FIELD-018')
    (R / 'reports/delivery_validation_v0.11.json').write_text(json.dumps(proof, indent=2), 'utf8')
    print(json.dumps(proof, indent=2))


if __name__ == '__main__':
    main()
