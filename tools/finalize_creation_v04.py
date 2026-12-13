"""Finalize v0.4 only from reviewed images and assertions for the release SHA-1.

Requires local probe dumps, the documented private save fixture and Pillow.
Raw ROMs, SRAM, savestates and memory dumps are never added to evidence_files.
"""
from pathlib import Path
from collections import Counter
import hashlib,json,re,sys
from PIL import Image,ImageChops
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import lean
from release import VERSION

def read(rel):return json.loads((ROOT/rel).read_text('utf8'))
def write(rel,obj):(ROOT/rel).write_text(json.dumps(obj,ensure_ascii=False,indent=2),'utf8')
def sha(data):return hashlib.sha1(data).hexdigest()

def main():
    assert VERSION=='v0.4-charcreate-humanQA'
    binary=read('build/binary_validation.json');crc=binary['output']['crc32'];digest=binary['output']['sha1']
    assert digest=='629831672b297b27b37444e20dd020ed944f9e34'
    assert sha((ROOT/'build/SwordWorld2-English.sfc').read_bytes())==digest
    reviewed=read('analysis/v04_reviewed_images.json')
    required='boot dice start skillbase skills records copy erase_no erase_yes erase_cancel stress finish reload help moneyalias choices modehelp jobhelp intro'.split()
    assert set(reviewed)=={f'v04_{name}7' for name in required}
    runs=[];evidence=[]
    for tag,images in reviewed.items():
        folder=ROOT/'analysis'/tag
        run=read(f'analysis/{tag}/run.json');metrics=read(f'analysis/{tag}/metrics.json')
        assert run['sha1']==digest and run['exit_code']==0,tag
        assert metrics['frames']==run['frames_requested'] and metrics['initialized'] and metrics['overflow']==0,tag
        assert metrics['loaded_checkpoint']==bool(run['checkpoint_input']),tag
        assert images and all((folder/(stem+'.png')).is_file() for stem in images),tag
        log=(folder/'log.txt').read_text('utf8',errors='replace')
        assert not re.search(r'error|exception|traceback|assert|failed',log,re.I),(tag,'Inspect Lua errors')
        runs.append(dict(tag=tag,**run,metrics=metrics,observed_screenshots=images))
        evidence.extend(f'analysis/{tag}/{x}' for x in ['run.json','metrics.json','probe.lua','reader_calls.tsv','log.txt'])
        evidence.extend(f'analysis/{tag}/{stem}.png' for stem in images)
        evidence.append(f'analysis/{tag}_schedule.json')
        for p in folder.glob('*checks.json'):evidence.append(p.relative_to(ROOT).as_posix())
        for name in ['controller_phases.tsv','numeric_samples.tsv','race_selections.tsv','palette_samples.tsv','milestones.tsv','hud_allocations.json','name_writer_guard.json','hdma_end_scanlines.json','early_commit_state.json']:
            if (folder/name).exists():evidence.append(f'analysis/{tag}/{name}')
    dice=read('analysis/v04_dice7/dice_checks.json')
    assert dice['rounds']==2 and dice['rolls']==20 and dice['phase']=='results'
    assert dice['palette_errors']==dice['dice_palette_errors']==0 and dice['dice_palette_samples']>=40
    numeric={tag:read(f'analysis/{tag}/numeric_checks.json') for tag in ['v04_dice7','v04_skills7']}
    assert all(n['errors']==0 and n['samples']>20 and n['source_reads']>0 for n in numeric.values())
    indices=read('analysis/v04_skills7/skill_cursor_checks.json')['observed_indices']
    assert {0,1,2}.issubset(indices),indices
    jobhelp=read('analysis/v04_jobhelp7/jobhelp_checks.json')
    assert jobhelp['entered'] and jobhelp['returned'],jobhelp
    start=read('analysis/v04_start7/start_checks.json')
    assert [r['elapsed'] for r in start if r['phase']=='name']==[150,250,550]
    assert all(r['index']==117 for r in start if r['phase']=='name')
    assert start[-1]==dict(phase='gender',native_a_confirmation=True)
    returned=read('analysis/v04_finish7/return_frame_checks.json')
    assert returned==dict(top_right=0x2103,right_edge=0x2105),returned
    guard=read('analysis/v04_finish7/name_writer_guard.json')
    assert guard['name_hex']=='13a113a113a113a113a10f'
    assert guard['adjacent_before']==guard['adjacent_after']
    for tag in ['v04_finish7','v04_reload7']:
        ram=(ROOT/f'analysis/{tag}/wram.bin').read_bytes()
        assert ram[0x664:0x66f].hex()==guard['name_hex'],tag
    assert (ROOT/'analysis/v04_finish7/sram.bin').read_bytes()[0x10:0x1b].hex()==guard['name_hex']
    assert read('analysis/v04_reload7/run.json')['checkpoint_input'] is None
    assert '\tfield' in (ROOT/'analysis/v04_reload7/controller_phases.tsv').read_text()
    allocations=read('analysis/v04_stress7/hud_allocations.json')
    assert allocations==[0x22cc,0x2354,0x23dc],allocations
    assert [int(r['race']) for r in lean.read_tsv(ROOT/'analysis/v04_moneyalias7/race_selections.tsv')]==[1]
    assert '\t87AF84\t' in (ROOT/'analysis/v04_moneyalias7/reader_calls.tsv').read_text()

    source=(ROOT/'analysis/creation_v03_user_report/user-save.srm').read_bytes()
    assert sha(source)=='314c99ea7f6420f532249564d424c903f81eaba8'
    save_checks={}
    for name in ['records','copy','erase_no','erase_yes','erase_cancel']:
        data=(ROOT/f'analysis/v04_{name}7/sram.bin').read_bytes()
        differences=[i for i in range(0x2000) if source[i]!=data[i]]
        if name=='copy':
            assert data[:0x1400]==source[:0x1400] and data[0x1e00:0x2000]==source[0x1e00:0x2000]
            assert data[0x1400:0x1e00]==source[:0xa00]
            assert read('analysis/v04_copy7/copy_checks.json')['copies']==1
        elif name=='erase_yes':assert differences==[0xa00,0xa01]
        else:assert not differences,(name,differences[:10])
        save_checks[name]=dict(status='PASS',original_save_area_sha1=sha(data[:0x2000]),changed_bytes=len(differences),changed_range=[min(differences),max(differences)] if differences else None)

    hdma={}
    for name in ['records','copy','erase_no','erase_yes','erase_cancel','stress']:
        tag='v04_'+name+'7';h=read(f'analysis/{tag}/hdma_checks.json');ends=read(f'analysis/{tag}/hdma_end_scanlines.json')
        assert h['commits']>100 and h['outside_vblank']==0 and min(h['scanlines'])>=225
        assert sum(ends.values())==h['commits']
        assert all(int(line)>=225 or int(line)==5 for line in ends)
        early=read(f'analysis/{tag}/early_commit_state.json')
        assert early['forced_blank'] and early['brightness']==0 and early['line']==5
        hdma[name]=dict(commits=h['commits'],start_scanlines=dict(Counter(h['scanlines'])),end_scanlines=ends,early_end=early)
    flicker=[]
    for first,allowed in [(1500,(24,124,31,134)),(2500,(24,180,31,190))]:
        folder=ROOT/'analysis/v04_records7';ref=Image.open(folder/f'consecutive-{first:05d}.png').convert('RGB')
        union=None;changed=0
        for frame in range(first,first+120):
            p=folder/f'consecutive-{frame:05d}.png';box=ImageChops.difference(ref,Image.open(p).convert('RGB')).getbbox()
            evidence.append(p.relative_to(ROOT).as_posix())
            if box:
                assert box[0]>=allowed[0] and box[1]>=allowed[1] and box[2]<=allowed[2] and box[3]<=allowed[3],(frame,box)
                changed+=1
                union=box if union is None else (min(union[0],box[0]),min(union[1],box[1]),max(union[2],box[2]),max(union[3],box[3]))
        assert changed>0
        flicker.append(dict(first_frame=first,frames=120,changed_frames=changed,difference_bbox=union,status='Only native cursor blink differs'))
    proof=dict(release_sha1=digest,fixture_sha1=sha(source),save_checks=save_checks,hdma=hdma,consecutive_frame_checks=flicker,numeric=numeric,skill_indices=indices,jobhelp=jobhelp,start=start,dice=dice,return_frame=returned,name_guard=guard,hud_allocations=allocations)
    write('reports/creation_v04_assertions.json',proof);evidence.append('reports/creation_v04_assertions.json')
    evidence+=['analysis/v04_reviewed_images.json','analysis/run_v04_final.py','analysis/v04_boot_controller.lua','analysis/v04_start_controller.lua','analysis/v04_records_controller.lua','analysis/v04_erase_controller.lua','analysis/v04_record_observer.lua','analysis/v04_numeric_observer.lua','analysis/v04_jobhelp_controller.lua','analysis/v03_reload_controller.lua','analysis/v03_stress_controller.lua','analysis/creation_dice_checks.lua','analysis/creation_save_guard.lua','analysis/creation_race_checks.lua','analysis/v03_finish14_schedule.json','analysis/v03_help14_schedule.json','analysis/v03_final_moneyalias_schedule.json','analysis/v03_final_choices_schedule.json']
    for rel in evidence:assert (ROOT/rel).is_file(),rel
    not_run=['full playthrough','battle','shop transactions on v0.4','ending/credits','all remaining races, skills, menus and save combinations','HUD HP/MP above 99','Snes9x','bsnes','real hardware','English cross-audit']
    runtime=dict(release_sha1=digest,release_crc32=crc,stage='human QA candidate',emulator='Mesen 2.2.1',current_runs=runs,evidence_files=sorted(set(evidence)),historical_runs=[],not_run=not_run,notes=['All evidence above matches the release SHA-1; earlier candidates are not promoted.','HUD stress is synthetic: three copied slots, six members each, widest name 44444, HP99/MP99.','Other routes use controller inputs and passive observers; user save is copied to isolated basenames.','Mesen logs uninitialized-memory warnings; passing requires images, exact callback proofs and save comparisons, not exit code alone.'])
    write('reports/runtime_validation.json',runtime)
    notes={
      'CREATE-010':'Native 30-tile opening frame; cursor x2 and option labels x3.',
      'CREATE-011':'Removed custom bevel overlays; native frame geometry/snapshot margins and VBlank HDMA queue. Clear stale Register cursors before redrawing records. Copy and two 120-frame intervals verified.',
      'CREATE-012':'Native Erase frame with full-height FE Yes/No; original Yes/No/B behavior and save effects verified.',
      'CREATE-013':'Grid and cursor columns fit inside the native border; Start selects END, A confirms with native empty-name validation.',
      'CREATE-014':'Eight equal 6x4 native cells; FE labels inside, values centered by actual glyph advances; separate Background/Money rows.',
      'CREATE-015':'Full stat names; measured number fields align slash/bonus and money/XP columns; separate skill allocation preserves Background.',
      'CREATE-016':'Measured right-aligned skill costs and two-tile native arrows. Correct number FORMAT byte preserves the two-byte source read and cursor table; up/down selection and job Help verified.'}
    bugs=lean.read_tsv(ROOT/'bugs.tsv')
    for row in bugs:
        if row['bug_id'] in notes:row.update(status='fixed',fix_note=notes[row['bug_id']]+' Verified '+crc)
    lean.write_tsv(ROOT/'bugs.tsv',bugs,list(bugs[0]))
    stats=lean.write_status(ROOT,lean.load_master(ROOT),quiet=True)
    warnings=Counter(r['code'] for r in lean.read_tsv(ROOT/'audit/issues_all.tsv') if r['severity']=='WARN')
    hashes='\n'.join(f"| {label} | {binary[k]['size']:,} | {binary[k]['crc32']} | `{binary[k]['sha1']}` |" for label,k in [('ROM sạch','clean'),('ROM Anh','output'),('BPS','patch')])
    matrix='\n'.join(f"| {r['tag']} | {r['metrics']['frames']} | {r['metrics']['max_compact_tiles']}/186 | 0 |" for r in runs)
    report=f'''# Báo cáo {VERSION}

Sửa CREATE-010..016 theo chín ảnh human QA: menu đầu, viền/chớp record, Copy, Erase, bảng tên, Manual, Ability Scores/Register và Skills. Bản này để tiếp tục human QA; không phải chứng nhận toàn game.

| Tệp | Byte | CRC32 | SHA-1 |
|---|---:|---|---|
{hashes}

## Kết quả đúng ROM phát hành

| Hạng mục | Kết quả và phạm vi |
|---|---|
| Binary/readback | PASS: {stats['total']} dòng, 0 BLOCK, 0 lệch/thiếu; round-trip 0 byte khác, checksum và vùng ghi hợp lệ |
| Patch/rebuild | PASS: Python và Flips áp đúng ROM, từ chối ROM sai; build và BPS lặp lại giống từng byte |
| Font | PASS: 95 ký tự ASCII giữ trắng và bóng đen, không viền xám; advance gốc, Hello = 19 px |
| Đầu game / bảng tên | Đã xem khung rộng, căn trái; grid nằm trong viền; Start tới END cả khi tên trống và đã nhập; A trống không thoát, A tên hợp lệ sang gender |
| Manual | 20 lượt/2 vòng; {dice['dice_palette_samples']} mẫu palette khi roll, 0 lỗi; tám khung đều nhau, nhãn và số nằm trong khung; Elf bỏ Background đúng entry |
| Stats / Register / Skills | Tên chỉ số đầy đủ, cột số căn theo pixel; Skills di chuyển qua index 0/1/2 và vào/ra job Help; chi phí không ghi đè bảng con trỏ |
| Record / viền / chớp | Viền gốc, Copy liền viền, Register quay về Create không mất góc; 2 x 120 frame chỉ khác vùng con trỏ blink; các commit HDMA bắt đầu ở VBlank, kết thúc ở VBlank hoặc lúc forced blank |
| Copy / Erase | Copy giữ nguồn và sao chép đúng slot thứ ba; No/B giữ nguyên 8 KiB save gốc; Yes chỉ đổi hai byte hiệu lực slot thứ hai |
| Save / reload | Tên AAAAA đúng 11 byte, 16 byte liền sau không đổi; tiến trình mới nạp SRAM vào field, không dùng savestate |
| HUD stress | Tổng hợp 3 slot x 6 thành viên, tên rộng 44444, HP99/MP99; allocation cuối $23DC trong buffer |
| Intro / Help | Xem intro 6800 frame và Help Manual/Automatic/job, căn trái và FE rõ |
| Gói giải nén | Xem reports/package_validation.json: build lại từ ZIP và tải tool sạch được chạy sau báo cáo |

| Run | Frame | Compact tối đa | Overflow |
|---|---:|---:|---:|
{matrix}

Chi tiết assertion và các phép so save/frame: `reports/creation_v04_assertions.json`. Danh sách ảnh đã xem và hash từng run: `reports/runtime_validation.json`. HUD stress ghi WRAM trong harness riêng; không đưa injection hoặc save test vào ROM phát hành. Có cảnh báo đọc vùng chưa khởi tạo trong log Mesen; không xem exit 0 là đủ bằng chứng.

## Giới hạn

NOT_RUN: full playthrough, battle, shop trên v0.4, ending/credits, mọi tổ hợp còn lại, HP/MP HUD trên 99, Snes9x, bsnes, máy thật và audit chéo tiếng Anh. ALIGN-001 và SOURCE-003 còn mở. Các Help race/deity/song không được duyệt hết trên bản này.

Catalog {stats['done']+stats['keep']}/{stats['total']} ({stats['pct']}%), todo {stats['todo']}, flag {stats['flag']}, note `?` {stats['uncertain']}; {warnings['GLOSSARY']} WARN glossary, {warnings['NUMBER']} WARN số. 100% catalog không chứng minh đã tìm hết mọi nguồn chữ. Một lượt đọc giọng 3.731 dialogue đã hoàn tất trước đây.

Human QA ưu tiên lại chín màn đã báo, giữ basename SwordWorld2-English.sfc và dùng save/load thường. BPS áp từ ROM Nhật sạch CB148365. ZIP không có ROM/SRAM/savestate; ROM build sẵn giao riêng ở workspace. Font artwork: **Lil’ Manster translation team**.
'''
    (ROOT/f'reports/REPORT_{VERSION}.md').write_text(report,'utf8')
    (ROOT/'README_VI.md').write_text(f'''# Sword World SFC 2 — English {VERSION}

Bản sửa Nhật → Anh, Japan Rev 1, để tiếp tục human QA. Catalog 5.873/5.873 (100%), 0 todo/flag, 6 note `?`. Chưa xác nhận toàn game.

## ROM dựng sẵn

Mở `SwordWorld2-English.sfc` ở thư mục gốc dự án, CRC32 **{crc}**, SHA-1 **{digest}**, 4.194.304 byte. Giữ basename giữa các bản để dùng save thường. ROM được giao riêng tại máy chủ dự án, không nằm trong ZIP.

## Áp BPS

ROM Nhật sạch không copier header: 2.097.152 byte, CRC32 **CB148365**, SHA-1 **a90412a32828fdf02968bf7b1f2efd57453ef031**. Áp từ ROM sạch, không áp chồng lên bản Anh cũ.

```powershell
python -X utf8 tools/apply_bps.py build/SwordWorld2-English-{VERSION}.bps "duong-dan-ROM-Nhat.sfc" SwordWorld2-English.sfc
```

Cũng có thể dùng Floating IPS. Hash ROM kết quả phải khớp ở trên.

## Thay đổi

- Menu đầu rộng và căn trái; khôi phục viền gốc, sửa cập nhật HDMA gây chớp và mất viền Copy/Register.
- Erase Yes/No dùng FE đầy đủ; bảng tên nằm trong khung. **Start đưa tới END; A xác nhận**, tên trống vẫn bị từ chối.
- Tám ô xúc xắc đều nhau, nhãn nằm trong ô và số căn giữa; tên chỉ số đầy đủ, cột stats/XP thẳng hàng.
- Skill costs căn phải, mũi tên đúng chiều cao; sửa tham số đọc số để con trỏ và Help nghề hoạt động.

Đã kiểm binary/readback/font, hai cách áp BPS và build lặp lại; Mesen kiểm các màn trên, 20 lượt roll, chuỗi frame, Copy/Erase và save/reload. Chi tiết: `reports/REPORT_{VERSION}.md`. Kiểm ZIP: `reports/package_validation.json`. Build một lệnh: `docs/REBUILD.md`.

Chưa full playthrough/battle/shop v0.4/ending hoặc emulator khác. ALIGN-001, SOURCE-003 và audit ngữ nghĩa còn mở. Savestate khác build chưa được xác nhận; dùng save/load thường. Artwork font: **Lil’ Manster translation team**; chỉ dùng trắng và bóng đen, giữ advance FE.
''','utf8')
    (ROOT/'reports/HUMAN_QA.md').write_text(f'''# Human QA — {VERSION}

ROM CRC **{crc}**. Ưu tiên chín màn đã báo:

1. Menu đầu: bề ngang và lề trái.
2. Create/Copy/Erase: đổi qua nhiều slot, viền HUD và record, nhấp nháy; quay về từ Register; Copy vào slot rỗng.
3. Erase Yes/No: chữ FE, con trỏ, No/B hủy và Yes xóa đúng slot.
4. Bảng tên: mọi cột và mép phải; Start tới END, A xác nhận; thử tên trống và tên năm ký tự.
5. Manual: Generate liên tiếp, nhãn A–H trong các ô đều nhau, số căn giữa, Background/Money của Human và Elf.
6. Automatic/Manual/Register: tên chỉ số đầy đủ và cột giá trị/slash/bonus/XP.
7. Skills: lên/xuống qua mọi nghề, trái/phải tăng giảm, giá XP thẳng hàng, mũi tên cân giữa; vào/ra Help.

Tiếp theo cần full playthrough, shop ALIGN-001, battle, mọi submenu, map, thoại và ending/credits; HP/MP HUD trên 99 chưa kiểm. Catalog còn 6 note `?`, {warnings['GLOSSARY']} WARN glossary và {warnings['NUMBER']} WARN số.

Giữ basename SwordWorld2-English.sfc, dùng save thường; sao lưu trước khi tự thử xóa record. Báo lỗi kèm CRC build, màn/đường đi, thao tác, kỳ vọng và ảnh. Audit dịch dùng audit/audit_changes.tsv theo docs/HANDOFF_SPEC.md.
''','utf8')
    (ROOT/'KNOWN_ISSUES.md').write_text(f'''# Hạn chế {VERSION}

CREATE-010..016 đã sửa và kiểm trên **{crc}** trong reports/REPORT_{VERSION}.md. Chỉ evidence cùng SHA-1 được dùng cho bản này.

- **SOURCE-003:** 100% retained catalog chưa chứng minh đủ nguồn chữ/computed callers/ảnh chữ/ending. Logo và bản quyền Nhật giữ nguyên. 17 scan false positives không được chèn; các placeholder M005_004, M005_00C, M138_008, M149_00F, M16B_000 chưa rõ hết reachability.
- **ALIGN-001:** giá tĩnh M004_026..02D, M004_031 chưa kiểm tại shop trên bản này.
- **Runtime:** chưa full playthrough, battle, shop v0.4, mọi tổ hợp menu/map/race/skill/save, ending/credits; race/deity/song Help chưa duyệt hết.
- **HUD:** stress tổng hợp 3 slot x 6 thành viên, tên rộng 44444 và HP99/MP99 đạt; HP/MP trên 99 chưa kiểm.
- **Save:** tên tối đa năm ký tự trong 11 byte; AAAAA lưu/nạp đã kiểm. Save người dùng chỉ dùng bản sao trong basename test. Không bảo đảm mọi save cũ hoặc savestate khác build.
- **Bộ nhớ:** compact cache 186 tile, các run hiện tại không overflow; chưa chứng minh giới hạn mọi caller. SRAM mở lên 16 KiB, phần thêm dùng render scratch.
- **Ngôn ngữ:** 6 note `?`, {warnings['GLOSSARY']} WARN glossary, {warnings['NUMBER']} WARN số; chưa audit chéo. Một lượt voice 3.731 dialogue hoàn tất trước đây.
- **Nền tảng:** Mesen 2.2.1 kiểm giới hạn; Snes9x, bsnes, SNES thật NOT_RUN. Log có cảnh báo đọc vùng chưa khởi tạo; assertion, ảnh và phép so dữ liệu là bằng chứng bổ sung.
- Codec không hỗ trợ `[p]`; dùng `[n]` và control gốc đã xác minh.
''','utf8')
    rebuild=(ROOT/'docs/REBUILD.md').read_text('utf8').replace('v0.3-charcreate-humanQA',VERSION)
    replacement='''The current v0.4 runtime evidence covers intro and character creation. `analysis/run_v04_final.py` documents sequential controller routes and regenerates same-hash checkpoints starting with boot. It requires Mesen and the separately supplied SRAM fixture whose SHA-1 is checked in the script; neither ROMs, SRAM nor checkpoints are shipped. Run in a fresh extracted workspace after building; do not reuse prior test basenames. HUD stress explicitly injects synthetic WRAM. After reviewing the named screenshots, `tools/finalize_creation_v04.py` (Pillow required for frame comparison) validates assertions, save effects and `analysis/v04_reviewed_images.json`. Raw runtime dumps must be regenerated locally before running that finalizer. Historical finalizers must not be used for v0.4. Packaging validates an extracted source rebuild, not a full emulator playthrough.'''
    rebuild,n=re.subn(r'The current v0\.\d+ runtime evidence covers.*?(?=\n\nSources:)',replacement,rebuild,flags=re.S)
    assert n==1
    (ROOT/'docs/REBUILD.md').write_text(rebuild,'utf8')
    print(f'PASS v0.4: {len(runs)} reviewed runs, CRC {crc}; reports and bug states updated')

if __name__=='__main__':main()
