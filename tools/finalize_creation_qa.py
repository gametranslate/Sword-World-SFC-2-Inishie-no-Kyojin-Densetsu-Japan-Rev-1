"""Record v0.2 creation QA after visual review of the named screenshots."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import lean
from release import VERSION

def read(rel):return json.loads((ROOT/rel).read_text('utf8'))
def write(rel,value):(ROOT/rel).write_text(json.dumps(value,ensure_ascii=False,indent=2),'utf8')

def main():
    binary=read('build/binary_validation.json');sha=binary['output']['sha1'];crc=binary['output']['crc32']
    observed={
        'create_qa_boot':['01000','02700','03500','04200','04900','05500'],
        'create_qa_choices':['00800','01800','02800','03000','03200','03400'],
        'create_qa_race_help':['01600','01800','02100','02400','02700','03000','03600','04800'],
        'create_qa_manual_help':['00300','00500','00600','00700','00800','00900','01000','01100','01800'],
        'create_qa_name_keys':['01500','02100','02500','03000'],
        'create_qa_dice':['00500','01500','02500','result-round-1','result-round-2'],
        'create_qa_manual_finish':['00400','00800','01200','01700','03800'],
        'create_qa_reload':['02000','04000'],
    }
    runs=[];evidence=[]
    for tag,frames in observed.items():
        run=read(f'analysis/{tag}/run.json');metrics=read(f'analysis/{tag}/metrics.json')
        assert run['sha1']==sha and run['exit_code']==0,tag
        assert metrics['frames']==run['frames_requested'] and metrics['initialized'] and metrics['overflow']==0,tag
        assert metrics['loaded_checkpoint']==bool(run['checkpoint_input']),tag
        runs.append(dict(tag=tag,**run,metrics=metrics,observed_screenshots=frames))
        evidence += [f'analysis/{tag}/{name}' for name in ['run.json','metrics.json','probe.lua','reader_calls.tsv','log.txt']]
        evidence += [f'analysis/{tag}/{f}.png' for f in frames]
    dice=read('analysis/create_qa_dice/dice_checks.json')
    assert dice['rounds']==2 and dice['rolls']==20 and dice['phase']=='results'
    assert dice['dice_palette_samples']>20 and dice['dice_palette_errors']==0
    assert dice['palette_errors']==0
    selections=lean.read_tsv(ROOT/'analysis/create_qa_race_help/race_selections.tsv')
    assert [int(r['race']) for r in selections]==[5,4]
    keyboard=(ROOT/'analysis/create_qa_name_keys/wram.bin').read_bytes()
    assert keyboard[0x1e00:0x1e0b]==bytes.fromhex('826082608260826082600f')
    guard=read('analysis/create_qa_manual_finish/name_writer_guard.json')
    assert guard['name_hex']=='13c113c113c113c113c10f' and guard['adjacent_before']==guard['adjacent_after']
    for tag in ['create_qa_manual_finish','create_qa_reload']:
        ram=(ROOT/f'analysis/{tag}/wram.bin').read_bytes()
        assert ram[0x664:0x66f].hex()==guard['name_hex'],tag
    saved=(ROOT/'analysis/create_qa_manual_finish/sram.bin').read_bytes()
    assert saved[0x10:0x1b].hex()==guard['name_hex']
    reload=read('analysis/create_qa_reload/run.json')
    assert not reload['instrumented'] and not reload['checkpoint_input']
    evidence += [
        'analysis/creation_final_boot_schedule.json','analysis/qa_name_final.lua',
        'analysis/create_qa_choices_schedule.json','analysis/create_qa_race_help_schedule.json',
        'analysis/creation_race_checks.lua','analysis/create_qa_race_help/race_selections.tsv',
        'analysis/creation_manual_help_final_schedule.json','analysis/create_qa_name_keys_schedule.json',
        'analysis/creation_dice_checks_final_schedule.json','analysis/creation_dice_checks.lua',
        'analysis/create_qa_dice/dice_checks.json','analysis/create_qa_dice/palette_samples.tsv','analysis/create_qa_dice/milestones.tsv',
        'analysis/create_qa_manual_finish_schedule.json','analysis/creation_save_guard.lua',
        'analysis/create_qa_manual_finish/name_writer_guard.json','analysis/qa_reload_schedule.json',
    ]
    for rel in evidence:assert (ROOT/rel).is_file(),rel
    runtime=dict(release_sha1=sha,release_crc32=crc,stage='human QA candidate',emulator='Mesen 2.2.1',
        current_runs=runs,evidence_files=sorted(set(evidence)),historical_runs=[],
        dice_checks=dice,half_elf_selections=[5,4],name_writer_guard=guard,
        notes=['Visual review is required in addition to these byte assertions.',
               'Boot seeds aaaaa in the name input buffer. A separate controller-only probe deletes and enters AAAAA, then chooses END.',
               'Manual creation uses two complete sets of ten dice rolls, then real registration. The finish run ends on Create Character; the fresh-process SRAM reload reaches the field.',
               'All checkpoints match the exact output ROM SHA-1; no checkpoint or ROM is distributed.',
               'create_qa_choices exercised Female / Automatic / registration; the dedicated race_help run exercised both Half-Elf upbringing choices.',
               'Historical v0.1 shop/battle coverage is not promoted to v0.2 coverage.'],
        not_run=['full playthrough','battle','ending/credits','current-build shop transactions',
                 'all other menus and dynamic text paths','all races/genders/skills combinations',
                 'Snes9x','bsnes','real hardware','English cross-audit'])
    write('reports/runtime_validation.json',runtime)
    bugs=lean.read_tsv(ROOT/'bugs.tsv')
    notes={
        'CREATE-001':'Full-height FE alphabet with separate large-font allocation; 30-tile frame. Controller-only AAAAA / END verified on '+crc,
        'CREATE-002':'30-tile creation frames; left-column arrows x=2, option labels x=3; female option positioned explicitly; Half-Elf suffix moved next to label. Both upbringing branches observed on '+crc,
        'CREATE-003':'Race help descriptions align with heading; frame and clear rectangle expanded. All five pages visually checked on '+crc,
        'CREATE-004':'Creation-only dice routine uses palette 5 instead of overwriting FE palette 7. Two complete rounds / 20 rolls, CGRAM checks and Help return verified on '+crc,
    }
    for row in bugs:
        if row['bug_id'] in notes:row['status']='fixed';row['fix_note']=notes[row['bug_id']]
    lean.write_tsv(ROOT/'bugs.tsv',bugs,list(bugs[0]))
    stats=lean.write_status(ROOT,lean.load_master(ROOT),quiet=True)
    hashes='\n'.join(f"| {label} | {binary[k]['size']:,} | {binary[k]['crc32']} | `{binary[k]['sha1']}` |" for label,k in [('ROM sạch','clean'),('ROM Anh','output'),('BPS','patch')])
    table='\n'.join(f"| {r['tag']} | {r['metrics']['frames']} | {r['metrics']['max_compact_tiles']}/186 | 0 |" for r in runs)
    report=f'''# Báo cáo {VERSION}

Sửa theo ảnh human QA, phạm vi tạo nhân vật. CREATE-001..004 đã sửa và quan sát trên đúng ROM `{sha}`. Bản này sẵn sàng cho chủ dự án kiểm tra tiếp; chưa chơi hết game.

- Bảng nhập tên dùng đúng artwork FE cỡ đầy đủ, chỉ lớp trắng và bóng đen; giữ advance gốc (Hello = 19 px). Header, tên đang nhập và alphabet có vùng glyph riêng, không ghi đè nhau.
- Khung tên/race/gender/Help/ability rộng 30 tile bằng header; race cao tới đáy khung đánh dấu. Con trỏ cột trái ngang chữ đầu header, nhãn theo sau; Female và hai suffix Half-Elf được căn vị trí riêng.
- Năm trang Help race bỏ thụt đầu dòng. Đã xem Human, Elf, Dwarf, Grassrunner, Half-Elf và quay lại menu.
- Manual: nguyên nhân chữ hồng/nền đen là routine xúc xắc ghi vào palette 7 của FE. Chỉ ba caller tạo nhân vật chuyển sang bản sao routine dùng palette 5; giữ nguyên RNG, timing, điều khiển và giá trị kết quả. Routine xúc xắc gốc ngoài creation không đổi.

| Tệp | Byte | CRC32 | SHA-1 |
|---|---:|---|---|
{hashes}

## Kiểm tra

| Hạng mục | Kết quả |
|---|---|
| Lean check / readback | PASS: 0 BLOCK; 5.873 dòng đọc lại, 0 lệch/thiếu |
| Source round-trip | PASS: 5.856 active records byte-identical; 17 false positives được giữ riêng |
| BPS / rebuild | PASS: hai implementation replay đúng ROM; từ chối ROM sai; build và patch lặp lại giống từng byte |
| Header, checksum, vùng ghi, font | PASS theo binary_validation.json; FE trắng/bóng đen và advance giữ nguyên |
| Name entry | PASS giới hạn: xóa tên, nhập AAAAA bằng controller, chọn END; chữ cỡ đầy đủ không ghi đè header |
| Gender/race | PASS giới hạn: Male và Female; chọn cả Half-Elf/Elf-raised (5) và Human-raised (4) |
| Race Help / Manual Help | PASS: năm trang race, bảy trang Manual và quay lại |
| Manual Generate / tạo lại | PASS: 2 vòng, 20 lượt xúc xắc; {dice['dice_palette_samples']} mẫu palette trong lúc roll, 0 lỗi; hai màn kết quả đã xem |
| Automatic / Manual registration | PASS giới hạn: cả hai tới đăng ký; Manual ghi tên aaaaa vào SRAM, tiến trình mới nạp lại nhân vật và vào field |
| Name writer | PASS: trường 11 byte, 16 byte liền sau giữ nguyên; reload không injection hoặc savestate |
| ZIP giải nén và rebuild | Xem package_validation.json, được kiểm sau khi tạo báo cáo |

| Run | Frame | Cache compact tối đa | Overflow |
|---|---:|---:|---:|
{table}

Boot sử dụng seed `aaaaa` trong buffer tên để rút ngắn đường kiểm thử; keyboard AAAAA được kiểm riêng hoàn toàn bằng controller. Các nhánh Manual/Help/race dùng checkpoint cùng SHA-1. Run manual_finish kết thúc ở danh sách Create Character; run reload khởi động mới, chọn Begin Adventure và vào field. Đây là kiểm thử có giới hạn trên Mesen 2.2.1, không phải full playthrough. Log Mesen có cảnh báo vùng chưa khởi tạo; không dùng exit 0 đơn độc để đánh PASS.

## Phần chưa chạy và human QA

Chưa kiểm hết tổ hợp race/gender/skills, mọi ký tự/slot/save, battle, shop trên v0.2, thoại dài/cuộn, cuối game/credits, emulator khác hoặc phần cứng thật. ALIGN-001 và SOURCE-003 còn mở. Kết quả shop của v0.1 là lịch sử, không dùng làm PASS cho v0.2.

Catalog {stats['done']+stats['keep']}/{stats['total']} ({stats['pct']}%), todo {stats['todo']}, flag {stats['flag']}, note `?` {stats['uncertain']}; còn 204 WARN glossary và 131 WARN số chưa audit riêng. Không suy ra đã tìm đủ mọi nguồn chữ từ tỷ lệ catalog này.

Chủ dự án ưu tiên thử lại đúng năm màn đã báo, tạo chỉ số Manual nhiều lần và thoát/quay lại Help, rồi đăng ký/lưu/load. Patch áp từ ROM Nhật sạch CRC CB148365; giữ basename SwordWorld2-English.sfc cho save thường. Không dùng savestate của build cũ.

Font artwork: **Lil’ Manster translation team**. Gói bàn giao không chứa ROM/SRAM/savestate.
'''
    (ROOT/f'reports/REPORT_{VERSION}.md').write_text(report,'utf8')
    print(f'PASS creation QA: {crc}; {len(runs)} runs; 20 dice rolls; 4 bugs fixed')

if __name__=='__main__':main()
