"""Verify and deliver the completed v0.4 build without touching user saves."""
from pathlib import Path
import datetime, hashlib, json, sys, zipfile, zlib

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / 'tools'))
from apply_bps import apply

VERSION = 'v0.4-charcreate-humanQA'
EXPECTED = '629831672b297b27b37444e20dd020ed944f9e34'

def read(rel):
    return json.loads((R / rel).read_text('utf8'))

def digest(data):
    return dict(size=len(data), sha1=hashlib.sha1(data).hexdigest(), crc32=f'{zlib.crc32(data):08X}')

def deliver(path, data):
    temporary = path.with_name(path.name + '.v04-delivery-tmp')
    assert not temporary.exists()
    with temporary.open('xb') as f:
        f.write(data)
    assert temporary.read_bytes() == data
    temporary.replace(path)

binary = read('build/binary_validation.json')
runtime = read('reports/runtime_validation.json')
packaged = read('reports/package_validation.json')
cfg = read('data/project.json')
assert binary['version'] == VERSION
assert binary['output']['sha1'] == runtime['release_sha1'] == EXPECTED
assert packaged['status'] == 'PASS' and packaged['output'] == binary['output']
clean = (R / cfg['clean_rom']).read_bytes()
output = (R / cfg['build_rom']).read_bytes()
patch_name = f'SwordWorld2-English-{VERSION}.bps'
patch = (R / 'build' / patch_name).read_bytes()
assert digest(clean) == binary['clean']
assert digest(output) == binary['output']
assert digest(patch) == binary['patch'] == packaged['patch']
assert apply(clean, patch) == output

archive = R / 'handoff' / f'SwordWorld2-English-{VERSION}.zip'
assert archive.stat().st_size < 30 * 1024 * 1024
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    names = z.namelist()
    manifest = json.loads(z.read('SHA256SUMS.json'))
    assert len(names) == len(set(names))
    assert set(names) == set(manifest) | {'SHA256SUMS.json'}
    for name, info in manifest.items():
        data = z.read(name)
        assert len(data) == info['bytes'] and hashlib.sha256(data).hexdigest() == info['sha256']
        assert Path(name).suffix.lower() not in {'.sfc', '.smc', '.srm', '.sav', '.mss', '.state', '.ss0'}
        assert hashlib.sha1(data).hexdigest() not in {binary['clean']['sha1'], EXPECTED}
    assert z.read('build/' + patch_name) == patch
    assert json.loads(z.read('reports/package_validation.json')) == packaged

ready_rom = R / 'SwordWorld2-English.sfc'
previous = ready_rom.read_bytes()
assert hashlib.sha1(previous).hexdigest() == 'd3c33d19b31ff2aebdb332d202eaa5f17ec0207a'
backup = R / 'analysis/v04_previous_delivery/SwordWorld2-English.sfc'
backup.parent.mkdir(parents=True, exist_ok=True)
assert not backup.exists()
with backup.open('xb') as f:
    f.write(previous)
assert backup.read_bytes() == previous
live_save = (Path.home()/r'Documents\MesenCE\Saves\SwordWorld2-English.srm')
save_before = hashlib.sha1(live_save.read_bytes()).hexdigest()
deliver(ready_rom, output)
ready_patch = R / patch_name
assert not ready_patch.exists()
deliver(ready_patch, patch)
assert ready_rom.read_bytes() == output == apply(clean, ready_patch.read_bytes())
assert hashlib.sha1(live_save.read_bytes()).hexdigest() == save_before
proof = dict(version=VERSION, status='PASS', checked_at=datetime.datetime.now().astimezone().isoformat(),
    ready_rom=str(ready_rom), ready_patch=str(ready_patch), zip=str(archive),
    rom=binary['output'], patch=binary['patch'], root_matches_build=True, root_matches_replay=True,
    zip_manifest_verified=True, zip_excludes_rom_save_state=True,
    zip_bytes=archive.stat().st_size, zip_files=len(names), zip_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
    previous_delivery_backup=str(backup), user_save_unchanged_during_delivery=True,
    user_save_sha1_at_delivery=save_before,
    save_note='The live save is newer than the historical regression fixture; it was read for hashing only, never replaced by the fixture.')
(R / 'reports/delivery_validation_v0.4.json').write_text(json.dumps(proof, indent=2), 'utf8')
print(json.dumps(proof, indent=2))
