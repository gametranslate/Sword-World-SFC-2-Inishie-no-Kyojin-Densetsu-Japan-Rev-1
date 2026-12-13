#!/usr/bin/env python3
"""End-to-end test of tools/lean.py on a synthetic 3,000-line game. Run: python3 tests/test_lean.py"""
import io, json, os, random, shutil, sys, tempfile, zipfile, contextlib
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / 'tools'))
import lean  # noqa: E402

def run(root, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = lean.main(['--root', str(root), *args])
    return rc, buf.getvalue()

def tsv(rows):
    return '\n'.join('\t'.join(r) for r in rows) + '\n'

def make_project():
    root = Path(tempfile.mkdtemp(prefix='lean_test_'))
    shutil.copytree(KIT / 'tools', root / 'tools')
    shutil.copytree(KIT / 'templates', root / 'templates')
    rc, out = run(root, 'init'); assert rc == 0, out
    cfg = json.loads((root / 'data' / 'project.json').read_text())
    cfg.update(project_id='test', game='Test Quest', batch_size=500)
    cfg['limits']['dialogue'].update(max_line=24, max_lines=3)
    cfg['limits']['item'].update(max_line=12)
    (root / 'data' / 'project.json').write_text(json.dumps(cfg))
    rnd = random.Random(1)
    rows = [lean.MASTER_COLS]
    common = ['はい', 'いいえ', 'なんだと！？', 'ここは江戸の町だ。']
    n = 0
    for sc in range(120):
        for k in range(24):
            n += 1
            jp = rnd.choice(common) if rnd.random() < 0.25 else f'台詞{n}です。[n]金は{n % 97}両だ。'
            spk = rnd.choice(['hero', 'npc', ''])
            rows.append([f'EV{sc:03d}_{k:02d}', f'S{sc:03d}', spk, 'dialogue', jp, '', 'todo', ''])
    for i in range(120):
        rows.append([f'ITEM{i:03d}', 'ITEMS', '', 'item', f'くすり{i}', '', 'todo', ''])
    (root / 'data' / 'master.tsv').write_text(tsv(rows), encoding='utf-8')
    (root / 'data' / 'glossary.tsv').write_text(tsv([lean.GLOSS_COLS, ['江戸', 'Edo', 'place', ''], ['両', 'ryo', 'unit', '']]), encoding='utf-8')
    return root

def fake_translate(jp, rid):
    import re
    if jp == 'はい': return 'Yes.'
    if jp == 'いいえ': return 'No.'
    if jp.startswith('なんだと'): return 'What?!'
    if '江戸' in jp: return 'This is the town of Edo.'
    m = re.match(r'台詞(\d+)です。\[n\]金は(\d+)両だ。', jp)
    if m: return f'Line {m.group(1)}.[n]That costs {m.group(2)} ryo.'
    m = re.match(r'くすり(\d+)', jp)
    if m: return f'Medicine{m.group(1)}'
    return 'X'

def main():
    root = make_project()
    total = 120 * 24
    loops = 0
    while True:
        rc, out = run(root, 'next')
        assert rc == 0, out
        if out.startswith('HẾT'):
            break
        name = out.split('\t')[0]
        b = lean.read_tsv(root / 'batches' / 'pending' / f'{name}.tsv', lean.BATCH_COLS)
        work = [r for r in b if r['ctx'] != '1' and not r['dup_of']]
        assert len(work) <= 750, len(work)
        outrows = [['id', 'en', 'note']]
        for i, r in enumerate(work):
            en = fake_translate(r['jp'], r['id'])
            if loops == 0 and i == 3: en = 'Line[wait] extra token.'      # TOKENS block
            if loops == 0 and i == 5: en = 'まだ日本語'                    # JP_LEFT block
            if loops == 0 and i == 7: en = 'This line is far too long for the box[n]ok'  # WIDTH block
            if loops == 1 and i == 2: continue                              # missing row -> stays todo
            note = '? unsure who speaks' if i == 9 else ''
            outrows.append([r['id'], en, note])
        (root / 'batches' / 'pending' / f'{name}.out.tsv').write_text(tsv(outrows), encoding='utf-8')
        rc, out = run(root, 'check', name)
        if loops == 0:
            assert rc == 1 and 'TOKENS' in out and 'JP_LEFT' in out and 'WIDTH' in out, out
        rc, out = run(root, 'merge', name); assert rc == 0, out
        assert out.startswith(f'merge {name}'), out
        loops += 1
        assert loops < 40
    m = lean.load_master(root)
    st = {s: sum(r['status'] == s for r in m) for s in lean.STATUSES}
    assert len(m) == total + 120
    assert st['todo'] == 0, st
    assert st['flag'] >= 3, st   # the 3 broken lines (+ their duplicates in the same batch)
    nflag = st['flag']
    yes = [r for r in m if r['jp'] == 'はい']
    assert all(r['en'] == 'Yes.' for r in yes), 'dedupe propagation'
    # flag pass
    rc, out = run(root, 'next', '--flags'); name = out.split('\t')[0]
    b = [r for r in lean.read_tsv(root / 'batches' / 'pending' / f'{name}.tsv', lean.BATCH_COLS) if r['ctx'] != '1']
    assert all(r['note'].startswith('BLOCK') for r in b)
    assert len(b) == nflag, (len(b), nflag)
    fix = [['id', 'en', 'note']] + [[r['id'], fake_translate(r['jp'], r['id']), ''] for r in b]
    (root / 'batches' / 'pending' / f'{name}.out.tsv').write_text(tsv(fix), encoding='utf-8')
    rc, out = run(root, 'merge', name); assert rc == 0, out
    m = lean.load_master(root)
    assert sum(r['status'] == 'flag' for r in m) == 0
    # check --all clean of BLOCK
    rc, out = run(root, 'check', '--all'); assert rc == 0, out
    # apply with conflict detection
    r0, r1 = [r for r in m if r['en'].startswith('Line')][:2]
    (root / 'audit' / 'audit_changes.tsv').write_text(tsv([['id', 'en_old', 'en_new', 'reason'],
        [r0['id'], r0['en'], r0['en'].replace('Line', 'Verse'), 'test'],
        [r1['id'], 'WRONG OLD', 'zzz', 'conflict']]), encoding='utf-8')
    rc, out = run(root, 'apply', 'audit/audit_changes.tsv', '--tag', 'audit'); assert rc == 0, out
    assert 'xung đột en_old 1' in out, out
    m = lean.load_master(root)
    a0 = next(r for r in m if r['id'] == r0['id'])
    assert a0['en'].startswith('Verse') and a0['note'].startswith('audit:'), a0
    # wrap
    lim = lean.Text(lean.load_cfg(root), root)
    w = lim.wrap('This is a rather long sentence that must wrap across lines and pages for sure ok', 'dialogue')
    for page in lim.pages(w):
        assert len(page) <= 3 and all(lim.width(l) <= 24 for l in page), w
    # readback
    dump = [['id', 'text']] + [[r['id'], r['en']] for r in m]
    dump[5][1] = 'corrupted'
    (root / 'build' / 'readback.tsv').write_text(tsv(dump), encoding='utf-8')
    rc, out = run(root, 'readback', 'build/readback.tsv'); assert rc == 1 and 'lệch 1' in out, out
    # scenes + status + handoff
    rc, out = run(root, 'scenes', '--kind', 'dialogue'); assert rc == 0 and '120 file' in out, out
    rc, out = run(root, 'status'); assert rc == 0 and '100.0%' in out, out
    (root / 'adapter' / 'build.py').write_text('print(1)\n')
    (root / 'adapter' / 'big.sfc').write_bytes(b'\0' * 1024)
    rc, out = run(root, 'handoff'); assert rc == 0, out
    zp = sorted((root / 'handoff').glob('*.zip'))[-1]
    with zipfile.ZipFile(zp) as z:
        names = set(z.namelist())
    for need in ['data/master.tsv', 'data/glossary.tsv', 'GAME_BRIEF.md', 'handoff_info.json', 'adapter/build.py', 'audit/issues_all.tsv']:
        assert need in names, (need, names)
    assert 'adapter/big.sfc' not in names
    # migrate from v1.1 catalog
    root2 = make_project()
    cat = root2 / 'catalog.tsv'
    cat.write_text(tsv([['stable_id', 'source_jp', 'speaker_id', 'event_id', 'text_kind', 'english_current', 'comments'],
                        ['A1', 'はい', 'hero', 'EV1', 'DIALOGUE', 'Yes.', ''], ['A2', 'いいえ', 'hero', 'EV1', 'DIALOGUE', '', '']]), encoding='utf-8')
    rc, out = run(root2, 'migrate', '--catalog', str(cat)); assert rc == 2, out   # master has data -> refuse
    rc, out = run(root2, 'migrate', '--catalog', str(cat), '--force'); assert rc == 0, out
    m2 = lean.load_master(root2)
    assert [r['status'] for r in m2] == ['done', 'todo'] and m2[0]['kind'] == 'dialogue'
    print(f'OK: {loops} mẻ, {total + 120} dòng, handoff {zp.name}')
    shutil.rmtree(root); shutil.rmtree(root2)

if __name__ == '__main__':
    main()
