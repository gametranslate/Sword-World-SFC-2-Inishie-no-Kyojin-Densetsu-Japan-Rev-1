"""Current scoped release documentation, without changing the catalog."""
from pathlib import Path
import csv,io,json
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text('utf8'))
def write(p,s):(R/p).write_text(s.strip()+'\n','utf8')
b=read('build/binary_validation.json');v=b['version'];sha=b['output']['sha1'];crc=b['output']['crc32']
rt=read('reports/runtime_validation.json');a=read('reports/examine_v14_assertions.json')
assert sha==rt['release_sha1']==a['release_sha1'] and a['status']=='PASS'
changes='''
- Sửa lỗi Examine làm toàn bộ khung thoại/HUD bật tắt theo từng ký tự: tách trạng thái hội thoại khỏi cờ con trỏ mà game tự xóa khi mở lời thoại.
- Thu HUD từ 80px về 72px, dùng `HP 11/MP 7`: không có khoảng trắng hai bên `/`, giữ khoảng cách giữa HP/MP và số. Giữ viền native và glyph FE nguyên cỡ; cặp số dày chỉ tận dụng cột trống sau glyph, không xóa nét trắng/bóng đen.
- Kiểm lại đóng/mở lặp, hội thoại Lauda, thông báo không có phép, đội sáu người và đi từ nhà trọ ra menu địa điểm rồi trở lại. HUD vẫn ẩn sau khi đóng menu hoặc trở về map.
- Giữ các sửa v0.13; vòng này không đổi catalog hay tuyên bố kiểm lại mọi lỗi v0.13.
'''.strip()
validation='Mesen 2.2.1: 10 tuyến, 19.100 frame, 50 ảnh đã xem trên đúng ROM phát hành. Examine frame 360–500: bản cũ 26 lần đổi trạng thái hiển thị, bản mới 0. Readback 5.873 dòng, 0 lệch/thiếu; 0 BLOCK; chín script kiểm tra đạt. Cả Python và Flips áp BPS khớp ROM, từ chối ROM sai; ROM/BPS build lại giống từng byte.'
limits='''
- Chưa full playthrough; chưa kiểm tổng thể battle/shop/ending/credits và mọi phép trên bản này. Các kiểm tra v0.13 là lịch sử, không tính là đã chạy lại.
- Chưa kiểm mọi nhánh Copy/Erase, ghi save/nạp lại, lưu Options qua restart, HP/MP >99 hoặc emulator/máy thật khác.
- ALIGN-001 (giá shop tĩnh) và SOURCE-003 (mọi nguồn chữ) vẫn mở. 100% catalog không đồng nghĩa đã chứng minh toàn bộ nguồn chữ trong game.
- Vẫn có các frame dựng lại ngắn ở ranh giới đóng/mở native; lỗi được sửa và đo ở đây là chớp tắt liên tục trong lúc thoại đang hiện từng chữ.
- Đội sáu người và các cặp số dùng fixture WRAM riêng; không ghi vào save đang chơi. Hai entry thoại đều đã chạy, nhưng ví dụ NPC có portrait, không coi là kiểm riêng toàn bộ thoại không portrait.
'''.strip()
write('README_VI.md',f'''# Sword World SFC 2 — English {v}

Bản Nhật → Anh Japan Rev 1, bàn giao human QA. Catalog 5.873/5.873 (100%): 5.463 done, 410 keep, todo/flag 0, năm note `?`.

## Mở ROM dựng sẵn

Dùng `SwordWorld2-English.sfc` tại thư mục gốc: CRC32 **{crc}**, SHA-1 **{sha}**, 4.194.304 byte. Giữ basename để dùng save thường. Reset/mở lại ROM mới; không nạp savestate từ build cũ để kiểm bản sửa. Save đang chơi được giữ nguyên. ZIP không chứa ROM/SRAM/savestate.

## Áp patch

Dùng ROM Nhật Rev 1 sạch không copier header, 2.097.152 byte, CRC32 **CB148365**, SHA-1 **a90412a32828fdf02968bf7b1f2efd57453ef031**. Floating IPS hoặc:

```powershell
python -X utf8 tools/apply_bps.py build/SwordWorld2-English-{v}.bps "duong-dan-ROM-Nhat.sfc" SwordWorld2-English.sfc
```

## Sửa trong v0.14

{changes}

FE chỉ giữ nét trắng và bóng đen, bỏ viền xám. Advance toàn cục không đổi, `Hello = 19px`. Artwork: **Lil’ Manster translation team**.

## Kiểm tra

{validation}

Đo đủ 10.000 cặp HP/MP 0–99 trong lòng khung 56px. Runtime kiểm 44/44, 99/99, 14/18, 24/22, 0/0, 11/7; hình và giá trị WRAM khớp. ZIP được giải nén và build riêng trước bàn giao.

{limits}

Chi tiết: `reports/REPORT_{v}.md`, `reports/HUMAN_QA.md`; build bằng một lệnh tại `docs/REBUILD.md`.
''')
write('KNOWN_ISSUES.md',f'''# Hạn chế {v}

ROM CRC32 **{crc}**, SHA-1 **{sha}**. Bằng chứng hiện tại v14a/v14b trong `reports/runtime_validation.json`; bản cũ trong `reports/runtime_validation_v0.13.json` là lịch sử.

{limits}

- SOURCE-003: logo/bản quyền Nhật giữ nguyên; 17 scan false positives không chèn; M005_004, M005_00C, M138_008, M149_00F, M16B_000 chưa rõ hết reachability.
- ALIGN-001: giá tĩnh M004_026..02D/M004_031 chưa được kiểm ở shop trên v0.14. Không tuyên bố sửa mọi caller tiền ở shop.
- Tên tối đa năm ký tự/11 byte. HUD rộng chín tile, glyph FE không thu nhỏ. Không dùng savestate khác build để đánh giá.
- Save đang chơi SHA-1 `c9623b81d83dfadf1b29c9bd13e7709cb7af8043` được giữ nguyên. Không khôi phục đè save lịch sử.
- Compact cache 186 tile; không overflow trên 10 tuyến đã chạy. SRAM 16 KiB, phần thêm dùng render scratch; 8 KiB gameplay SRAM không đổi.
- Năm note `?`, 187 WARN glossary, 131 WARN số, hai WARN inconsistency (M086_025/M086_027); không BLOCK. Chưa audit chéo. Một lượt voice 3.731 dialogue đã hoàn tất trước đây; vòng này không sửa catalog. Codec không hỗ trợ `[p]`.
''')
scope={
'v14a_field':'Boot từ SRAM sao chép, vào game tự nhiên',
'v14a_examine':'Examine, thoại Nothing here, đóng',
'v14a_repeated':'Examine lặp, hủy, mở/đóng menu và đi bộ',
'v14a_sixhud':'Sáu người, Examine che phần HUD chồng thoại, đóng/mở lại',
'v14a_innwalk':'Đi tới Lauda và mở lời chào',
'v14a_inntalk':'Talk, quay lại lựa chọn, lời tạm biệt và đóng',
'v14a_exit':'Đi ra menu địa điểm; HUD hiện đúng khi còn menu',
'v14a_nomagic':'Thông báo không có phép, quay lại/đóng',
'v14b_values':'Sáu cặp HP/MP đã xác nhận qua WRAM và ảnh',
'v14b_mapreturn':'Chọn nhà trọ từ menu địa điểm, vào map, mở/đóng menu'}
table='\n'.join(f'| {x["tag"]} | {x["metrics"]["frames"]} | PASS | {scope[x["tag"]]} |' for x in rt['current_runs'])
write(f'reports/REPORT_{v}.md',f'''# Báo cáo {v}

Trạng thái: human QA candidate. Hai lỗi ưu tiên FIELD-038/039 đã sửa; không chứng nhận chơi hết game.

{changes}

## Kiểm binary/static

{validation}

Clean: CRC32 CB148365, SHA-1 {b['clean']['sha1']}. Output: CRC32 {crc}, SHA-1 {sha}. BPS SHA-1 {b['patch']['sha1']}.
Replay và rebuild là hai kiểm tra độc lập, đều đạt. Gói được kiểm tại `reports/package_validation.json` sau khi giải nén và tải mới toolchain cố định. Catalog 100%, todo/flag 0, năm note `?`; không thay bản dịch trong vòng này.

## Runtime trên đúng bản phát hành

| Tuyến | Frame | Kết quả | Phạm vi |
|---|---:|---|---|
{table}

Đo Examine frame 360–500: baseline {a['baseline_sha1']} có 26 lần đổi endpoint; bản mới 0. Các khoảng thoại liên tục, reset latch sau đóng và ẩn HUD sau map-return được assert riêng. Độ rộng native 72px; toàn bộ 10.000 cặp 0–99 khớp 56px trong khung. Dense-digit tracking chỉ bỏ cột trống sau glyph, cả hai lớp pixel được kiểm.

50 ảnh và SHA256 nằm trong `analysis/v14_reviewed_images.json`; các ảnh/tables được đóng gói theo danh sách tường minh. Fixture v14a_hudvalues ban đầu không giữ được các số khác nhau, đã loại khỏi bằng chứng; dùng v14b_values với WRAM thực tế đã xác nhận. Save gốc và 8 KiB gameplay SRAM của mọi tuyến không đổi.

## Chưa chạy và giới hạn

{limits}

Font artwork: **Lil’ Manster translation team**. Chỉ trắng/bóng đen, không lớp viền xám. Quy trình build lại: `docs/REBUILD.md`.
''')
write('reports/HUMAN_QA.md',f'''# Human QA — {v}

Dùng ROM CRC32 **{crc}**, mở mới/reset và nạp save thường. Không dùng state của bản cũ.

1. Examine nhiều lần: xem chữ từ đầu tới hết; khung thoại và name/HP/MP phải giữ ổn định, không chớp tắt theo từng chữ.
2. Xác nhận HUD gọn, ví dụ `HP 11/MP 7`, không khoảng trắng sát `/`; số/viền không bị cắt. Thử đội một và sáu người nếu có.
3. Hủy Examine, mở/đóng menu, đi ra menu địa điểm rồi quay lại: HUD chỉ hiện khi cần, ẩn trong đi bộ.
4. Tiếp tục kiểm các lỗi trước đây (Level Up, inn, Gaius, Equipment, Magic). Chúng được giữ lại nhưng chưa chạy lại toàn bộ trong vòng hai lỗi ưu tiên này.

Đã kiểm bằng máy: {validation}

{limits}

Ghi thêm lỗi vào `bugs.tsv`, kèm ảnh và cách tái hiện. ROM sạch và save gốc không bị sửa.
''')
p=R/'docs/REBUILD.md';s=p.read_text('utf8');s=s[:s.index('The runtime harness requires')]
s=s.replace('v0.13-field-menus-humanQA',v)
s+='''The runtime harness requires the separately supplied private fixture analysis/v14_baseline/current-save.srm (SHA-1 c9623b81d83dfadf1b29c9bd13e7709cb7af8043). No ROM, SRAM or savestate is shipped. Start analysis/run_v14.py with a fresh prefix, then run_v14_extra.py sequentially. run_v14_values.py references exact v14a checkpoints; adapt those paths to the new exact-ROM checkpoints before rerunning it.

Current reviewed evidence: v14a/v14b, SHA-1 09a4682eb560f466f59a6b30277c5ffbd65ef71a, ten routes. Six-member/mixed-number fixtures modify isolated WRAM only. Natural map exit/reentry is separate. Review screenshots before creating analysis/v14_reviewed_images.json. tools/finalize_examine_v14.py uses the ledger and private raw dumps to compare baseline flicker, stable dialogue intervals, HUD state, and save preservation. These private dumps are not shipped. Update explicit prefixes/hashes after source changes.

The one-command binary build and extracted-ZIP rebuild need neither private fixtures nor runtime evidence. Do not rerun old one-shot audit generators/finalizers over the delivered master.
'''
write('docs/REBUILD.md',s)
p=R/'bugs.tsv';rows=list(csv.DictReader(io.StringIO(p.read_text('utf8')),delimiter='\t'));fields=list(rows[0])
for id,where,what,note in [
 ('FIELD-038','Examine dialogue','Continuous dialogue/HUD flicker while text draws','Separate dialogue latch from native cursor flags. Baseline26/current0 window transitions frames360..500; repeated/NPC paths and hide reset verified. CRC4EBC4281'),
 ('FIELD-039','Field party HUD','HUD too wide; remove spaces around slash','Native width9 tiles/72px. HP 11/MP 7, full-size FE; all10000 pairs0..99 fit56px. Six mixed pairs verified in WRAM/screenshots. CRC4EBC4281')]:
 row={k:'' for k in fields};row.update(bug_id=id,build_crc32='16CD7678',where=where,what=what,screenshot='analysis/v14_baseline/user-report.png',status='fixed',fix_note=note)
 rows=[x for x in rows if x['bug_id']!=id]+[row]
with p.open('w',encoding='utf8',newline='') as f: w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
decision='- 2026-11-11 / v0.14 FIELD-038/039: dialogue visibility has its own latch, independent of cursor flags; reset at modal/HUD rebuild. Restore native72px HUD with HP 11/MP 7; label spaces adapt and dense digits consume only blank trailing columns, full FE strokes/shadows preserved. No catalog edits; scoped exact-ROM QA; silent checkpoints never stop authorized work.'
p=R/'DECISIONS.md';s=p.read_text('utf8')
if decision not in s:write('DECISIONS.md',s+'\n'+decision)
print('v0.14 delivery documents ready')
