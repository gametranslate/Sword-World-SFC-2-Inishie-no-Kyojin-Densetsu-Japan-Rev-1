"""Finalize evidence/docs only; never patch a ROM, restore saves or run old audits."""
from pathlib import Path
import csv, hashlib, json
from PIL import Image

R = Path(__file__).resolve().parents[1]
VERSION = 'v0.16-guild-menu-humanQA'
SHA = 'ff5c388f8ea9f54adbbced367378357f221c45c4'
CRC = '28E0979E'
def read(rel): return json.loads((R / rel).read_text('utf8'))
def digest(rel, kind='sha256'): return hashlib.new(kind, (R / rel).read_bytes()).hexdigest()
def write(rel, value): (R / rel).write_text(value, encoding='utf8')
def dump(rel, value): write(rel, json.dumps(value, ensure_ascii=False, indent=2) + '\n')

binary = read('build/binary_validation.json')
assert binary['version'] == VERSION and binary['output']['sha1'] == SHA
assert digest('build/SwordWorld2-English.sfc', 'sha1') == SHA
protected = read('analysis/v16_baseline/protected.json')
for label, meta in protected.items():
    b = Path(meta['path']).read_bytes()
    assert hashlib.sha1(b).hexdigest() == meta['sha1'], f'Protected file changed: {label}'
    assert len(b) == meta['size']

# Explicit reviewed manifests: superseded v16h/i and unreviewed dense Inn captures are excluded.
selected = {
 'v16j': 'buyitems buyrunes buystaff discardback discardfull discardno equipmulti formation guildcancel heartdone magic reloadfixture runedone savefixture saveyes staffdone world'.split(),
 'v16k': 'examine innentry onset savecancel'.split(),
 'v16l': 'innreturn innsleep'.split(),
}
manifests = [f'analysis/{prefix}_{route}_review_selection.json'
             for prefix, routes in selected.items() for route in routes]
manifests.append('analysis/v16k_onset_dense_selection.json')
images = sorted({p for m in manifests for p in read(m)})
ledger = {p: digest(p) for p in images}
dump('reports/v16_reviewed_images.json', dict(release_sha1=SHA,
    inherited_review='Reviewed in this continuous repair session; contact-sheet selection manifests retained.',
    count=len(images), images=ledger, manifests=manifests))

tags = [f'{prefix}_{route}' for prefix, routes in selected.items() for route in routes]
tags += ['v16j_field', 'v16j_exit', 'v16j_save', 'v16l_innwalk', 'v16l_inntalk']
tags = sorted(set(tags))
runs = []
evidence = set(manifests + images)
for tag in tags:
    folder = f'analysis/{tag}'
    run = read(folder + '/run.json')
    metrics = read(folder + '/metrics.json')
    assert run['sha1'] == SHA and run['exit_code'] == 0
    assert metrics['initialized'] and metrics['overflow'] == 0
    assert metrics['max_compact_tiles'] <= metrics['capacity'] == 186
    state = run['checkpoint_input']
    if state:
        parent = Path(state.strip('"')).parent
        assert json.loads((parent / 'run.json').read_text('utf8'))['sha1'] == SHA
    runs.append(dict(tag=tag, **run, metrics=metrics,
        observed_screenshots=[p for p in images if p.startswith(folder + '/')],
        scope='Supporting route only' if not any(p.startswith(folder + '/') for p in images) else 'Reviewed sampled images'))
    for name in ['run.json', 'metrics.json', 'frames.tsv', 'economy.tsv', 'timing.tsv', 'controller_phases.tsv']:
        if (R / folder / name).is_file(): evidence.add(folder + '/' + name)

party = [0x64, 0x80, 0x82, 0x83]
expected = {
 'v16j_field': (7800, [0x1411]),
 'v16j_heartdone': (5800, [0x1411]),
 'v16j_runedone': (4800, [0x145, 0x1411]),
 'v16j_staffdone': (7690, [0x12A, 0x1411]),
 'v16j_guildcancel': (7800, [0x1411]),
 'v16j_discardfull': (7800, []),
 'v16j_discardno': (7800, [0x1411]),
 'v16j_discardback': (7800, [0x1411]),
 'v16j_savefixture': (7654, [0x12A]),
 'v16j_reloadfixture': (7654, [0x12A]),
 'v16j_equipmulti': (7800, [0x1411, 0x12A]),
 'v16j_formation': (7800, [0x1411]),
 'v16k_savecancel': (7800, [0x1411]),
 'v16l_innsleep': (7720, [0x1411]),
 'v16l_innreturn': (7720, [0x1411]),
}
assertions = []
for tag, (funds, items) in expected.items():
    rel = f'analysis/{tag}/wram.bin'
    b = (R / rel).read_bytes()
    u = lambda a, n=2: int.from_bytes(b[a:a+n], 'little')
    got_items = [u(a) for a in range(0x1B95, 0x1BE3, 2) if u(a)]
    got_party = [u(0x671 + n*0x32) for n in range(4)]
    want_party = [0x64, 0x82, 0x80, 0x83] if tag == 'v16j_formation' else party
    assert u(0x7A1, 3) == funds and got_items == items and got_party == want_party, tag
    assertions.append(dict(tag=tag, status='PASS', funds=funds,
        inventory_words=[f'{v:04X}' for v in got_items],
        party_identity_words=[f'{v:04X}' for v in got_party],
        wram_sha256=digest(rel), private_source=rel))
reload = read('analysis/v16j_reloadfixture/run.json')
assert reload['checkpoint_input'] is None
assert '1340\tfield' in (R/'analysis/v16j_reloadfixture/controller_phases.tsv').read_text('utf8')
im = Image.open(R/'analysis/v16j_world/01800.png').convert('RGB')
bevel = [(206,198,181), (206,198,181), (90,90,99)]
for x in [20,180]: assert [im.getpixel((x,y)) for y in [149,150,151]] == bevel
assert Image.open(R/'analysis/v16l_innsleep/01100.png').convert('RGB').getbbox() is None
proof = dict(release_sha1=SHA, status='PASS', assertions=assertions,
    addresses=dict(funds='WRAM $07A1, 3 bytes', inventory='$1B95..$1BE2, words', party_identity='$0671+n*$32, words'),
    world_geometry=dict(status='PASS', sample='analysis/v16j_world/01800.png',
        left_and_hud_top=8, left_and_hud_bottom=151, bottom_bevel_rows=[149,150,151]),
    isolated_persistence=dict(status='PASS', saved_funds=7654, reloaded_funds=7654,
        saved_and_reloaded_inventory=['012A'], fresh_boot=True, reached_field_log_frame=1340,
        save_sram_sha256=digest('analysis/v16j_savefixture/sram.bin'),
        note='Fixture intentionally changed money/inventory in private WRAM; reload booted from its private SRAM, without a savestate.'),
    inn=dict(status='PASS_SAMPLED', charge=80, funds_before=7800, funds_after=7720,
        black_frame_1100_all_pixels_black=True,
        note='Reviewed confirmation, fade, black screen, restoration and return. Dense frames790..950 were not visually reviewed.'),
    protected_before_install=protected)
dump('reports/guild_v16_assertions.json', proof)

latency = read('reports/equip_latency_v16.json')
assert [r['latency_frames'] for r in latency['v16old_equipmulti']] == [31,32,32,30]
assert [r['latency_frames'] for r in latency['v16j_equipmulti']] == [8,6,6,6]
not_run = [
 'Full playthrough, comprehensive battle, ending and credits.',
 'Every menu/item/spell/dialogue branch; exhaustive frame-by-frame visual review.',
 'Save confirmation B branch, Options persistence, every Copy/Erase branch, HP/MP above99.',
 'Other emulators and physical hardware; native normal-party maximum independently verified.',
 'ALIGN-001 other static shop prices; SOURCE-003 exhaustive text-source coverage.',
]
notes = [
 'All current runs use the exact release SHA. v16h/i and historical reports are not current runtime evidence.',
 'Four original party members are used. Previous six-member fixtures were synthetic stress tests, not normal party capacity.',
 'Equip and save persistence use explicitly modified isolated inventory/money fixtures; no test code is included in the release ROM.',
 'Review of 21 distinct dialogue-onset images covers all63 captured frames398..460 via duplicate-image comparison. Inn dense frames790..950 are not reviewed.',
 'Harness exit success and cache metrics alone do not establish visual or gameplay correctness. Scope follows reviewed images and explicit WRAM assertions.',
 'Native transition/animation delays remain; the Equip latency comparison concerns four repeated selections in the same two-item fixture.',
]
for rel in ['reports/guild_v16_assertions.json', 'reports/v16_reviewed_images.json', 'reports/equip_latency_v16.json',
            'analysis/measure_v16_equip.py', 'analysis/run_v16.py', 'analysis/run_v16_more.py',
            'analysis/run_v16_final.py', 'analysis/run_v16_verify.py', 'analysis/run_v16_regression.py',
            'analysis/run_v16_sleep_regression.py', 'analysis/run_v09_ui.py',
            'analysis/v15_observer.lua', 'analysis/v16_economy.lua', 'analysis/v16_timing.lua',
            'analysis/v11f_field_controller.lua']:
    assert (R/rel).is_file(), rel
    evidence.add(rel)
for tag in ['v16old_equipmulti']:
    for name in ['run.json','metrics.json','fixture.txt','timing.tsv']:
        if (R/'analysis'/tag/name).is_file():evidence.add(f'analysis/{tag}/{name}')
old_runtime = R/'reports/runtime_validation.json'
if read('reports/runtime_validation.json')['release_sha1'] != SHA:
    archive = R/'reports/runtime_validation_v0.15.json'
    if not archive.exists():archive.write_bytes(old_runtime.read_bytes())
runtime = dict(release_sha1=SHA, release_crc32=CRC, stage='human QA candidate', emulator='Mesen 2.2.1',
    current_runs=runs, evidence_files=sorted(evidence), notes=notes, not_run=not_run)
dump('reports/runtime_validation.json', runtime)
frames = sum(r['frames_requested'] for r in runs)
max_tiles = max(r['metrics']['max_compact_tiles'] for r in runs)
summary = f'{len(runs)} tuyến trên đúng SHA phát hành, {frames:,} frame; {len(images)} ảnh trong danh sách đã xem. Cache tối đa {max_tiles}/186 tile, overflow 0.'

changes = '''- Khung điểm đến world map kéo xuống bằng đáy HUD của đội bốn người; giữ viền native.
- Mages’ Guild: lượng MP, mô tả, tiền, Staff/range và xác nhận dùng FE; tách vùng vẽ để không phá viền hay đè HUD.
- Equip giữ phần danh sách ổn định khi đổi đồ cùng kích thước khung; chỉ dựng lại phần chi tiết cần đổi.
- Discard và Save/Load hiện lại đúng cửa sổ/xác nhận; kiểm kết quả bỏ đồ, hủy và lưu rồi khởi động lại.
- Đồng bộ lề/con trỏ/header ở các đường Guild, Discard, Magic và menu liên quan đã kiểm. Giữ HUD72px, `HP 11/MP 7`, ẩn khi đi lại/ngủ.
'''
limits = '''- Đây là kiểm hồi quy có phạm vi; chưa full playthrough, toàn bộ battle/ending/credits, mọi menu/phép/đồ và nhánh thoại.
- Chưa kiểm nút B tại xác nhận Save, lưu Options qua restart, mọi Copy/Erase, HP/MP >99, emulator khác và máy thật.
- Ảnh chủ yếu được lấy mẫu. Onset Guild đã xem21 ảnh khác nhau trong63 frame398..460; chuỗi Inn790..950 chưa xem dày từng frame. Không khẳng định mọi chuyển tiếp đều không có lỗi một-frame.
- ALIGN-001 (các giá shop tĩnh ngoài tuyến Guild) và SOURCE-003 (đầy đủ mọi nguồn chữ) còn mở. Logo/bản quyền Nhật giữ nguyên;17 scan false positives không chèn; reachability của M005_004, M005_00C, M138_008, M149_00F, M16B_000 chưa rõ hết.
- Tên tối đa5 ký tự/11 byte; codec không hỗ trợ `[p]`. 100% catalog không chứng minh toàn bộ chữ trong game đã được tìm thấy.
- Năm note `?`;187 WARN glossary,131 WARN số,3 WARN inconsistency (M086_025/M086_027/U06E8C6);0 BLOCK. Khác biệt thuật ngữ theo ngữ cảnh chưa audit chéo; không tự sửa ngoài phạm vi bug.
- Những chuyển tiếp/animation native vẫn còn. Độ trễ Equip đo ở bốn lượt chuyển giữa hai món trong fixture riêng; không đại diện mọi menu.
- Đội6 người trước đây chỉ là fixture stress tổng hợp. Bản này dùng bốn thành viên thật; chưa kiểm độc lập giới hạn party gốc.
'''
write('KNOWN_ISSUES.md', f'# Hạn chế {VERSION}\n\nROM CRC32 **{CRC}**, SHA-1 **{SHA}**.\n\n'+limits)
write('README_VI.md', f'''# Sword World SFC 2 — English {VERSION}

Japan Rev1 Nhật → Anh, bản bàn giao human QA. Catalog5.873/5.873 (100%):5.463 done,410 keep,todo/flag0,năm note `?`.

## Dùng ngay

Mở `SwordWorld2-English.sfc` ở thư mục gốc:4.194.304 byte, CRC32 **{CRC}**, SHA-1 **{SHA}**. Giữ nguyên basename để dùng save thường. Mở lại/reset ROM mới; không dùng savestate bản cũ để đánh giá. Save đang chơi được giữ nguyên. ZIP không chứa ROM/SRAM/savestate.

## Áp patch

ROM sạch Japan Rev1 không copier header:2.097.152 byte, CRC32 **CB148365**, SHA-1 **a90412a32828fdf02968bf7b1f2efd57453ef031**. Dùng Floating IPS hoặc:

```powershell
python -X utf8 tools/apply_bps.py build/SwordWorld2-English-{VERSION}.bps "duong-dan-ROM-Nhat.sfc" SwordWorld2-English.sfc
```

## Sửa trong v0.16

{changes}
FE nguyên cỡ, nét trắng và bóng đen, bỏ lớp xám; `Hello = 19px`. Artwork: **Lil’ Manster translation team**.

## Kiểm tra

{summary} Xem `reports/runtime_validation.json` và `reports/guild_v16_assertions.json`.

Equip:31/32/32/30 →8/6/6/6 frame (~500–533 →100–133ms ở60fps) trên cùng fixture hai món, bốn thành viên. Save7654G + Mage Staff được nạp lại đúng sau fresh boot; Discard Yes bỏ đúng món, No/B giữ nguyên; mua Heart/Rune/Staff trừ đúng2000/3000/110G; ngủ trừ80G cho bốn người.

Readback5.873 dòng0 lệch/thiếu; round-trip5.856 record0 lệch;0 BLOCK. Chín script kiểm font/layout/numeric/UI đạt. Hai bộ áp BPS (Python/Flips), từ chối ROM sai và build lặp lại đạt. ZIP được giải nén/build độc lập; xem `reports/package_validation.json` sau đóng gói.

Chưa full playthrough hay kiểm hết menu/battle/ending. Hạn chế chi tiết: `KNOWN_ISSUES.md`; danh sách QA: `reports/HUMAN_QA.md`; báo cáo: `reports/REPORT_{VERSION}.md`; build một lệnh: `docs/REBUILD.md`.
''')
write('reports/HUMAN_QA.md', f'''# Human QA — {VERSION}

Dùng ROM CRC32 **{CRC}**; mở lại/reset rồi nạp save thường, không dùng state build cũ.

1. Với bốn thành viên, mở world map, cuộn điểm đến: đáy khung trái ngang HUD, viền nguyên, mũi tên không che chữ.
2. Mages’ Guild: đổi Mana Crystal10/20MP, Mage’s Heart, ba Rune, Staff; kiểm mô tả/giá/viền/FE và mua/hủy, Required Str/range1–10, không đè HUD.
3. Equipment: chuyển giữa nhiều món và thành viên; khung chi tiết xuất hiện nhanh, số/viền nguyên, không chớp tắt khi đổi.
4. System → Discard: chọn món, Yes/No/B; System → Save/Load: lưu, No/B, đóng ROM và nạp save thường. Nhánh B ở xác nhận Save chưa được probe lần này.
5. Magic: đổi mục, cuộn/back; mô tả và nhãn thẳng lề, chừa chỗ riêng cho icon/con trỏ.
6. Formation: đổi vị trí, đúng nhân vật và số liệu; NPC/Examine/Inn: không HUD hiện lẻ, ngủ ẩn HUD cả lúc đen, quay lại đi bộ thì HUD ẩn.
7. Kiểm tiếp các đường chưa phủ: Options persistence, shop khác, battle, ending/credits và toàn bộ playthrough.

Đã kiểm: {summary} Save/reload, số tiền/túi đồ và thứ tự Formation có assertions riêng. Chuỗi onset được xem dày; Inn được xem mẫu. Không gọi các tuyến này là kiểm toàn bộ game.

Gửi ảnh và thao tác tái hiện hoặc cập nhật `bugs.tsv`. Checkpoint lưu nội bộ, không phải yêu cầu dừng/chờ continue.
''')
report = f'''# Báo cáo {VERSION}

## Kết quả

Sẵn sàng bàn giao human QA trong phạm vi lỗi hiện tại. {summary}

{changes}
## Nhận diện

| File | Bytes | CRC32 | SHA-1 |
|---|---:|---|---|
'''
for label in ['clean','output','patch']:
    v=binary[label];report+=f"| {label} | {v['size']} | {v['crc32']} | {v['sha1']} |\n"
report += f'''
Catalog100%:5.463 done +410 keep,todo/flag0,năm note?. Build phát hành không chứa injection/fixture; fixture chỉ thuộc probe riêng. ROM sạch và SRAM đang chơi không bị sửa.

## Máy kiểm

Readback5.873 dòng0 lệch/thiếu; source round-trip5.856 record0 lệch. Chín script font/layout/FE/numeric/creation/field/status/Options/town đạt. Allocation/header/checksum, Python và Flips replay, từ chối ROM sai, build ROM/BPS lặp lại đều PASS theo `build/binary_validation.json`. Rebuild từ ZIP là bằng chứng riêng ở `reports/package_validation.json`, không suy ra từ replay.

## Runtime Mesen2.2.1

| Phần | Kết quả | Bằng chứng/phạm vi |
|---|---|---|
| World map | PASS | v16j_world; đáy cả hai khung y151, bevel149..151 |
| Guild | PASS | Crystal10/20MP, Heart, ba Rune, Staff/range; giá FE/viền, Yes/No/B theo các tuyến đã xem |
| Giao dịch | PASS | Heart7800→5800; Rune→4800 +0145; Staff→7690 +012A |
| Discard | PASS | Yes bỏ1411; No/B giữ1411 và7800G |
| Save/Load | PASS có phạm vi | Lưu fixture7654G/012A; fresh boot không state và nạp lại đúng; No giữ dữ liệu |
| Formation | PASS | [0064,0080,0082,0083]→[0064,0082,0080,0083] |
| Magic | PASS có phạm vi | Các màn/list/mô tả/back trong v16j_magic; không phải mọi phép |
| Equip độ trễ | PASS | Cùng fixture,31/32/32/30→8/6/6/6 frame; ROI header(8,8,175,79) |
| NPC/Examine | PASS có phạm vi | Onset Guild63 frame/21 ảnh khác nhau; Examine/đóng thoại đã xem |
| Inn | PASS lấy mẫu | Tiền7800→7720, fade/đen/khôi phục/return; frame1100 toàn đen; dense790..950 chưa xem |
| Snes9x/bsnes/hardware | NOT_RUN | Không có bằng chứng hiện tại |
| Full playthrough/battle/ending | NOT_RUN | Không nằm trong các tuyến đã kiểm |

Save7654G và túi hai món Equip là dữ liệu thử chủ động trong tiến trình riêng, không phải save thật bị thay đổi. So sánh độ trễ v0.15 là baseline lịch sử; các screenshot v16h/i không dùng làm bằng chứng cho ROM cuối. Controller báo field ở frame1340 khi reload.

## Hạn chế

{limits}
## Tệp bằng chứng

`reports/runtime_validation.json` liệt kê đúng28 tuyến và danh sách file đóng gói; `reports/v16_reviewed_images.json` ghi hash từng ảnh đã xem; `reports/guild_v16_assertions.json` ghi số tiền/túi/thứ tự và hash WRAM riêng tư (không đưa dump vào ZIP); `reports/equip_latency_v16.json` ghi phép đo. Log/ảnh và runner được đóng theo danh sách rõ ràng; không gom toàn bộ analysis.

Sau cài, `reports/delivery_validation_v0.16.json` ghi ROM gốc/build/replay và save trước/sau. Gói phát hành không có ROM/save/state; ROM dùng ngay được giao riêng theo yêu cầu.
'''
assert len(runs)==28
write(f'reports/REPORT_{VERSION}.md',report)

rebuild=(R/'docs/REBUILD.md').read_text('utf8').replace('v0.15-menu-stability-humanQA', VERSION)
start=rebuild.index('The runtime harness requires')
rebuild=rebuild[:start]+f'''The runtime harness requires the separately supplied private fixture `analysis/v16_baseline/live.srm` (SHA-1 f5ba001e59401a7e4a717a88fb83d9b3a880a9d5). No ROM, SRAM, savestate or WRAM dump is shipped. Current evidence comes from v16j/k/l on SHA-1 {SHA}, using four original members. Equip latency and persistence tests deliberately modify only private WRAM inventory/funds. Run the supplied run_v16 scripts sequentially with fresh prefixes and exact-SHA states; read each route configuration first. Recovery-state paths in the regression scripts are local provenance, not packaged inputs.

The exact reviewed images and probe metadata are listed in reports/runtime_validation.json. Historical finalizers and analysis/implement_v16.py must never be rerun over the current catalog or adapter. Binary rebuilding does not require any private fixture or runtime dump. Use tools/release.py for normal reproducible builds. Checkpoints only record recovery data; continue authorized work through validation and delivery.
'''
write('docs/REBUILD.md',rebuild)
bugs=R/'bugs.tsv'
rows=list(csv.DictReader(bugs.read_text('utf8').splitlines(),delimiter='\t'))
new=[
 ('FIELD-045','World destination panel','Left panel shorter than four-member HUD','World bottom bevel149..151 matches HUD; current four-member fixture.'),
 ('FIELD-046','Mages Guild purchases','Quantity/currency/range old font, broken borders and overlap','FE dynamic fields and native borders; Heart/Rune/Staff purchases and cancellation verified.'),
 ('FIELD-047','Equipment selection','Delayed detail rendering when changing selection','Reuse stable list; exact same fixture settled-header latency31/32/32/30 to8/6/6/6 frames.'),
 ('FIELD-048','System Discard and Save/Load','Modal menus invisible or malformed','Modal ownership restored; Discard Yes/No/B and Save Yes/No/fresh reload verified; Save confirmation B NOT_RUN.'),
 ('FIELD-049','Guild/Discard/Magic margins','Inconsistent cursor/header/list origins','Shared gutter and aligned description/labels; reviewed scoped routes, not exhaustive all-menu coverage.'),
]
for bid,where,what,note in new:
    if not any(r['bug_id']==bid for r in rows):
        rows.append(dict(bug_id=bid,build_crc32='42BEFFC3',where=where,what=what,text_id='',screenshot='reports/v16_reviewed_images.json',savestate='',status='fixed',fix_note=note+' Verified CRC28E0979E.'))
with bugs.open('w',encoding='utf8',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
decision='- 2026-11-12 / v0.16 FIELD-045..049: four-member world panel matches HUD; Guild FE quantity/currency/range and modal ownership; stable Equip list cache. Four original party members; six-member historical fixtures are synthetic only. Exact-SHA evidence, isolated Save/reload and economy/Formation assertions. HUD72px and HP 11/MP 7 retained; no silent checkpoint stops.'
decisions=(R/'DECISIONS.md').read_text('utf8')
if decision not in decisions:write('DECISIONS.md',decisions.rstrip()+'\n\n'+decision+'\n')
print(json.dumps(dict(status='PASS',routes=len(runs),frames=frames,reviewed_images=len(images),max_tiles=max_tiles,evidence_files=len(evidence)),indent=2))
