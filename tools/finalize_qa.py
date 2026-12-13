"""Record the explicitly observed release probes and human-QA limitations.

Run only after viewing the screenshots listed below. Assertions verify process
metadata and byte evidence; they cannot substitute for visual inspection.
"""
from pathlib import Path
import collections,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import lean

def read(rel):return json.loads((ROOT/rel).read_text('utf8'))
def write(rel,value):(ROOT/rel).write_text(json.dumps(value,ensure_ascii=False,indent=2),'utf8')

def main():
    binary=read('build/binary_validation.json');sha=binary['output']['sha1'];crc=binary['output']['crc32']
    observed={
      'qa_release':['01000','02700','06500','12500','15300','16800','18200'],
      'qa_release_reload':['02000','04000'],
      'qa_shop_fixed':['03400','04400','05800','06800','08000'],
      'qa_shop_confirm':['00400','00600','01400'],
      'qa_release_dialogue':['00600','01400','02400'],
      'qa_hud_verified':['00100'],
      'qa_shop_no':['01600','02400'],
      'qa_shop_yes':['01600','01900','02400','03000','03800'],
    }
    evidence=[];runs=[]
    for tag,frames in observed.items():
        run=read(f'analysis/{tag}/run.json');metrics=read(f'analysis/{tag}/metrics.json')
        assert run['sha1']==sha and run['exit_code']==0
        assert metrics['frames']==run['frames_requested'] and metrics['overflow']==0 and metrics['initialized']
        assert metrics['capacity']==186
        assert metrics['loaded_checkpoint']==bool(run['checkpoint_input'])
        runs.append(dict(tag=tag,**run,metrics=metrics,observed_screenshots=frames))
        for file in ['run.json','metrics.json','probe.lua','reader_calls.tsv','log.txt']:
            evidence.append(f'analysis/{tag}/{file}')
        evidence += [f'analysis/{tag}/{frame}.png' for frame in frames]
    guard=read('analysis/qa_release/name_writer_guard.json')
    assert guard['name_hex']=='13c113c113c113c113c10f'
    assert guard['adjacent_before']==guard['adjacent_after']
    reload=read('analysis/qa_release_reload/run.json')
    assert not reload['instrumented'] and not reload['checkpoint_input']
    for tag in ['qa_release','qa_release_reload']:
        ram=(ROOT/f'analysis/{tag}/wram.bin').read_bytes()
        assert ram[0x664:0x66f]==bytes.fromhex(guard['name_hex'])
    saved=(ROOT/'analysis/qa_release/sram.bin').read_bytes()
    assert saved[0x10:0x1b]==bytes.fromhex(guard['name_hex'])
    import struct
    hud=ROOT/'analysis/qa_hud_verified'
    ram=(hud/'wram.bin').read_bytes();cache=(hud/'sram.bin').read_bytes();vram=(hud/'vram.bin').read_bytes()
    tiles={struct.unpack_from('<H',ram,0x4000+y*64+x*2)[0]&0x3ff for y in [2,3,4] for x in range(25,30)}
    tiles=sorted(t for t in tiles if 0x12d<=t<0x1ed)
    assert tiles
    for t in tiles:
        assert cache[0x2100+(t-0x12d)*16:0x2110+(t-0x12d)*16]==vram[0xc000+t*16:0xc010+t*16],hex(t)
    write('audit/hud_upload_validation.json',dict(status='PASS',output_sha1=sha,
          tiles=[f'{t:03X}' for t in tiles],scope='First field HUD after new registration: SRAM cache pixels match actual VRAM for all occupied HUD tiles. Screenshot inspected.'))
    static=ROOT/'analysis/qa_shop_confirm'
    cache=(static/'sram.bin').read_bytes();vram=(static/'vram.bin').read_bytes()
    asset=(ROOT/'adapter/assets/fe_fixed_ui.bin').read_bytes()
    for i,t in enumerate([0x12e,0x136,0x1e9,0x1ea,0x1eb,0x1ec]):
        assert cache[0x2100+(t-0x12d)*16:0x2110+(t-0x12d)*16]==asset[i*16:i*16+16]
        assert vram[0xc000+t*16:0xc010+t*16]==asset[i*16:i*16+16]
    write('audit/static_ui_validation.json',dict(status='PASS',output_sha1=sha,
          protected_tiles=['12E','136','1E9','1EA','1EB','1EC'],
          scope='Six fixed UI tiles match FE source assets in SRAM/VRAM; strength, price, Yes/No and both choice branches visually inspected.'))
    shop_money={tag:int.from_bytes((ROOT/f'analysis/{tag}/wram.bin').read_bytes()[0x7a1:0x7a4],'little')
                for tag in ['qa_shop_fixed','qa_shop_no','qa_shop_yes']}
    assert shop_money=={'qa_shop_fixed':3800,'qa_shop_no':3800,'qa_shop_yes':3770}
    write('audit/shop_choice_validation.json',dict(status='PASS',output_sha1=sha,
          money_wram_07A1_07A3=shop_money,
          scope='One Dagger(1), price 30 G: No returns to list without payment; Yes opens Equip this?, declining equip returns to shop with 30 G deducted. Screenshots inspected. No other transaction/error paths proven.'))
    write('audit/name_save_validation.json',dict(status='PASS',output_sha1=sha,guard=guard,
          field='WRAM $0664-$066E, 11 bytes',sram_offset='0010',fresh_process_load='PASS',
          registration_instrument='Five lowercase letters seeded into input buffer; real native registration/save route. Keyboard input itself observed separately in qa_name5_verified.',
          scope='One five-character lowercase name, slot one. All characters/slots/saves are not proven.'))
    evidence += ['analysis/qa_release/name_writer_guard.json','analysis/qa_final_schedule.json',
                 'analysis/qa_name_final.lua','analysis/qa_reload_schedule.json',
                 'analysis/qa_shop_fixed_schedule.json','analysis/qa_shop_confirm_schedule.json',
                 'analysis/qa_release_dialogue_schedule.json','analysis/qa_hud_snapshot_schedule.json']
    evidence += ['analysis/qa_shop_no_schedule.json','analysis/qa_shop_yes_schedule.json']
    historical={
      'qa_old_save_fixed':['02200','05000'],
      'qa_name5_verified':['02700'],
      'qa_walk_final':['00600'],
      'qa_shop_buy':['01800'],
      'qa_numericfix':['15300','16800'],
      'qa_name_saved':['06500'],
      'field_font_fixed':['12500'],
      'qa_release_pre_hud':['12500'],
      'qa_static_before':['00400','01400'],
      **{f'voice_{v}_verified':['02200'] for v in [1,2,4,8]},
    }
    history=[]
    for tag,frames in historical.items():
        p=ROOT/f'analysis/{tag}/run.json'
        if p.exists():
            history.append(dict(tag=tag,**read(p)))
            evidence.append(f'analysis/{tag}/run.json')
        for frame in frames:evidence.append(f'analysis/{tag}/{frame}.png')
    for rel in evidence:assert (ROOT/rel).is_file(),rel
    runtime=dict(release_sha1=sha,release_crc32=crc,stage='human QA candidate',
                 emulator='Mesen 2.2.1 (2.2.1+20ba206cef5ba207c21203176d02cb9f43dda9fb)',
                 current_runs=runs,historical_runs=history,evidence_files=sorted(set(evidence)),
                 notes=['Screenshots in current_runs were visually inspected.',
                        'qa_release seeds aaaaa in RAM at name END to accelerate registration; save writer is real.',
                        'Checkpoint runs load only the matching ROM SHA-1. Fresh-process save load uses neither checkpoint nor RAM injection.',
                        'Historical old-save and isolated four-voice results are explicitly not full current-build playthroughs.',
                        'Fresh-process shop route uses an existing early-game test SRAM; it is separate from the newly registered qa_release character.',
                        'Mesen logs contain uninitialized-memory diagnostics; exit 0 alone is not correctness proof.'],
                 not_run=['full playthrough','battle','all shops and error branches','ending/credits',
                          'all submenus','long scrolling and all dynamic insertion paths',
                          'Snes9x','bsnes','real hardware','cross-audit of English'])
    write('reports/runtime_validation.json',runtime)
    stats=lean.write_status(ROOT,lean.load_master(ROOT),quiet=True)
    issues=collections.Counter(r['code'] for r in lean.read_tsv(ROOT/'audit/issues_all.tsv'))
    run_table='\n'.join(f"| {r['tag']} | {r['metrics']['frames']} | {r['metrics']['max_compact_tiles']}/{r['metrics']['capacity']} | 0 | {'checkpoint' if r['checkpoint_input'] else 'fresh process'} |" for r in runs)
    hashes='\n'.join(f"| {label} | {binary[key]['size']:,} | {binary[key]['crc32']} | `{binary[key]['sha1']}` |" for label,key in [('ROM sạch','clean'),('ROM Anh','output'),('Patch BPS','patch')])
    report=f'''# Báo cáo v0.1-humanQA

## Kết quả bàn giao

Patch candidate sẵn sàng cho audit chéo và human QA theo phạm vi dưới đây. Catalog {stats['done']+stats['keep']}/{stats['total']} ({stats['pct']}%): {stats['done']} done, {stats['keep']} keep, {stats['todo']} todo, {stats['flag']} flag, {stats['uncertain']} note `?`. Đã đọc một lượt giọng của 3.731 dòng dialogue. Chưa chứng minh đã tìm hết mọi nguồn chữ và chưa chạy hết game.

| Tệp | Byte | CRC32 | SHA-1 |
|---|---:|---|---|
{hashes}

ROM sạch là Japan Rev 1 headerless Fast LoROM. BPS từ đúng ROM này, giữ basename ROM kết quả `SwordWorld2-English.sfc`. Không phân phối ROM/save/state.

## Kiểm tra tĩnh và nhị phân

| Kiểm tra | Kết quả | Phạm vi |
|---|---|---|
| Lean check | PASS | 0 BLOCK; còn {issues['GLOSSARY']} WARN glossary, {issues['NUMBER']} WARN số; chưa soát từng WARN |
| Round-trip nguồn | PASS | 5.856 active records, 0 byte khác ROM sạch; 17 false positives giữ riêng |
| Readback ROM Anh | PASS | 5.873 dòng, 0 lệch, 0 thiếu; đi qua directory trong ROM |
| BPS replay | PASS | Python và Floating IPS tạo đúng output; cả hai từ chối input sửa một byte |
| Rebuild | PASS | Build mới và patch mới byte-identical; tách biệt với replay |
| Header/checksum/phạm vi ghi | PASS | Map 30, ROM 4 MiB, SRAM 16 KiB, checksum/complement; chỉ các vùng khai báo |
| FE/font/layout | PASS | 95 ASCII giữ white/shadow, không gray; advance gốc; Hello = 19 px; bốn voice, wrap và gauge tokens |
| Rebuild từ ZIP giải nén | Xem `package_validation.json` | Script đóng gói chỉ hoàn tất sau khi thêm riêng ROM sạch, tải tool sạch, rebuild và so byte |

## Runtime đã quan sát

Emulator: {runtime['emulator']}. Bảng này là smoke test có ảnh, không phải full playthrough.

| Nhóm | Kết quả | Giới hạn |
|---|---|---|
| Boot/title/tạo nhân vật/field | PASS | Lượt qa_release trên đúng SHA-1; tên aaaaa được seed vào buffer để rút ngắn thao tác |
| Name writer/lưu/load | PASS | Tên 5 chữ thường, trường 11 byte, 16 byte liền sau không đổi; SRAM rồi tiến trình mới load đúng; reload không injection/state |
| Field HUD, Magic, Equip, Options | PASS giới hạn | Đã xem các màn ghi trong manifest; không phải mọi submenu/giá trị |
| City list/chuyển map/cuộn danh sách | PASS giới hạn | Đầu Oran và đường tới Arms Shop; đã sửa partial-tile rác giữa các dòng |
| Shop | PASS giới hạn | Menu, loại, danh sách Dagger/Katar, Strength, giá/G/slash, Yes/No; hủy mua giữ 3.800 G, mua Dagger(1) trừ đúng 30 G rồi từ chối equip. Các giao dịch/nhánh lỗi khác chưa chạy |
| Thoại NPC | PASS giới hạn | Chủ quán Lauda đầu game; chưa phủ mọi voice, dynamic names hoặc thoại dài |
| Save Nhật cũ | PASS lịch sử giới hạn | Một save đầu game, build A6EEEDF3; tên kana HUD và thoại đã xem. Không bảo đảm mọi save cũ |
| Bốn voice runtime | PASS test cô lập lịch sử | Test ROM CRC 0766D3DA; mỗi voice 2.200 frame, chưa phải bốn lượt chơi build cuối |
| Battle/ending/full playthrough | NOT_RUN | Chưa có đường kiểm thử hoàn chỉnh trong lượt này |
| Snes9x/bsnes/hardware | NOT_RUN | Chưa chạy |

| Run hiện tại | Frame | Cache tối đa | Overflow | Khởi chạy |
|---|---:|---:|---:|---|
{run_table}

Các screenshot đã xem, SHA-1 ROM, lịch input và Lua hash nằm trong `runtime_validation.json`. Probes dùng checkpoint luôn kiểm SHA-1; checkpoint và RAM dumps không nằm trong ZIP. Log Mesen có cảnh báo đọc vùng chưa khởi tạo, vì vậy exit 0 không được dùng một mình để đánh PASS.

Đường shop dùng SRAM test đầu game có sẵn, tách biệt nhân vật mới tạo trong qa_release. Kết quả tiền và nhánh lựa chọn ở `audit/shop_choice_validation.json`.

## Hạn chế và việc human QA

- ALIGN-001: cột giá tĩnh M004_026..02D/M004_031 chưa xác nhận; source placeholders và computed callers/đồ họa/ending còn SOURCE-003.
- Chưa chứng minh mọi buffer/caller: staging $7F:1F02, cache 186 tile, vùng clear/highlight và mọi chuyển cảnh. Đã sửa cache của các dòng shop ngoài màn hình và bảo vệ tile UI cố định; đo được không overflow trong những run trên.
- Chưa chạy battle, mọi shop/error branch, mọi submenu, long scrolling, cuối game, credits, full playthrough hay audit chéo tiếng Anh.
- Tiêu chí bàn giao là candidate để human QA; không gọi đây là bản đã qua chơi hết. Xem `HUMAN_QA.md`, `KNOWN_ISSUES.md` và `bugs.tsv` để tái hiện/báo lỗi.

Font artwork: **Lil’ Manster translation team**. Giữ white strokes và black drop shadow, bỏ gray edging; compact UI là bản rút còn tám pixel, các ô số cố định giữ stride tám pixel.
'''
    (ROOT/'reports/REPORT_v0.1-humanQA.md').write_text(report,'utf8')
    print(f'QA report ready: {crc}, {len(runs)} current runs, {len(evidence)} evidence files')

if __name__=='__main__':main()
