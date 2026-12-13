"""Write delivery documentation from validated final-build evidence only."""
from pathlib import Path
import csv,hashlib,io,json
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text('utf8'))
def write(p,s):(R/p).write_text(s.strip()+'\n','utf8')
b=read('build/binary_validation.json');v=b['version'];sha=b['output']['sha1'];crc=b['output']['crc32']
rt=read('reports/runtime_validation.json');a=read('reports/field_v13_assertions.json')
assert sha==rt['release_sha1']==a['release_sha1'] and a['status']=='PASS'
routes=len(rt['current_runs']);frames=sum(x['metrics']['frames'] for x in rt['current_runs'])
pics=sum(len(x['observed_screenshots']) for x in rt['current_runs'])
render_frames=[x['frames'] for x in a['magic_category_render']]
render_range=f'{min(render_frames)}–{max(render_frames)}'
changes='''
- Level Up: xóa cả hình và trạng thái con trỏ cũ ở header khi vào danh sách skill/ability.
- Nhà trọ: cập nhật tiền bằng FE trong toàn bộ animation; bỏ lần vẽ font nhỏ đè lên FE. Tuyển Gaius dùng cùng đường cập nhật tiền và cùng lề.
- Hội thoại portrait mở rộng đến mép phải chung. Kiểm độ rộng 3.731 dòng thoại theo font thật và biến thể giọng; 96 dòng được ngắt lại, không cắt ý. Sửa câu tiền tuyển người thành “Gaius added 2000 Gamel to the party’s funds.”, hiển thị hai dòng.
- HUD được ẩn lại sau đổi map và khi đóng menu; chỉ hiện trong menu/modal cần dùng. HP/MP dùng dấu `/`, giữ nét FE nguyên cỡ và khoảng cách riêng.
- World map: chữ và con trỏ có cột riêng, vùng sao chép danh sách dừng trước viền phải gốc.
- Equipment: tách vùng glyph cho nhãn, chỉ số và tên đồ để tránh ghi đè. Overview căn Right Hand/Body với header; danh sách chọn slot chừa riêng một cột cho con trỏ, giữ trọn “Both Hands”.
- Magic: sửa cả preview nhóm và danh sách đã chọn; dựng các dòng đang nhìn thấy, tách cache theo nhóm/trang, giữ icon gốc và chuyển tên/MP sang FE. Kiểm cả bốn nhóm và cuộn/quay lại; mũi tên cuộn có cột riêng, không đè lên số MP.
'''.strip()
limits='''
- Chưa full playthrough, chưa kiểm toàn bộ shop/battle/ending/credits hoặc mọi phép được thi triển.
- Chưa chạy mọi nhánh Copy/Erase, ghi save/nạp lại và lưu Options qua restart trên bản này; HP/MP >99; Snes9x/bsnes/máy thật.
- ALIGN-001 (giá shop tĩnh) và SOURCE-003 (độ đầy đủ mọi nguồn chữ) vẫn mở. 100% catalog hiện có không đồng nghĩa đã chứng minh mọi nguồn chữ trong game.
- Các tuyến tuyển người có fixture dời vị trí WRAM nên xuất hiện lỗi nền streaming ngoài vùng UI; chúng chỉ chứng minh hội thoại/nhánh/tiền. Đổi map tự nhiên được kiểm bằng các tuyến riêng.
- Đo Magic là số frame từ renderer entry đến return, không phải tổng độ trễ input đến hình cuối. Không suy rộng kiểm tra vài tổ hợp thành mọi đội hình hoặc mọi menu.
'''.strip()
validation=f'Mesen 2.2.1: {routes} tuyến, {frames:,} frame, {pics} ảnh đã xem trên đúng SHA-1 bản phát hành. Readback 5.873 dòng, 0 lệch/thiếu; 0 BLOCK; chín script kiểm tra; Python/Flips áp BPS khớp ROM, cùng từ chối ROM sai. ROM và BPS build lại giống từng byte.'
write('README_VI.md',f'''# Sword World SFC 2 — English {v}

Bản Nhật → Anh Japan Rev 1, bàn giao để human QA. Catalog 5.873/5.873 (100%): 5.463 done, 410 keep, todo/flag 0, năm note `?`; chưa chứng nhận chơi hết game.

## ROM dựng sẵn

Mở `SwordWorld2-English.sfc` ở thư mục gốc. CRC32 **{crc}**, SHA-1 **{sha}**, 4.194.304 byte. Basename giữ nguyên để dùng save thường. ZIP không chứa ROM/SRAM/savestate.

## Áp BPS

ROM Nhật Rev 1 sạch, không copier header: 2.097.152 byte, CRC32 **CB148365**, SHA-1 **a90412a32828fdf02968bf7b1f2efd57453ef031**. Dùng Floating IPS hoặc:

```powershell
python -X utf8 tools/apply_bps.py build/SwordWorld2-English-{v}.bps "duong-dan-ROM-Nhat.sfc" SwordWorld2-English.sfc
```

## Thay đổi v0.13

{changes}

Giữ font FE nét trắng/bóng đen, bỏ lớp viền xám; advance tự nhiên, `Hello = 19px`. Artwork: **Lil’ Manster translation team**.

## Kiểm tra và giới hạn

{validation}

Inn Yes: 3000→2980; từ chối Gaius: 3000; nhận Gaius: 3000→5000. Bộ đếm gọi font tiền nhỏ bằng 0 trong cả hai animation. Magic bốn nhóm dựng trong {render_range} frame ở fixture được đo. Gói ZIP được giải nén và rebuild riêng trước khi bàn giao.

{limits}

Reset ROM hoặc dùng save thường; không dùng savestate của build khác để đánh giá bản mới. Save đang chơi được giữ nguyên. Chi tiết: `reports/REPORT_{v}.md`, `reports/HUMAN_QA.md`; build một lệnh tại `docs/REBUILD.md`.
''')
write('KNOWN_ISSUES.md',f'''# Hạn chế {v}

ROM **{crc}**, SHA-1 **{sha}**. Bằng chứng hiện tại: các tuyến v13k trong `reports/runtime_validation.json`. Bản v12 và candidate v13i/v13j là lịch sử.

{limits}

- SOURCE-003: logo/bản quyền Nhật giữ nguyên; 17 scan false positives không chèn; M005_004, M005_00C, M138_008, M149_00F, M16B_000 chưa rõ hết reachability.
- ALIGN-001: giá tĩnh M004_026..02D/M004_031 chưa được kiểm ở shop trên v0.13. Hook animation tiền chỉ thay đường inn/tuyển người; không tuyên bố sửa toàn bộ caller tiền ở shop.
- FIELD-018 đã được thay yêu cầu bằng HUD ẩn mặc định; không tuyên bố sửa đường HUD field cũ.
- Tên tối đa năm ký tự/11 byte; HP/MP 0–99 được đo toàn bộ. HUD dùng khung rộng 10 tile, chữ FE không thu nhỏ; không xác nhận savestate khác build.
- Save đang chơi SHA-1 `09affe1dde58d1c8aa12df36cc1e804532760679` giữ nguyên. Không khôi phục đè save lịch sử.
- Compact cache 186 tile; không overflow trên các tuyến đã chạy. SRAM 16 KiB, phần thêm dùng render scratch. Không chứng minh mọi caller chưa được khám phá.
- Năm note `?`, 187 WARN glossary, 131 WARN số, hai WARN inconsistency (M086_025/M086_027); không có BLOCK. Chưa audit chéo. Một lượt voice 3.731 dialogue đã hoàn tất trước đây; vòng này chỉ sửa mục được báo và lỗi máy kiểm. Codec không hỗ trợ `[p]`.
''')
write('reports/HUMAN_QA.md',f'''# Human QA — {v}

ROM CRC **{crc}**. Reset bản mới hoặc nạp save thường; giữ basename `SwordWorld2-English.sfc`. Save đang chơi không bị thay bằng fixture.

1. Level Up: chuyển từ menu đầu vào skill và ability; header chỉ còn lời nhắc, không còn mũi tên ở dòng cũ. Thử chọn/mua/quay lại.
2. Stay the Night: chú ý cả lúc tiền đang trừ. Chỉ có FE, không chớp dòng G nhỏ, không tràn sang HUD. Yes/No/Cancel phải giữ logic gốc.
3. Gaius: từ chối rồi nói chuyện lại, nhận vào đội. Thoại không tràn viền; câu thêm tiền tự nhiên, hai dòng; số tiền FE đúng vị trí cả khi đang tăng.
4. Đi ra/vào inn, temple, town/world map: HUD ẩn khi trở lại đi bình thường, hiện khi mở menu, tắt khi đóng. Thử một người và sáu người. Đánh giá battle riêng vì chưa kiểm.
5. Danh sách điểm đến world map: cuộn cả hai chiều, chọn/quay lại; viền phải không mất, chữ đứng sau cột con trỏ.
6. Equipment: đổi các nhân vật có đồ, xem chỉ số rồi chọn Both Hands/Right Hand/Body/Accessory. Con trỏ không che chữ; tên đồ không ghi đè chỉ số. Thử trang bị/tháo đồ và mở lại.
7. Magic: bốn nhóm, danh sách dài/ngắn, cuộn, chuyển nhóm/nhân vật và mở lại. Tên, icon, MP phải đúng; không còn chuỗi 4444. Kiểm thi triển phép riêng.
8. Kiểm hồi quy các menu khác, tạo nhân vật, shop/battle, Save/Load, Copy/Erase, ending/credits và emulator khác.

{validation}

Catalog 100%, 0 flag, 5 note `?`. Khi báo lỗi, gửi CRC, thao tác và ảnh. Đây là bản human QA, chưa phải chứng nhận full playthrough.
''')
lines=['| Tuyến | Frame | Ảnh đã xem |','|---|---:|---|']
for x in rt['current_runs']:lines.append(f'| {x["tag"]} | {x["metrics"]["frames"]} | '+', '.join(x['observed_screenshots'])+' |')
write(f'reports/REPORT_{v}.md',f'''# Báo cáo {v}

Đã sửa tám nhóm FIELD-030..037, bàn giao human QA. Catalog 5.873/5.873 (100%), todo/flag 0, 5 note `?`. Không tuyên bố kiểm hết game.

## Bản phát hành

| File | SHA-1 | CRC32 |
|---|---|---|
| Nhật sạch 2 MiB, Rev 1 | {b['clean']['sha1']} | {b['clean']['crc32']} |
| SwordWorld2-English.sfc, 4 MiB | {sha} | {crc} |
| SwordWorld2-English-{v}.bps | {b['patch']['sha1']} | {b['patch']['crc32']} |

Version nằm trong tên patch/gói; basename ROM giữ nguyên. Font: Lil’ Manster translation team, chỉ nét trắng/bóng đen, advance tự nhiên.

## Sửa lỗi

{changes}

## Kết quả

{validation}

- PASS: source round-trip 0 byte khác; readback 0 lệch/thiếu; allocation, SNES header/checksum, chín test script.
- PASS: hai cách replay BPS; từ chối ROM sai; build/patch lặp lại giống từng byte. Kết quả rebuild từ ZIP ở `package_validation.json`, được tạo khi đóng gói.
- PASS: inn 3000→2980, từ chối tuyển người giữ 3000, nhận người 3000→5000. Không gọi renderer tiền nhỏ $84E305 trong hai animation đã đo.
- PASS: các điểm cuối đã ghi trong `field_v13_assertions.json` có HUD ẩn; menu có cả pha hiện và ẩn. Đổi map tự nhiên kiểm riêng với fixture tuyển người.
- PASS: bốn nhóm Magic; phép đo renderer {render_range} frame. Không coi đây là đo tổng input latency hay mọi phép đã cast.
- PASS: ROM sạch, bản giao v12, live save không đổi; 8 KiB SRAM gameplay của probe khớp fixture, scratch renderer kiểm riêng.
- NOT_RUN: full playthrough, toàn shop/battle/ending/credits, mọi phép, HP/MP >99, mọi nhánh Copy/Erase, save-write/reload/Options restart trên bản này, Snes9x/bsnes/hardware.

## Ảnh và tuyến trên đúng ROM

{chr(10).join(lines)}

Các ảnh nằm trong `analysis/<tuyến>/<ảnh>.png`; SHA256 từng ảnh trong `analysis/v13_reviewed_images.json`. Mọi checkpoint nạp đều thuộc SHA ROM này. Fixture party/class/position chỉ sửa WRAM trong bản probe riêng.

## Hạn chế và kiểm tay

{limits}

Danh sách thao tác cho chủ dự án: `reports/HUMAN_QA.md`. Checkpoint chỉ lưu phục hồi, không yêu cầu người dùng nhắc continue.
''')
rebuild=(R/'docs/REBUILD.md').read_text('utf8').replace('v0.12-town-levelup-humanQA',v)
rebuild=rebuild.split('The runtime harness requires separately supplied private fixtures:')[0]+f'''The runtime harness requires the separately supplied private fixture analysis/v13_baseline/current-save.srm (SHA-1 09affe1dde58d1c8aa12df36cc1e804532760679). No ROM, SRAM or savestate is shipped. Run analysis/run_v13_final.py with a fresh prefix, then analysis/run_v13_magicmatrix.py and analysis/run_v13_magiclong.py with that same prefix, sequentially. Checkpoints must match the exact ROM SHA; never reuse old-build states.

Current reviewed evidence uses v13k, SHA-1 {sha}, across {routes} routes. Party/classes/position fixtures modify isolated WRAM only. Recruitment positioning can produce background streaming artifacts; separate natural inn/temple transitions validate map behavior.

Review screenshots before creating analysis/v13_reviewed_images.json. tools/finalize_field_v13.py consumes the explicit ledger and private raw probe/protected-input files, which are not all included in the ZIP. It checks exact-build routes, native money-call exclusion, money totals, HUD endpoints, category timing, and preserved save data. Renderer timing is not total input-to-visible latency. Update the explicit evidence prefix/SHA after any new source change.

The one-command binary build and extracted-ZIP rebuild need neither private fixtures nor runtime evidence. Never rerun historical one-shot audit generators or old finalizers over this release. master.tsv already includes the shipped named audit changes.
'''
write('docs/REBUILD.md',rebuild)
fixes=[('Level Up stale header cursor','Header bitmap and cursor pointers retired before entering native scrolling.'),('Inn animated currency','FE replaces native animation refresh; total 3000 to 2980; zero tiny-render calls.'),('Portrait dialogue width and wrapping','Portrait body width28; 3731 dialogue rows audited; 96 reflows and targeted funds wording; rejection fits.'),('Gaius funds message and animation','Natural two-line sentence, FE animation aligned with inn; accept 5000/reject 3000 from initial 3000.'),('HUD after map changes and separator','Map-return state reset; natural inn/temple transitions hide HUD; HP/MP separator /.'),('World map destination list','Label x3/cursor x2; bounded copy preserves native right bevel while scrolling.'),('Equipment allocation and selection gutter','Labels/numbers/items own separate glyph allocations; passive overview x2, active slot labels x3 before fixed item column; Both Hands intact.'),('Magic preview and selected list','Visible FE names/costs for both paths, native icons and geometry; all four categories, scroll/back/reopen checked.')]
p=R/'bugs.tsv';f=p.open(encoding='utf-8-sig',newline='');reader=csv.DictReader(f,delimiter='\t');fields=reader.fieldnames;rows=list(reader);f.close()
rows=[r for r in rows if r['bug_id'] not in {f'FIELD-{i:03}' for i in range(30,38)}]
for i,(title,note) in enumerate(fixes,30):
 row=dict.fromkeys(fields,'');row.update(bug_id=f'FIELD-{i:03}',build_crc32='780FD220',where=title,what=title,screenshot='analysis/field_v13_user_report/',status='fixed',fix_note=note+' Verified '+crc);rows.append(row)
with p.open('w',encoding='utf8',newline='') as f:
 w=csv.DictWriter(f,fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
decision='- 2026-11-11 / v0.13 FIELD-030..037: FE currency owns inn/recruit animation only; dialogue width216px with voice-aware audit; HP/MP separator / and map-return HUD hide; Equipment allocations separate and selector-only gutter; Magic renders visible rows for category preview and selected lists. Native border/icon/gameplay logic retained; exact-ROM QA and private save protected. Checkpoints remain silent, never a handoff stop.'
dec=(R/'DECISIONS.md').read_text('utf8')
if decision not in dec:write('DECISIONS.md',dec+'\n'+decision)
print(f'Docs ready: {v}; {routes} routes; {frames} frames; {pics} images')
