"""Finalize the v0.3 report only after reviewing the named final-build images."""
from pathlib import Path
import json,sys,hashlib,re
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import lean
from release import VERSION
def read(rel):return json.loads((ROOT/rel).read_text('utf8'))
def write(rel,obj):(ROOT/rel).write_text(json.dumps(obj,ensure_ascii=False,indent=2),'utf8')

def main():
    assert VERSION=='v0.3-charcreate-humanQA'
    binary=read('build/binary_validation.json');sha=binary['output']['sha1'];crc=binary['output']['crc32']
    assert hashlib.sha1((ROOT/'build/SwordWorld2-English.sfc').read_bytes()).hexdigest()==sha
    reviewed=read('analysis/v03_reviewed_images.json')
    runs=[];evidence=[]
    for tag,images in reviewed.items():
        run=read(f'analysis/{tag}/run.json');metrics=read(f'analysis/{tag}/metrics.json')
        assert run['sha1']==sha and run['exit_code']==0,tag
        assert metrics['frames']==run['frames_requested'] and metrics['initialized'] and metrics['overflow']==0,tag
        assert metrics['loaded_checkpoint']==bool(run['checkpoint_input']),tag
        assert images,tag
        assert all((ROOT/f'analysis/{tag}/{stem}.png').is_file() for stem in images),tag
        runs.append(dict(tag=tag,**run,metrics=metrics,observed_screenshots=images))
        evidence.extend(f'analysis/{tag}/{x}' for x in ['run.json','metrics.json','probe.lua','reader_calls.tsv','log.txt'])
        evidence.extend(f'analysis/{tag}/{x}.png' for x in images)
    required=['boot','dice','finish','reload','slots','erase','intro','help','choices','racehelp','nonhuman','modehelp','skillhelp','multiskill','moneyalias']
    assert all('v03_final_'+tag in reviewed for tag in required)
    assert 'v03_hudstress23' in reviewed
    dice=read('analysis/v03_final_dice/dice_checks.json')
    assert dice['rolls']==20 and dice['rounds']==2 and dice['phase']=='results'
    assert dice['palette_errors']==dice['dice_palette_errors']==0 and dice['dice_palette_samples']>20
    guard=read('analysis/v03_final_finish/name_writer_guard.json')
    assert guard['name_hex']=='13a113a113a113a113a10f'
    assert guard['adjacent_before']==guard['adjacent_after']
    for tag in ['v03_final_finish','v03_final_reload']:
        ram=(ROOT/f'analysis/{tag}/wram.bin').read_bytes()
        assert ram[0x664:0x66f].hex()==guard['name_hex'],tag
    assert (ROOT/'analysis/v03_final_finish/sram.bin').read_bytes()[0x10:0x1b].hex()==guard['name_hex']
    assert read('analysis/v03_final_reload/run.json')['checkpoint_input'] is None
    levels=(ROOT/'analysis/v03_final_multiskill/fe_trace.tsv').read_text('utf8').splitlines()
    assert any('\t0F22\t' in line for line in levels), 'Missing observed dynamic level glyph'
    allocations=read('analysis/v03_hudstress23/hud_allocations.json')
    assert allocations==[0x22c9,0x2351,0x23d9],allocations
    selections=lean.read_tsv(ROOT/'analysis/v03_final_racehelp/race_selections.tsv')
    assert [int(r['race']) for r in selections]==[5,4]
    alias_race=lean.read_tsv(ROOT/'analysis/v03_final_moneyalias/race_selections.tsv')
    assert [int(r['race']) for r in alias_race]==[1]
    alias_calls=(ROOT/'analysis/v03_final_moneyalias/reader_calls.tsv').read_text('utf8')
    assert '\t87AF84\t' in alias_calls,'Skip-Background Money entry was not observed'
    for tag in reviewed:
        schedule=ROOT/f'analysis/{tag}_schedule.json'
        if schedule.exists():evidence.append(schedule.relative_to(ROOT).as_posix())
    evidence+=['analysis/v03_reviewed_images.json','analysis/run_v03_final.py',
        'analysis/v03_finish14_schedule.json','analysis/v03_help14_schedule.json',
        'analysis/create_qa_choices_schedule.json','analysis/create_qa_race_help_schedule.json',
        'analysis/v03_boot_final_controller.lua','analysis/v03_reload_controller.lua',
        'analysis/v03_slots_controller.lua','analysis/v03_erase_controller.lua',
        'analysis/creation_dice_checks.lua','analysis/creation_save_guard.lua','analysis/creation_race_checks.lua',
        'analysis/v03_hud_stress.lua','analysis/v03_stress_controller.lua','analysis/v03_stress_schedule.json',
        'analysis/v03_hudstress23/hud_allocations.json','analysis/v03_final_boot/controller_phases.tsv',
        'analysis/v03_final_dice/dice_checks.json','analysis/v03_final_dice/palette_samples.tsv',
        'analysis/v03_final_dice/milestones.tsv','analysis/v03_final_finish/name_writer_guard.json',
        'analysis/v03_final_racehelp/race_selections.tsv','analysis/v03_final_reload/controller_phases.tsv',
        'analysis/v03_final_multiskill/fe_trace.tsv','analysis/v03_final_moneyalias/race_selections.tsv']
    for rel in evidence:assert (ROOT/rel).is_file(),rel
    not_run=['full playthrough','battle','shop transactions on v0.3','ending/credits',
        'all remaining menus, races, skills and save combinations','HP/MP above 99 in record HUD',
        'Snes9x','bsnes','real hardware','English cross-audit']
    runtime=dict(release_sha1=sha,release_crc32=crc,stage='human QA candidate',emulator='Mesen 2.2.1',
        current_runs=runs,evidence_files=sorted(set(evidence)),historical_runs=[],dice_checks=dice,
        name_writer_guard=guard,hud_stress_allocations=allocations,not_run=not_run,
        notes=['All listed runs match the released SHA-1; historical checkpoints are not promoted.',
            'Boot, dice, save and reload use controller input only; instrumentation observes executed routines.',
            'HUD stress uses synthetic WRAM (six members in three copied slots, name 99999 and HP/MP 99), not a gameplay claim.',
            'The user SRAM was copied into isolated test basenames and never modified in place.',
            'Screenshots were visually reviewed separately; exit code alone is insufficient.'])
    write('reports/runtime_validation.json',runtime)
    notes={
        'INTRO-001':'Idempotent low/high-plane mask preserves FE white and black shadow during scrolling; 6800-frame intro observed.',
        'CREATE-005':'Spread displayed keys and native cursor/navigation coordinates together; empty Start stays in input, AAAAA + Start enters gender via native END validation.',
        'CREATE-006':'Full-height FE stats, job names, skill levels and costs; explicit No coordinate protects cursor; dynamic skill lines and registration align with headings. Unpadded dynamic levels avoid native blank-field allocation corruption; Fighter/Thief/Ranger levels observed together.',
        'CREATE-007':'Descriptions aligned with job/Automatic/Manual headings; five formula pages use full FE and aligned left column.',
        'CREATE-008':'Seven isolated native dice tiles and palette 5; full-height digits use separate allocation and explicit dirty upload; Background/Money repositioned. Elf skip-Background Money entry observed; heading y7 matches native slot-8 roll/result y9.',
        'CREATE-009':'Full FE two-line HUD, two-pixel right extension, independent glyph/snapshot allocations, portrait +4 px and sprite -12 px; initialize 24 snapshot columns; suspend window HDMA while rewriting tables. Modal/header no longer overwrites names; six-member x three-slot stress passed.'}
    bugs=lean.read_tsv(ROOT/'bugs.tsv')
    for row in bugs:
        if row['bug_id'] in notes:row.update(status='fixed',fix_note=notes[row['bug_id']]+' Verified '+crc)
    lean.write_tsv(ROOT/'bugs.tsv',bugs,list(bugs[0]))
    stats=lean.write_status(ROOT,lean.load_master(ROOT),quiet=True)
    hashes='\n'.join(f"| {label} | {binary[k]['size']:,} | {binary[k]['crc32']} | `{binary[k]['sha1']}` |" for label,k in [('ROM sạch','clean'),('ROM Anh','output'),('BPS','patch')])
    matrix='\n'.join(f"| {r['tag']} | {r['metrics']['frames']} | {r['metrics']['max_compact_tiles']}/186 | 0 |" for r in runs)
    report=f'''# Báo cáo {VERSION}

Sửa tiếp intro và tạo nhân vật theo 12 ảnh human QA. INTRO-001 và CREATE-005..009 đã sửa; bản này bàn giao để chơi thử tiếp, chưa phải xác nhận toàn game.

Font dùng artwork FE cỡ đầy đủ ở các màn đã báo, giữ trắng và bóng đen, bỏ lớp viền xám; advance gốc giữ nguyên (Hello = 19 px). Tên vẫn năm ký tự trong trường save 11 byte.

| Tệp | Byte | CRC32 | SHA-1 |
|---|---:|---|---|
{hashes}

## Kiểm tra trên đúng ROM phát hành

| Hạng mục | Kết quả / phạm vi |
|---|---|
| Lean / readback | PASS: {stats['total']} dòng, 0 BLOCK, 0 lệch/thiếu |
| Round-trip / header / font / vùng ghi | PASS; xem binary_validation.json |
| Replay và rebuild | PASS: Python và Flips áp đúng ROM, từ chối ROM sai; build và BPS lặp lại giống từng byte |
| Intro | PASS giới hạn: 6800 frame, các trang cuộn được quan sát, chữ trắng/bóng đen rõ |
| Bảng tên / Start | PASS: Start với tên trống không thoát; nhập AAAAA rồi Start qua native END; grid và cursor cùng tọa độ mới |
| Manual / xúc xắc | PASS: 2 vòng, 20 lượt; {dice['dice_palette_samples']} mẫu trong lúc roll, 0 lỗi palette; A–H, số và nhãn không chồng nhau |
| Manual / Elf | PASS giới hạn: race 1 đi qua entry bỏ Background $87AF84; nhãn Money đặt trên đúng ô roll/kết quả của đường này |
| Automatic / Yes–No | PASS giới hạn: Automatic tới đăng ký, nhánh No quay lại tạo chỉ số và Yes tới skills; ảnh riêng con trỏ No |
| Skill / Help | PASS giới hạn: full FE tên/level/giá XP, nhiều skill, căn XP; race, Automatic/Manual, công thức và job Help đã xem |
| Create / Erase | PASS giới hạn: save sao chép Awkz/AA, ô Empty, đổi ô, viền và avatar; tên AAAAA sau thông báo không bị ghi đè |
| Lưu / nạp | PASS: name writer giữ 16 byte liền sau; tiến trình mới nạp SRAM và vào field, không nạp savestate |
| HUD sức chứa | PASS stress tổng hợp: 3 ô x 6 thành viên, tên 99999 và HP99 MP99; con trỏ allocation cuối $23D9, còn trong buffer |
| Gói giải nén | Xem package_validation.json: rebuild được chạy sau khi lập báo cáo |

| Run | Frame | Compact tối đa | Overflow |
|---|---:|---:|---:|
{matrix}

HUD stress ghi WRAM trong harness kiểm thử; không đưa mã injection, ROM, SRAM hay savestate vào patch. Những probe khác dùng input controller và observer. Checkpoint đều cùng SHA-1. Log Mesen có cảnh báo đọc vùng chưa khởi tạo, vì vậy kết quả dựa thêm vào ảnh, trace, guard và bytes save.

## Chưa kiểm và giới hạn

NOT_RUN: full playthrough, battle, shop trên v0.3, ending/credits, mọi tổ hợp nhân vật/menu/save khác, HP/MP trên 99 ở record HUD, Snes9x, bsnes, máy thật và audit chéo tiếng Anh. ALIGN-001 và SOURCE-003 vẫn mở. Các Help phụ deity/song đã được sửa thụt dòng trong catalog nhưng chưa duyệt hết đường vào trên bản này.

Catalog {stats['done']+stats['keep']}/{stats['total']} ({stats['pct']}%), todo {stats['todo']}, flag {stats['flag']}, note `?` {stats['uncertain']}; còn 204 WARN glossary và 131 WARN số. 100% catalog không chứng minh đã tìm hết mọi nguồn chữ trong game. Một lượt đọc giọng 3.731 dòng đã hoàn tất trước đây, không lặp lại.

Human QA ưu tiên 12 màn đã báo, nhiều lần Generate, các tên năm ký tự khác nhau, Create/Erase và load thường. Giữ basename SwordWorld2-English.sfc. BPS áp từ ROM Nhật sạch CB148365; savestate khác build không dùng làm bằng chứng.

Font artwork: **Lil’ Manster translation team**. ZIP không chứa ROM/SRAM/savestate; ROM dựng sẵn được giao riêng tại workspace.
'''
    (ROOT/f'reports/REPORT_{VERSION}.md').write_text(report,'utf8')
    (ROOT/'README_VI.md').write_text(f'''# Sword World SFC 2 — English {VERSION}

Bản sửa Nhật → Anh cho Japan Rev 1, bàn giao để tiếp tục human QA. Catalog 5.873/5.873 dòng (100%), 0 todo/flag, 6 note `?`; chưa chứng minh đã tìm hết mọi nguồn chữ hoặc chơi hết game.

## Dùng bản dựng sẵn

Mở `SwordWorld2-English.sfc` ở thư mục gốc dự án. ROM dựng sẵn được giao riêng tại máy chủ dự án; không nằm trong ZIP. CRC32 **{crc}**, SHA-1 **{sha}**, dung lượng 4.194.304 byte. Giữ basename này giữa các bản để dùng save thường.

## Áp BPS

Dùng ROM Nhật sạch, không copier header: 2.097.152 byte, CRC32 **CB148365**, SHA-1 **a90412a32828fdf02968bf7b1f2efd57453ef031**. Áp patch từ ROM sạch, không áp chồng lên bản Anh cũ.

```powershell
python -X utf8 tools/apply_bps.py build/SwordWorld2-English-{VERSION}.bps "duong-dan-ROM-Nhat.sfc" SwordWorld2-English.sfc
```

Có thể dùng Floating IPS với cùng patch. ROM kết quả phải khớp hash ở trên. Savestate khác build chưa được xác nhận tương thích; dùng save/load thường.

## Thay đổi và kiểm thử

- Intro trắng/bóng đen rõ khi cuộn; bảng tên giãn đều hơn và Start xác nhận END nếu tên không trống.
- FE cỡ đầy đủ cho chỉ số, job, skill costs, A–H, kết quả xúc xắc và record HUD; vị trí No, Help, Background/Money được căn lại.
- Create/Erase: tên không bị thông báo ghi đè, avatar/sprite căn lại, HUD cao bằng header và mép phải rộng thêm hai pixel; sửa rác ô Empty và sọc viền khi đổi ô.

Đã kiểm readback 0 lệch/thiếu, 0 BLOCK, round-trip, checksum, font, phạm vi ghi, hai cách áp BPS, từ chối ROM sai, build lặp lại; Mesen kiểm intro, tạo nhân vật, 20 lượt dice, Help, lưu/load và stress HUD. Báo cáo: `reports/REPORT_{VERSION}.md`; kiểm gói giải nén: `reports/package_validation.json`. Cách build một lệnh: `docs/REBUILD.md`.

Chưa full playthrough, battle, shop trên v0.3, ending/credits, mọi tổ hợp và emulator khác/phần cứng thật. ALIGN-001 và SOURCE-003 còn mở. Xem `KNOWN_ISSUES.md`, `reports/HUMAN_QA.md` và `bugs.tsv`.

Font artwork: **Lil’ Manster translation team**. Giữ lớp trắng và bóng đen, bỏ viền xám, giữ advance gốc (Hello = 19 px). Tên tối đa năm ký tự, trường save 11 byte không đổi. ZIP không chứa ROM, SRAM hay savestate.
''','utf8')
    (ROOT/'reports/HUMAN_QA.md').write_text(f'''# Human QA — {VERSION}

ROM CRC **{crc}**. Lượt này ưu tiên đối chiếu 12 ảnh đã gửi:

1. Intro đầu game: nhiều trang/cuộn, màu trắng và bóng đen, không nhòe.
2. Bảng tên: khoảng cách, di chuyển mọi cột, chữ hoa/thường/ký hiệu, tên năm ký tự; Start khi trống và khi hợp lệ, chọn END bằng con trỏ.
3. Automatic/Manual: FE ở chỉ số/job/XP, Yes và No; Generate liên tiếp, A–H, xúc xắc và kết quả Background/Money ở Human lẫn race khác.
4. Help: race, Automatic/Manual, công thức, job; thử thêm deity/song vì chưa kiểm hết đường vào hai nhóm này.
5. Create/Erase: nhiều ô, ô Empty, chuyển con trỏ, tên dài, avatar/sprite và HUD HP/MP; mở/đóng thông báo rồi kiểm tên; lưu và load thường.

Sau đó cần full playthrough, shop (ALIGN-001), battle, mọi submenu, thoại/voice, map và ending/credits. HP/MP record HUD đã stress tới 99; giá trị trên 99 chưa kiểm.

Dùng ROM dựng sẵn hoặc áp BPS từ ROM Nhật sạch CB148365; giữ basename SwordWorld2-English.sfc. Sao lưu save thường trước khi tự thử xóa record; savestate khác build không dùng làm bằng chứng.

Báo lỗi bằng build CRC, màn/đường đi, thao tác, kỳ vọng và ảnh. Audit dịch trả `audit/audit_changes.tsv` theo `docs/HANDOFF_SPEC.md`. Catalog còn 6 note `?`, 204 WARN glossary và 131 WARN số cần audit ngữ nghĩa. Không suy rộng smoke test thành PASS toàn game.
''','utf8')
    (ROOT/'KNOWN_ISSUES.md').write_text(f'''# Hạn chế {VERSION}

INTRO-001 và CREATE-005..009 đã sửa theo phạm vi ảnh. Bằng chứng đúng build **{crc}** ở `reports/REPORT_{VERSION}.md`. Các kiểm thử v0.1/v0.2 là lịch sử, không dùng để đánh PASS cho bản này.

- **SOURCE-003:** 100% catalog không chứng minh đầy đủ nguồn chữ/computed callers/ảnh chữ/ending. Logo gốc và bản quyền Nhật giữ nguyên. 17 scan false positives được giữ riêng, không chèn. Các placeholder M005_004, M005_00C, M138_008, M149_00F, M16B_000 chưa xác định hết reachability.
- **ALIGN-001:** cột giá tĩnh M004_026..02D, M004_031 chưa kiểm tại shop trên bản này.
- **Runtime:** chưa full playthrough, battle, shop v0.3, mọi menu/map/dungeon/chest/sự kiện, ending/credits, mọi tổ hợp race/skill/save. Deity/song Help chưa duyệt hết đường vào.
- **HUD:** stress tổng hợp ba ô x sáu thành viên với tên 99999, HP99/MP99 đã PASS; HP/MP trên 99 chưa kiểm. Không suy rộng stress thành xác nhận mọi save late-game.
- **Save:** tên tối đa năm ký tự trong 11 byte; AAAAA đăng ký và fresh-process reload đã kiểm. Save người dùng Awkz/AA chỉ dùng bản sao để kiểm danh sách. Mọi save cũ và savestate khác build chưa được bảo đảm.
- **Bộ nhớ:** compact cache 186 tile; các probe hiện tại không báo overflow. Chưa chứng minh giới hạn mọi caller/staging/clear vùng khác. SRAM mở lên 16 KiB; vùng mở rộng dùng làm render scratch.
- **Ngôn ngữ:** 6 note `?`, 204 WARN glossary, 131 WARN số; audit chéo chưa chạy. Một lượt đọc giọng 3.731 dialogue đã hoàn tất trước đây.
- **Nền tảng:** Mesen 2.2.1 kiểm giới hạn; Snes9x, bsnes và SNES thật NOT_RUN. Exit 0 không thay cho quan sát ảnh, nhất là khi Lua observer có assert.
- Codec game không hỗ trợ `[p]` dù cấu hình Lean có giá trị mặc định này; dùng `[n]` và control gốc đã xác minh.
''','utf8')
    rebuild=(ROOT/'docs/REBUILD.md').read_text('utf8')
    rebuild=rebuild.replace('v0.2-charcreate-humanQA',VERSION)
    paragraph=re.search(r'The current v0\.\d+ runtime evidence covers.*?(?=\n\nSources:)',rebuild,re.S)
    assert paragraph, 'Missing runtime-evidence section in REBUILD.md'
    start,end=paragraph.span()
    rebuild=rebuild[:start]+'''The current v0.3 runtime evidence covers intro and character creation. `analysis/run_v03_final.py` documents the sequential controller routes. It requires a fresh isolated test basename and regenerates same-hash checkpoints before dependent probes; never reuse its saved test SRAM as fresh-input evidence. The user-save list routes need a separately supplied copy of the user's SRAM, excluded from the ZIP. The HUD stress observer is explicitly synthetic, not a real gameplay save. After inspecting the named screenshots, `tools/finalize_creation_v03.py` checks `analysis/v03_reviewed_images.json` and generates reports. Historical `finalize_creation_qa.py` (v0.2) and `finalize_qa.py` (v0.1) must not be run against v0.3. Packaging validates a clean extracted build, not a full emulator playthrough.'''+rebuild[end:]
    (ROOT/'docs/REBUILD.md').write_text(rebuild,'utf8')
    print(f'PASS v0.3 reviewed evidence: {len(runs)} runs, {crc}')
if __name__=='__main__':main()
