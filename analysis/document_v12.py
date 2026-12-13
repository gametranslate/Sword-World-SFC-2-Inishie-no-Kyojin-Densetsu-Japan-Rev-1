"""Write the human-QA handoff only after the exact-build runtime gate."""
from pathlib import Path
import csv,io,json
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text('utf8'))
def write(p,s):(R/p).write_text(s.strip()+'\n','utf8')
b=read('build/binary_validation.json');r=read('reports/runtime_validation.json')
a=read('reports/town_v12_assertions.json');perf=read('reports/town_v12_performance.json')
V=b['version'];SHA=b['output']['sha1'];CRC=b['output']['crc32']
assert V=='v0.12-town-levelup-humanQA'
assert SHA==r['release_sha1']==a['release_sha1']==perf['release_sha1']
assert a['status']==perf['status']=='PASS'
frames=sum(x['metrics']['frames'] for x in r['current_runs'])
images=sum(len(x['observed_screenshots']) for x in r['current_runs'])
summary=f"Mesen 2.2.1: {len(r['current_runs'])} tuyến, {frames:,} frame, {images} ảnh đã xem trên đúng SHA-1 bản phát hành."
changes='''
- Status dùng **Bonus Dmg**, **Dmg Reduc.**, icon resistance nhỏ hơn cùng **P. Resist / M. Resist**; cột số dịch phải, giữ khoảng cách với mũi tên trang. Sửa vùng dựng nhãn để chữ cuối không bị cột số xóa mất.
- Mono/Stereo căn cùng lề Sound. Help xếp Races/Attributes ở dòng đầu, Skills bên dưới. Menu nhà trọ xếp Talk/Level Up ở dòng đầu, Stay the Night bên dưới; cả hai khung cao bằng HUD cạnh bên.
- HUD dùng FE đủ cỡ, phân tách HP/MP bằng dấu `|`, khoảng trắng thích ứng để giữ khung nhỏ và không tràn. Khi đi/dừng bình thường trong town/field, **ẩn HUD**; mở menu mới hiện. Đã kiểm cả đội sáu người bằng fixture riêng; battle chưa kiểm.
- Giá nhà trọ, G, Yes/No dùng FE đủ cỡ và đúng vùng khung. Hook xác nhận dùng chung cũng áp dụng cho tuyển người; chưa chạy riêng cuộc gặp Gaius.
- Level Up: FE đủ cỡ cho tên skill/ability, level, giá và XP; khung dưới thẳng với header; vùng xóa chữ dừng trước viền phải; cột con trỏ dùng nền kín, giữ viền trên/dưới khi chọn hoặc mua. Hộp xác nhận dùng vùng nét chữ riêng và viền gốc; ẩn bảng bên dưới trong lúc hỏi, dựng lại đúng sau Yes/No/Cancel. Lời nhắc căn x3 cùng lề bảng. Chỉ dựng lại trang khi cần, giữ nguyên logic điều kiện, giá mua và trừ XP của game.
- Giữ nét trắng/bóng đen, bỏ viền xám; advance ASCII gốc, `Hello = 19px`. Artwork: **Lil’ Manster translation team**.
'''
limits='''
- Chưa full playthrough, shop, battle, ending/credits; chưa kiểm cuộc gặp tuyển Gaius cụ thể.
- Chưa chạy mọi nhánh Copy/Erase, ghi save/nạp lại, lưu Options qua restart; HP/MP >99; các emulator khác và máy thật.
- ALIGN-001 (giá shop tĩnh), SOURCE-003 (độ đầy đủ mọi nguồn chữ) vẫn mở. Catalog hiện có đã hoàn tất nhưng không đồng nghĩa đã chứng minh toàn game.
- FIELD-018, lỗi viền HUD sáu người khi đi ngoài field, được **thay thế yêu cầu** bởi chế độ ẩn HUD mặc định; không tuyên bố đã sửa đường hiển thị HUD cũ.
'''
write('README_VI.md',f'''
# Sword World SFC 2 — English {V}

Bản Nhật → Anh Japan Rev 1, bàn giao để human QA. Catalog 5.873/5.873 (100%): 5.463 done, 410 keep, todo/flag 0, sáu note `?`; chưa xác nhận toàn game.

## ROM dựng sẵn

Mở `SwordWorld2-English.sfc` ở thư mục gốc dự án. CRC32 **{CRC}**, SHA-1 **{SHA}**, 4.194.304 byte. Giữ basename để dùng save thường. ROM giao riêng; ZIP không chứa ROM/SRAM/savestate.

## Áp BPS

ROM Nhật sạch không copier header: 2.097.152 byte, CRC32 **CB148365**, SHA-1 **a90412a32828fdf02968bf7b1f2efd57453ef031**. Dùng Floating IPS hoặc:

```powershell
python -X utf8 tools/apply_bps.py build/SwordWorld2-English-{V}.bps "duong-dan-ROM-Nhat.sfc" SwordWorld2-English.sfc
```

## Thay đổi v0.12

{changes}

## Kiểm tra

{summary} Readback 5.873 dòng, 0 lệch/thiếu; 0 BLOCK; chín script kiểm tra; áp BPS bằng Python và Flips, từ chối ROM sai, build ROM/BPS lại giống từng byte. Gói ZIP chỉ xuất sau khi giải nén và rebuild riêng thành công.

Level Up đo nội bộ từ renderer entry đến return: skill 84→5 frame, ability 46→4 frame. Đây không phải số đo tổng độ trễ từ input đến ảnh cuối. Mua Fighter 3→4 trừ 3.000 XP, Dexterity 15→16 trừ 3.000 XP; No/Cancel và thiếu XP không đổi chỉ số. Stay Yes trừ 20G; No/Cancel không trừ tiền.

{limits}

Mở bằng reset hoặc save thường; không dùng savestate khác build để kiểm bản mới. Live save được giữ nguyên. Chi tiết: `reports/REPORT_{V}.md`, `reports/HUMAN_QA.md`; build một lệnh tại `docs/REBUILD.md`.
''')
write(f'reports/REPORT_{V}.md',f'''
# Báo cáo {V}

Bản sửa FIELD-023…029 để tiếp tục human QA. Catalog 5.873/5.873 (100%): 5.463 done, 410 keep, todo/flag 0, sáu note `?`; 187 WARN glossary và 131 WARN số. Chưa xác nhận đủ mọi nguồn chữ hoặc đã chơi hết game.

| Tệp | Byte | CRC32 | SHA-1 |
|---|---:|---|---|
| ROM Nhật Rev 1 sạch | {b['clean']['size']} | {b['clean']['crc32']} | {b['clean']['sha1']} |
| ROM Anh v0.12 | {b['output']['size']} | {CRC} | {SHA} |
| BPS v0.12 | {b['patch']['size']} | {b['patch']['crc32']} | {b['patch']['sha1']} |

## Thay đổi

{changes}

## Binary và build

| Kiểm tra | Kết quả |
|---|---|
| Catalog / readback | PASS: 0 BLOCK, 5.873 dòng, 0 lệch/thiếu |
| Round-trip chưa dịch | PASS: ROM nguồn giống từng byte |
| Allocation, font, cột số, header/checksum | PASS: chín script; gồm 10.000 cặp HP/MP 0–99 và phép tính mua/XP gốc không đổi |
| BPS replay | PASS bằng Python và Flips; cùng ROM build; cả hai từ chối đầu vào sai |
| Fresh rebuild trong workspace | PASS: ROM/BPS giống từng byte |
| Rebuild từ ZIP | Bằng chứng độc lập tại package_validation.json/package_rebuild.log; công cụ chỉ xuất ZIP chính thức khi PASS |

Replay và rebuild là hai kiểm tra độc lập. Basename giữ `SwordWorld2-English.sfc`; version ghi ở tên patch và tài liệu. ZIP không chứa ROM, SRAM, state hoặc raw memory dump.

## Runtime trên đúng ROM v0.12

{summary} Chỉ các tuyến `v12m` là bằng chứng của ROM ở trên. Ảnh/hash nằm trong `reports/runtime_validation.json`; assertions ở `reports/town_v12_assertions.json`. Exit code/overflow không được thay cho xem ảnh.

| Tuyến | Phạm vi |
|---|---|
| field, innwalk, level | Boot từ save riêng, field ẩn HUD, menu nhà trọ hai cột, Level Up hai trang, quay lại trang skill |
| status | Hai trang Status, đầy đủ nhãn resistance và cột số, đóng về field |
| help, helpother, sound | Help hai cột và dispatch Races/Skills/Attributes, icon trong mô tả, Sound/Mono/Stereo |
| stayyes, stayno, staycancel | FE tiền/giá/Yes/No; Yes 3000→2980G, No/Cancel giữ 3000G |
| purchase, skillno, abilitycancel, levelbuy | Fighter3→4 và Dex15→16 với XP20000→17000→14000; skill No/ability Cancel giữ nguyên; XP0 không mua được |
| partybase, partymenu, walk | Fixture sáu người, tên và HP/MP rộng; show ở menu/hide khi trở về field; 651 frame di chuyển đúng hidden phase, commit trong VBlank |
| examinecancel, magic, equipment, save | Hủy Examine, Magic rỗng, Equipment, Save Yes/No; kiểm hồi quy khung/con trỏ/font |
| boot, dice, skillbase, creation_skills | Boot/name/Start→END, hai lượt/20 lần xúc xắc, nền/palette; tăng giảm skill và cột số |

Fixture XP và sáu người chỉ đổi WRAM của probe. Không ghi đè save đang chơi. No/Cancel kiểm bằng trạng thái XP/chỉ số thực; không chỉ dựa ảnh.

## Hiệu năng

Đo renderer entry→return của Level Up trên baseline v0.11 và v0.12: skill **84→5 frame**, ability **46→4 frame**; lần quay lại skill vẫn 5 frame. Trang không đổi không dựng lại liên tục. Chi tiết master-clock và phạm vi: `reports/town_v12_performance.json`. Không gọi đây là tổng độ trễ input→visible, không dùng FPS fast-forward để kết luận.

## Dữ liệu và hạn chế

ROM sạch, root patch v0.11, fixture và live save SHA-1 `eb6072b8449b6b767e52317f5f81e85ad76dfb51` giữ nguyên. Root ROM v0.11 có bản sao trước khi giao. Bằng chứng giao root/build/replay nằm tại `reports/delivery_validation_v0.12.json` trong workspace sau bước đóng gói.

{limits}

Snes9x/bsnes/hardware, audit chéo và khám phá toàn bộ nguồn chữ: NOT_RUN. Dùng reset/save thường; hướng dẫn kiểm tay tại `reports/HUMAN_QA.md`.
''')
write('reports/HUMAN_QA.md',f'''
# Human QA — {V}

ROM CRC **{CRC}**. Reset ROM mới hoặc nạp save thường, giữ basename `SwordWorld2-English.sfc`. Save đang chơi không bị thay thế bằng fixture.

1. Đi/dừng trong town với một người và đội sáu người: HUD phải ẩn. Mở menu phải hiện; đóng menu phải ẩn lại, không còn mũi tên rời trên map. Kiểm battle riêng vì chưa tự động xác nhận.
2. Status: Bonus Dmg, Dmg Reduc., icon nhỏ + P. Resist/M. Resist đủ chữ; cột số không dính nhãn/mũi tên. Thử đổi nhân vật, hai trang.
3. System → Help: Races/Attributes dòng đầu, Skills dòng dưới, điều hướng đúng mục. Khung cao bằng HUD. Display/Sound: Mono/Stereo cùng lề Sound.
4. Nhà trọ: Talk/Level Up dòng đầu, Stay the Night dòng dưới. Stay: tiền và giá dùng FE, cùng lề prompt; Yes trừ đúng giá, No/Cancel không trừ.
5. Level Up: thử hai trang, mua skill/ability, thiếu XP, No/Cancel; XP và giá cập nhật đúng ngay sau mua; cột trước tên skill/ability không lộ nền map, viền khung còn nguyên. Chuyển trang/mở lại để cảm nhận phản hồi; không còn khựng kéo dài khi dựng trang.
6. Tuyển Gaius: kiểm Yes/No FE và nhánh lựa chọn. Hook dùng chung đã sửa nhưng cuộc gặp cụ thể chưa chạy tự động.
7. Kiểm hồi quy tạo nhân vật/xúc xắc/tăng giảm skill, Examine, Magic, Equipment, Save; tiếp tục shop/battle, Save/Load, Copy/Erase, ending/credits và emulator khác.

Catalog 100%, 0 flag, 6 note `?`; 187 WARN glossary và 131 WARN số. Gửi CRC, thao tác và ảnh khi báo lỗi. Đây là bản human QA, chưa phải chứng nhận chơi hết game.
''')
write('KNOWN_ISSUES.md',f'''
# Hạn chế {V}

ROM **{CRC}**, SHA-1 **{SHA}**. Chỉ các tuyến v12m trong runtime_validation.json là bằng chứng hiện tại. v12base_level chỉ dùng đối chiếu timing nội bộ với v0.11.

{limits}

- **SOURCE-003:** logo/bản quyền Nhật giữ nguyên; 17 scan false positives không chèn; M005_004, M005_00C, M138_008, M149_00F, M16B_000 chưa rõ hết reachability.
- **ALIGN-001:** giá tĩnh M004_026..02D/M004_031 chưa kiểm tại shop trên v0.12.
- **Status/Options/Equipment:** kiểm các nhánh được ghi trong báo cáo, không suy rộng mọi tổ hợp hoặc toàn ma trận sáu nhân vật × hai trang. Các kiểm toàn dải Options của v0.11 là lịch sử, không tính lại thành kết quả v0.12.
- **HUD/save:** tên tối đa năm ký tự/11 byte; HP/MP 0–99 được đo toàn bộ, trên 99 chưa kiểm. Space co giãn 0–2px ở HUD để giữ nét FE và khung nhỏ. Không xác nhận savestate khác build.
- **Live save:** SHA-1 `eb6072b8449b6b767e52317f5f81e85ad76dfb51` giữ nguyên. Không khôi phục đè save cũ.
- **Bộ nhớ/font:** compact cache 186 tile; không overflow trên các tuyến đã chạy, chưa chứng minh mọi caller. SRAM 16 KiB, phần thêm dùng render scratch. FE trắng/bóng đen, advance ASCII gốc.
- **Ngôn ngữ:** sáu note `?`, 187 WARN glossary, 131 WARN số; chưa audit chéo. Một lượt voice 3.731 dialogue hoàn tất trước đây. Codec không hỗ trợ `[p]`; dùng `[n]` và control gốc đã xác minh.
- **Nền tảng:** Mesen 2.2.1 kiểm giới hạn; Snes9x/bsnes/máy thật NOT_RUN.
''')
p=R/'docs/REBUILD.md';s=p.read_text('utf8').replace('v0.11-options-latency-humanQA',V)
start=s.index('The runtime harness requires')
s=s[:start]+f'''The runtime harness requires separately supplied private fixtures: analysis/v12_baseline/current-save.srm (SHA-1 eb6072b8449b6b767e52317f5f81e85ad76dfb51) and analysis/creation_v03_user_report/user-save.srm (SHA-1 314c99ea7f6420f532249564d424c903f81eaba8). No ROMs, SRAM or states are shipped. Run analysis/run_v12_final.py with a fresh prefix, sequentially. Checkpoints must be from that exact ROM SHA; never reuse earlier-build states.

Current reviewed evidence uses v12m, SHA-1 {SHA}, across {len(r['current_runs'])} routes. XP and six-member fixtures affect isolated WRAM only. v12base_level is the v0.11 renderer timing baseline, not current-ROM validation.

Review screenshots before creating analysis/v12_reviewed_images.json. tools/finalize_town_v12.py consumes the explicit image/hash ledger and private raw probe/protected-input files, which are not in the ZIP. It checks exact-build routes, numeric/dice checks, purchase/negative branches, inn money, hidden-field movement and VBlank commits. Timing is internal renderer entry-to-return, not input-to-visible latency.

The one-command binary build and extracted-ZIP rebuild need neither private fixtures nor runtime evidence. Never rerun historical one-shot implementation scripts or old finalizers against this release. Named audit edits are shipped for traceability; master.tsv already includes them.
'''
write('docs/REBUILD.md',s)
rows=list(csv.DictReader((R/'bugs.tsv').open(encoding='utf8'),delimiter='\t'));fields=list(rows[0])
for x in rows:
 if x['bug_id']=='FIELD-018':
  x['status']='superseded';x['fix_note']='User now requires hidden HUD during ordinary town/field movement (FIELD-029). Old visible-field bevel path is not claimed repaired.'
updates=[
 ('023','Status labels, icons and columns','Full Bonus Dmg / Dmg Reduc.; smaller resistance icons + P. Resist / M. Resist; final t preserved by initial label-render spacing; right values inset before arrow.'),
 ('024','Mono/Stereo alignment','Both options share Sound label origin; native stereo setting unchanged.'),
 ('025','Help and inn compact menus','Native height6 panels; two-column layout and original action dispatch verified for all three entries.'),
 ('026','HUD HP/MP separation','Full FE, | separator and adaptive spaces; all 10,000 pairs 0..99 fit; widest six-member fixture reviewed.'),
 ('027','Inn price and shared confirmations','Full FE G/price/Yes/No; inn Yes/No/Cancel money checks pass. Shared recruitment hook changed; specific Gaius encounter NOT_RUN.'),
 ('028','Level Up rendering and entry stall','Full FE two pages and aligned panel; opaque cursor gutter preserves top/bottom bevel; cached redraw. Skill84→5 / ability46→4 renderer frames; purchase and No/Cancel/insufficient XP invariants verified.'),
 ('029','Hide ordinary field/town party HUD','Hidden phase during normal walking/idle; menu show and return hide reviewed with one/six members. Battle NOT_RUN.'),
]
assert not any(x['bug_id'].startswith('FIELD-') and x['bug_id'][6:] in {u[0] for u in updates} for x in rows),'Already documented; do not duplicate'
for num,where,note in updates:
 x={k:'' for k in fields};x.update(bug_id='FIELD-'+num,build_crc32='0125C9B2',where=where,what=where,screenshot='analysis/field_v12_user_report/',status='fixed',fix_note=note+' Verified '+CRC);rows.append(x)
with (R/'bugs.tsv').open('w',encoding='utf8',newline='') as f:
 w=csv.DictWriter(f,fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
with (R/'DECISIONS.md').open('a',encoding='utf8') as f:
 f.write('\n- 2026-11-11 / v0.12 FIELD-023..029: giữ FE trắng/bóng đen, advance ASCII; icon resistance 9px, nhãn đầy đủ, word gap Status 2px tại prerender 82C036. HUD HP/MP phân tách | trong khung cũ và ẩn khi đi field; FIELD-018 superseded, battle chưa kiểm. Help/inn hai cột, Sound thẳng lề. Level Up chỉ dựng trang khi đổi/mua, giữ nguyên native XP/cost logic; c09 chỉ xóa cột con trỏ trong lòng khung bằng tile 2120, không dùng tile trong suốt 0100; timing nội bộ tách khỏi visible latency.\n')
print(summary)
