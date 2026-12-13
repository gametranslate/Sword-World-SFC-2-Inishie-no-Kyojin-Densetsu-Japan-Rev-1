from pathlib import Path, PurePosixPath
from collections import Counter
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile

root = Path(__file__).resolve().parents[1]
ws = root / 'analysis/cross_audit_v20_v5/audit_ws'
archive = root / 'handoff/SwordWorld2-v0.20-CROSS_AUDIT_V5-session00.zip'
sha = lambda b: hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(archive) as bundle:
    z = bundle
    assert z.testzip() is None
    names = z.namelist()
    assert len(names) == len(set(names))
    for name in names:
        p = PurePosixPath(name)
        assert p.parts[0] == 'audit_ws' and not p.is_absolute()
        assert '..' not in p.parts and '\\' not in name and ':' not in name
        assert p.suffix.lower() not in {'.sfc', '.smc', '.srm', '.sav', '.mss', '.state', '.bps', '.ips', '.bin', '.dmp'}
        assert 'results' not in p.parts
    manifest = json.loads(z.read('audit_ws/SHA256SUMS.json'))
    assert set(names) == {'audit_ws/' + n for n in manifest} | {'audit_ws/SHA256SUMS.json'}
    assert z.read('audit_ws/SHA256SUMS.json') == (ws / 'SHA256SUMS.json').read_bytes()
    for rel, expected in manifest.items():
        raw = z.read('audit_ws/' + rel)
        assert len(raw) == expected['bytes'] and sha(raw) == expected['sha256'], rel
        assert raw == (ws / rel).read_bytes(), rel
    plan = json.loads(z.read('audit_ws/plan.json'))
    progress = json.loads(z.read('audit_ws/progress.json'))
    package = json.loads(z.read('audit_ws/package_validation.json'))
    assert progress == {'done': {}} and package['semantic_audit'] == 'NOT_STARTED'
    assert Counter(c['type'] for c in plan['chunks']) == {'full': 61, 'global': 2}
    raw_master = z.read('audit_ws/src/master.tsv')
    assert raw_master == (root / 'data/master.tsv').read_bytes()
    lines = raw_master.decode('utf-8-sig').splitlines()
    idcol = lines[0].split('\t').index('id')
    ids = [line.split('\t')[idcol] for line in lines[1:] if line]
    assert len(ids) == len(set(ids)) == 5881
    coverage = Counter(i for c in plan['chunks'] if c['type'] == 'full' for i in c['ids'])
    assert coverage == Counter(ids)
    assert sha(raw_master) == plan['master_sha256'] == package['master']['sha256']
    assert len(package['hot_ids']) == 6 and set(package['hot_ids']) <= set(ids)
    with zipfile.ZipFile(Path.home()/'Desktop/CROSS_AUDIT_V5.zip') as template:
        for name in ['audit.py', 'CROSS_AUDIT_HANDOFF_V5.md']:
            assert z.read('audit_ws/' + name) == template.read(name)
    source = root / 'handoff' / package['source_handoff']['name']
    assert sha(source.read_bytes()) == package['source_handoff']['sha256']
    with zipfile.ZipFile(source) as original:
        master_names = [n for n in original.namelist() if n.endswith('data/master.tsv')]
        assert len(master_names) == 1
        assert original.read(master_names[0]) == raw_master
    with tempfile.TemporaryDirectory(prefix='cross_audit_zip_check_', dir=root / 'analysis') as td:
        z.extractall(td)
        result = subprocess.run([sys.executable, '-X', 'utf8', 'audit.py', 'status', '--ws', '.'], cwd=Path(td) / 'audit_ws', capture_output=True, text=True, encoding='utf-8', check=True)
        print(result.stdout.strip())
        assert json.loads((Path(td) / 'audit_ws/progress.json').read_text()) == {'done': {}}

prompt = root / 'handoff/SwordWorld2-v0.20-START_AUDIT_PROMPT.txt'
shutil.copyfile(ws / 'START_AUDIT_PROMPT.txt', prompt)
assert prompt.read_bytes() == (ws / 'START_AUDIT_PROMPT.txt').read_bytes()
report = {
    'status': 'PACKAGE_CHECKS_PASS', 'semantic_audit': 'NOT_STARTED',
    'zip': archive.name, 'bytes': archive.stat().st_size,
    'sha256': sha(archive.read_bytes()), 'files_verified': len(names),
    'total_rows': len(ids), 'full_chunks': 61, 'global_chunks': 2, 'hot_rows': 6,
    'checks': ['ZIP CRC and safe unique members', 'All member bytes and SHA256 match manifest and workspace', 'Master matches current catalog and v20 handoff', 'Template files match original V5 ZIP', 'Every master ID covered exactly once in full chunks', 'Extracted workspace status works and progress remains empty', 'No ROM, SRAM, savestate, dump, patch or result files'],
}
(root / 'reports/cross_audit_v20_v5_export_validation.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
archive.with_suffix('.zip.sha256').write_text(report['sha256'] + '  ' + archive.name + '\n', encoding='ascii')
print(json.dumps(report, indent=2))
