"""Publish scoped current evidence and release documentation, leaving master intact."""
from pathlib import Path
import csv,io,json
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text('utf8'))
def write(p,s):(R/p).write_text(s.strip()+'\n','utf8')
b=read('build/binary_validation.json');v=b['version'];sha=b['output']['sha1'];crc=b['output']['crc32']
rt=read('reports/runtime_validation.json');a=read('reports/menu_v15_assertions.json')
assert sha==rt['release_sha1']==a['release_sha1'] and a['status']=='PASS'
assert v=='v0.15-menu-stability-humanQA'
changes='''
- Textbox có portrait kết thúc ở x248, cùng mép phải HUD: chừa 8px thay vì sát mép màn hình. Giữ HUD gọn 72px và dòng `HP 11/MP 7`.
- Khi bắt đầu hội thoại, chỉ đưa khung hoàn chỉnh lên màn hình; bỏ lần hiện HUD riêng lẻ trước khi thoại được dựng.
- Ẩn HUD suốt giai đoạn ngủ, gồm fade và màn đen; hiện lại khi menu hoàn chỉnh trở lại.
- Sửa đường upload dùng chung: giữ khung đã hiển thị trong lúc dựng nội dung mới; chuyển đủ tilemap/glyph. Formation không còn liên tục giấu/hiện menu khi đổi vị trí.
- Tối ưu tìm ô trống của cache FE; giảm thời gian dựng Formation. Ngăn đường upload tilemap thuần vẽ lại con trỏ cũ khi chuyển map.
'''.strip()
validation='18 tuyến Mesen 2.2.1, 37.500 frame, 553 ảnh đã xem trên đúng SHA phát hành; không overflow hoặc lỗi Lua. Readback 5.873 dòng, 0 lệch/thiếu; round-trip 5.856 record, 0 lệch; 0 BLOCK. Chín script kiểm binary/font/layout đạt. Python và Flips áp BPS ra cùng ROM, từ chối ROM sai; build lại ROM/BPS giống từng byte.'
performance='Formation với cùng fixture sáu người: từ input đến hoàn tất dựng màn vào giảm 20 → 12 frame (~333 → 200 ms ở 60fps); đổi chỗ gồm animation native giảm 182 → 39 frame (~3.033 → 650 ms). Fixture sáu cặp số khác nhau hoàn tất đổi chỗ trong 55 frame (~917 ms); thứ tự WRAM sau đổi đã được xác nhận. Không tuyên bố mọi thao tác tức thời.'
limits='''
- Đây là kiểm hồi quy có phạm vi, chưa full playthrough; chưa kiểm tổng thể battle/shop/ending/credits, mọi phép hay mọi menu trên bản này.
- Chưa kiểm mọi nhánh Copy/Erase, ghi save/nạp lại, lưu Options qua restart, HP/MP >99 hoặc emulator/máy thật khác.
- Các chuyển tiếp ngắn của game vẫn còn. Ví dụ sau ngủ: endpoint 176 tại frame1773, 0 tại1775, 255 tại1777. Đã sửa chớp tắt liên tục trong lúc dựng; không tuyên bố loại bỏ mọi animation/chuyển tiếp native.
- Ảnh được lấy mẫu; kiểm Lauda/Examine không chứng minh tất cả hội thoại. Log Mesen có cảnh báo uninitialized memory; không có Lua error, overflow hay thoát bất thường trong các tuyến đã chạy.
- ALIGN-001 (giá shop tĩnh) và SOURCE-003 (đầy đủ mọi nguồn chữ) vẫn mở; 100% catalog không đồng nghĩa chứng minh toàn bộ nguồn chữ trong game.
'''.strip()
preserve=f'Save đang chơi được giữ nguyên theo snapshot mới SHA-1 `{a["live_save_preserved_sha1"]}`; không khôi phục đè snapshot lịch sử. 16 tuyến dùng fixture giữ nguyên 8 KiB gameplay SRAM. Boot/dice khởi đầu mới dùng SRAM riêng và khớp nhau; không so chúng với fixture cũ. Fixture sáu người chỉ sửa WRAM của tiến trình thử riêng.'
write('README_VI.md',f'''# Sword World SFC 2 — English {v}

Bản Japan Rev 1 Nhật → Anh, bàn giao human QA. Catalog 5.873/5.873 (100%): 5.463 done, 410 keep, todo/flag 0, năm note `?`.

## Mở bản dựng sẵn

Dùng `SwordWorld2-English.sfc` ở thư mục gốc. CRC32 **{crc}**, SHA-1 **{sha}**, 4.194.304 byte. Giữ basename để dùng save thường. Mở lại/reset ROM mới, không dùng savestate bản cũ để đánh giá sửa lỗi. ZIP không chứa ROM/SRAM/savestate.

## Áp patch

ROM sạch Japan Rev 1 không copier header, 2.097.152 byte: CRC32 **CB148365**, SHA-1 **{b['clean']['sha1']}**. Dùng Floating IPS hoặc:

```powershell
python -X utf8 tools/apply_bps.py build/SwordWorld2-English-{v}.bps "duong-dan-ROM-Nhat.sfc" SwordWorld2-English.sfc
```

## Sửa trong v0.15

{changes}

FE nguyên cỡ, nét trắng và bóng đen; không lớp viền xám. Advance không đổi, `Hello = 19px`. Artwork: **Lil’ Manster translation team**.

## Kiểm tra

{validation}

{performance}

{preserve}

{limits}

Báo cáo: `reports/REPORT_{v}.md`, `reports/HUMAN_QA.md`. Build một lệnh: `docs/REBUILD.md`. Gói ZIP được giải nén/build độc lập trước bàn giao; bằng chứng tại `reports/package_validation.json`.
''')
write('KNOWN_ISSUES.md',f'''# Hạn chế {v}

ROM CRC32 **{crc}**, SHA-1 **{sha}**. Bằng chứng hiện tại: 18 tuyến v15f; các bản trước/superseded không được tính vào số liệu này.

{limits}

- SOURCE-003: logo/bản quyền Nhật giữ nguyên; 17 scan false positives không chèn; M005_004, M005_00C, M138_008, M149_00F, M16B_000 chưa rõ hết reachability.
- ALIGN-001: giá tĩnh M004_026..02D/M004_031 chưa được kiểm ở shop trên v0.15.
- Tên tối đa năm ký tự/11 byte. Cache 186 tile, tối đa quan sát 144 tile trên tuyến sáu người, không overflow.
- Năm note `?`, 187 WARN glossary, 131 WARN số, hai WARN inconsistency (M086_025/M086_027); không BLOCK. Chưa audit chéo. Một lượt voice 3.731 dialogue đã hoàn tất trước đây; vòng này không đổi catalog. Codec không hỗ trợ `[p]`.

{preserve}

{performance}
''')
scope=dict(field='Boot từ SRAM sao chép, vào field tự nhiên',examine='Examine, Nothing here, đóng',
 innwalk='Đi tới Lauda và mở lời chào',innsleep='Yes tại inn, tiền FE, fade/màn đen, menu trở lại',
 formation='Sáu người, vào Formation và đổi vị trí',exit='Đi từ nhà trọ ra menu địa điểm',
 mapreturn='Chọn nhà trọ, đổi map, mở/đóng menu',transition='Lấy mẫu dày iris/map-entry, không mũi tên lẻ',
 repeated='Lặp Examine/menu/đóng/đi bộ',distinct='Sáu cặp HP/MP khác nhau, xác nhận thứ tự sau swap',
 sixhud='Sáu người, HUD và Examine, đóng/mở',inntalk='Talk Lauda, quay lại menu, tạm biệt',
 nomagic='Thông báo không có phép, quay lại/đóng',equipment='Equipment cơ bản, quay lại/đóng',
 onset='Lấy mẫu dày lúc NPC bắt đầu nói',sleepedge='Lấy mẫu dày quanh Yes/fade/ngủ',
 boot='Boot mới, name entry/START-to-END, gender/race/manual',dice='Xúc xắc manual và màn xác nhận')
rows='\n'.join(f'| {x["tag"]} | {x["metrics"]["frames"]} | PASS | {scope[x["tag"][5:]]} |' for x in rt['current_runs'])
write(f'reports/REPORT_{v}.md',f'''# Báo cáo {v}

Trạng thái: human QA candidate; sửa FIELD-040..044. Không chứng nhận chơi hết game.

{changes}

## Binary/static

{validation}

Clean: CRC32 CB148365, SHA-1 {b['clean']['sha1']}. Output: CRC32 {crc}, SHA-1 {sha}. BPS SHA-1 {b['patch']['sha1']}.

Replay và rebuild là hai kiểm tra độc lập. Gói giải nén được tải mới toolchain đã ghim, build và so byte; xem `reports/package_validation.json`. Catalog 100%, todo/flag 0, năm note `?`; không đổi bản dịch trong vòng này.

## Runtime trên đúng binary

| Tuyến | Frame | Kết quả | Phạm vi |
|---|---:|---|---|
{rows}

{performance}

Formation giữ endpoint hiển thị xuyên suốt frame112–2599; Examine frame106–708 không bật/tắt. NPC onset giữ ẩn tới frame504, chỉ publish khi dialogue latch có hiệu lực tại505. Sleep và sleepedge giữ ẩn frame990–1513. Khung portrait x8..248, lề phải8px; HUD72px. Các số đo/assert tại `reports/menu_v15_assertions.json`.

553 ảnh cùng SHA256 nằm trong `analysis/v15_reviewed_images.json`; chỉ đóng gói ảnh đã review và log/script liên quan. 37.500 frame là tổng18 tuyến v15f, không cộng các thử nghiệm binary cũ.

{preserve}

## Chưa chạy và giới hạn

{limits}

Font artwork: **Lil’ Manster translation team**. FE trắng/bóng đen, không viền xám. Build: `docs/REBUILD.md`.
''')
write('reports/HUMAN_QA.md',f'''# Human QA — {v}

Dùng ROM CRC32 **{crc}**. Mở mới/reset, nạp save thường; không nạp state build cũ.

1. Examine: mép phải textbox phải thẳng với mép HUD và chừa lề8px; chữ/viền không tràn.
2. Nói chuyện nhiều NPC: không có HUD hiện lẻ trước khi hộp thoại xuất hiện. Đóng thoại rồi đi lại.
3. Stay the Night chọn Yes: tiền FE, HUD ẩn trong fade và suốt màn đen; sau đó menu trở lại bình thường.
4. Formation với nhiều thành viên: vào/ra, đổi chỗ vài cặp, xác nhận đúng tên/HP/MP và menu không chớp tắt khi dựng lại.
5. Ra/vào world map, mở/đóng các submenu: không mũi tên sót lại trên map. Giữ HUD gọn `HP 11/MP 7`.
6. Tiếp tục playtest các chức năng chưa phủ hết: battle, shop, phép, save/load, Options, ending.

Đã kiểm: {validation}

{performance}

{limits}

Gửi ảnh và thao tác tái hiện hoặc ghi `bugs.tsv`. Đây là bản đủ ROM/BPS/ZIP để chủ dự án QA; checkpoint nội bộ không yêu cầu người dùng nhắc continue.
''')
p=R/'docs/REBUILD.md';s=p.read_text('utf8');s=s[:s.index('The runtime harness requires')]
s=s.replace('v0.14-examine-hud-humanQA',v)
s+='''The runtime harness requires the separately supplied private fixture analysis/v15_baseline/current-save.srm (SHA-1 c9623b81d83dfadf1b29c9bd13e7709cb7af8043). No ROM, SRAM or savestate is shipped. Run analysis/run_v15.py, run_v15_extra.py, run_v15_targeted.py, and run_v15_final_transition.py strictly sequentially, with a fresh common prefix and exact-ROM checkpoints; inspect each script's arguments before reuse. The installed current save is separate from this historical fixture and must never be restored from it.

Current evidence: v15f, SHA-1 1fba1144afa5ff346cc8ee1ad0f2ddf8be4e5610, eighteen routes. The image ledger contains553 visually reviewed images. tools/finalize_menu_v15.py verifies identity, checkpoint lineage, visibility intervals, final Formation rebuild timing, actual party reordering, private gameplay SRAM and current live-save snapshot. Its historical hashes/prefixes are intentional: adapt them for a new revision rather than applying old finalizers blindly.

The binary build and extracted-ZIP rebuild do not require the private fixture or runtime dumps. Checkpoint files record recovery state only; continue authorized work through validation and delivery.
'''
write('docs/REBUILD.md',s)
p=R/'bugs.tsv';items=list(csv.DictReader(io.StringIO(p.read_text('utf8')),delimiter='\t'));fields=list(items[0])
new=[('FIELD-040','Portrait dialogue','Textbox touches screen right edge','Width30 tiles, x8..248 and8px margin, aligned with compact HUD.'),
 ('FIELD-041','NPC dialogue onset','HUD flashes alone before dialogue','Defer publication until complete tilemap; dense onset review and hidden0..504/visible505 assertions.'),
 ('FIELD-042','Inn sleep','HUD remains during fade and black screen','Sleep suppression spans fade/dark interval; hidden990..1513 verified on two routes.'),
 ('FIELD-043','Formation/shared menus','Entry stutter and repeated menu flicker on swapping','Preserve published panel during rebuild; fix upload NMI endpoints/full tilemap; bounded next-free cache hint. Entry20->12, swap182->39 frames on same fixture; distinct reorder verified.'),
 ('FIELD-044','Map entry','Orphan arrow while transitioning from menu to field','Plain tilemap path suppresses stale selector/scroll repaint, restores pointers after upload; exact-build iris screenshots reviewed.')]
for id,where,what,note in new:
 row={k:'' for k in fields};row.update(bug_id=id,build_crc32='4EBC4281',where=where,what=what,screenshot='analysis/v15_reviewed_images.json',status='fixed',fix_note=note+' Verified CRC42BEFFC3; scoped regression.')
 items=[x for x in items if x['bug_id']!=id]+[row]
with p.open('w',encoding='utf8',newline='') as f: w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(items)
decision='- 2026-11-11 / v0.15 FIELD-040..044: textbox x8..248; HUD72px retained; publish complete field panels, suppress HUD throughout sleep, preserve Formation while rendering, next-free cache hint, plain tilemap transfer never repaints stale arrows. Exact-build18 routes/37500 frames; source/save protected. Checkpoints are recovery data only; no handoff-induced pause.'
p=R/'DECISIONS.md';s=p.read_text('utf8')
if decision not in s:write('DECISIONS.md',s+'\n'+decision)
print('v0.15 release documents and five scoped bug records updated')
