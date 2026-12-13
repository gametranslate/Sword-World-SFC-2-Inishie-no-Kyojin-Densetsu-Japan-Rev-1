"""Publish only observed, exact-build evidence for the cross-audit fixes."""
from pathlib import Path
import sys,json,hashlib,collections
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'tools'))
import lean
from release import VERSION
assert VERSION=='v0.21-cross-audit-humanQA'
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
v=read('build/binary_validation.json');sha=v['output']['sha1']
original=read('analysis/v21_runs.json')
assert len(original)==20
runs=[r for r in original if r['tag']!='v21a_battle']
for tag in ['v21b_field','v21b_nativecombat']:
 runs.append(dict(tag=tag,record=None,run=read(f'analysis/{tag}/run.json'),metrics=read(f'analysis/{tag}/metrics.json')))
selection=read('analysis/v21_reviewed_images.json')
evidence=set();ledger={}
for r in runs:
 tag=r['tag'];meta=r['run'];metrics=r['metrics'];folder='analysis/'+tag
 assert meta['sha1']==sha and meta['exit_code']==0 and metrics['initialized'] and metrics['frames']==meta['frames_requested'] and metrics['overflow']==0
 assert tag in selection and selection[tag],tag
 ledger[tag]={}
 for rel in selection[tag]:
  assert rel.startswith(folder+'/')
  ledger[tag][rel]=hashlib.sha256((R/rel).read_bytes()).hexdigest();evidence.add(rel)
 for name in ['run.json','metrics.json','log.txt','probe.lua','reader_calls.tsv','battle.tsv','controller_phases.tsv']:
  if (R/folder/name).exists():evidence.add(folder+'/'+name)
 for suffix in ['_schedule.json','_controller.lua']:
  p='analysis/'+tag+suffix
  if (R/p).exists():evidence.add(p)
evidence.update(['analysis/v21_reviewed_images.json','analysis/v21_runs.json','analysis/run_v21_checks.py','analysis/run_v21_battle.py'])
evidence.update(['analysis/run_v09_ui.py','analysis/run_v19_boot.py','analysis/run_v19_nativecombat.py','analysis/v11f_field_controller.lua','analysis/v15_observer.lua','analysis/v16_economy.lua','analysis/v20a_field_controller.lua','analysis/v20a_nativecombat_controller.lua','analysis/report_v21.py'])
summary=dict(routes=len(runs),frames=sum(r['metrics']['frames'] for r in runs),reviewed_images=sum(map(len,selection.values())),max_compact_tiles=max(r['metrics']['max_compact_tiles'] for r in runs),capacity=186,overflow=0)
events=(R/'analysis/v21b_nativecombat/battle.tsv').read_text()
for a in ['8FC5BD','8FC779','8FC725']:assert a in events
start=min(int(line.split('\t')[0]) for line in events.splitlines() if line.split('\t')[1]=='8F8000')
frames=[line.split('\t') for line in (R/'analysis/v21b_nativecombat/frames.tsv').read_text().splitlines() if int(line.split('\t')[0])>=start]
assert len(frames)>6000 and all(x[5]=='0' and x[6]=='0' and x[12]=='0001' for x in frames)
before=(R/'analysis/v21b_field/wram.bin').read_bytes();after=(R/'analysis/v21b_nativecombat/wram.bin').read_bytes()
# Party HP and MP occupy adjacent one-byte fields at +0x10 and +0x11.
hp_before=before[0x715];hp_after=after[0x715]
# Damage magnitude is RNG-dependent, not a text-patch invariant. Require a
# real reduction and report the value observed in this exact-build run.
assert hp_before==24 and 0<=hp_after<hp_before
proof=dict(status='PASS',release_sha1=sha,native_battle_hud_visible_frames=len(frames),hp_change=[hp_before,hp_after],native_attack_damage_dodge_paths=True,comparison_note='v20 ended at HP17; v21 is independently observed. Exact RNG damage is not a cross-build requirement.')
(R/'reports/v21_assertions.json').write_text(json.dumps(proof,indent=2),encoding='utf8')
evidence.update(['reports/v21_assertions.json','analysis/v21b_nativecombat/frames.tsv'])
limits='''- Chưa full playthrough, mọi story branch, ending/credits, emulator khác hoặc máy thật; chưa chứng minh phát hiện hết mọi nguồn chữ trong ROM.
- Các 18 trường hợp text render từ 12 record đã sửa (hai record x bốn giọng) là History fixture trên RAM/SRAM riêng, lấy text giải mã từ ROM build. Không phải native story selector, không phải đường dùng vật phẩm hoặc gọi tên quái tự nhiên. Tên hai nhãn được kiểm pixel và renderer, chưa chạy mọi caller menu/battle.
- Battle v21b dùng fixture của engine trong save hầm ngục, đi qua command/attack/dodge/damage; không phải full battle coverage. Lượt v21a_battle dùng sai save quán trọ không tới các nhánh này và bị loại khỏi PASS.
- Human female Background chưa tái hiện; ma trận race/sex, HP/MP >99 runtime, mọi Copy/Erase/Options persistence chưa chạy lại. ALIGN-001/SOURCE-003 còn mở. Các kiểm v20 không được tính thành runtime PASS cho v21.
- Bốn REVIEW từ audit: Roujin và ba placeholder M138_008/M149_00F/M16B_000. Linked Stones còn cần đối chiếu landmark; M006_00B giữ nghi vấn lỗi chữ của JP. Lean đếm 4 note bắt đầu ?, tổng 5 note có dấu ?; không tự xóa bằng KEEP.
- Logo/bản quyền Nhật giữ nguyên. Không có BLOCK chữ Nhật trong các bản Anh active, không coi đó là bằng chứng toàn ROM sạch chữ Nhật. WARN: glossary 186, số 131, consistency 6.
'''
runtime=dict(release_sha1=sha,release_crc32=v['output']['crc32'],stage='human QA candidate',emulator='Mesen 2.2.1',current_runs=runs,evidence_files=sorted(evidence),summary=summary,not_run=limits.splitlines(),scope='Cross-audit proposal verification and targeted exact-ROM tests, not a new full semantic audit.',excluded_runs=[dict(tag='v21a_battle',reason='Wrong starting save (tavern); no attack/dodge/damage events, not counted as PASS')],reviewed_image_hashes=ledger)
(R/'reports/runtime_validation.json').write_text(json.dumps(runtime,ensure_ascii=False,indent=2),encoding='utf8')
brief=f"{summary['routes']} tuyến, {summary['frames']:,} frame, {summary['reviewed_images']} ảnh đã xem; overflow 0, cache tối đa {summary['max_compact_tiles']}/186."
identity='| File | Bytes | CRC32 | SHA-1 |\n|---|---:|---|---|\n'+''.join(f"| {k} | {v[k]['size']} | {v[k]['crc32']} | {v[k]['sha1']} |\n" for k in ['clean','output','patch'])
report=f'''# Báo cáo {VERSION}

Đối chiếu hai gói audit v20; xác nhận và áp 12 dòng sửa, cập nhật 2 thuật ngữ. Codex đọc 13 đề xuất, 2 KEEP và 3 dòng phụ thuộc; không đọc lại toàn bộ corpus. Chi tiết và nguồn: AUDIT_v21.md. Không tính done tự sinh trong gói Gemini là audit độc lập.

{identity}
Catalog 5.881/5.881 (100%); done 5.471, keep 410, todo/flag 0; 0 BLOCK. 4 REVIEW còn mở. UI không đổi mã trong phiên này.

## PASS

- 12 en_old khớp, không sửa ngoài danh sách; annotation có bằng chứng giữ nguyên. Hai glossary đổi theo JP/nguồn từ điển; source columns không đổi.
- Readback 5.881 dòng từ ROM: 0 lệch, 0 thiếu. Round-trip 5.864 source records: 0 byte lệch.
- 11 static scripts: voice/control/font/wrap/bounds/HP-MP/layout/history/presentation. Các text sửa tối đa 213/216px, nhãn 67/112px. Sửa đề xuất canyon tràn 221px thành câu rộng tối đa 171px.
- Checksum/header/allocation hợp lệ; replay Python + Flips khớp build; cả hai từ chối ROM sai; rebuild ROM/BPS giống byte.
- {brief} Battle có {len(frames)} frame HUD hiện, HP {hp_before}→{hp_after}; command/attack/dodge/damage đều có trace. Xem phạm vi fixture dưới đây.
- Extracted-ZIP rebuild và cài root/build/BPS replay: bằng chứng được tạo sau đóng gói tại package_validation.json và delivery_validation_v0.21.json; chỉ bàn giao sau khi đạt.

## NOT_RUN và giới hạn

{limits}'''
(R/f'reports/REPORT_{VERSION}.md').write_text(report,encoding='utf8')
(R/'KNOWN_ISSUES.md').write_text('# Hạn chế '+VERSION+'\n\n'+limits,encoding='utf8')
(R/'README_VI.md').write_text(f'''# Sword World SFC 2 — English {VERSION}

Sửa 12 dòng sau đối chiếu audit chéo; cập nhật French Marigold, Bugbeard, canyon và Palmar the Freeman. Giữ UI và basename ROM. Xem reports/AUDIT_v21.md cho phạm vi thật và bốn REVIEW chưa giải quyết.

Mở `SwordWorld2-English.sfc` tại gốc dự án. CRC32 **{v['output']['crc32']}**, SHA-1 **{sha}**. Reset/mở lại ROM mới; dùng save thường, không nạp savestate cũ. ROM giao riêng; ZIP không chứa ROM/SRAM/state/dump.

ROM sạch Japan Rev1: 2 MiB; CRC32 CB148365; SHA-1 a90412a32828fdf02968bf7b1f2efd57453ef031.

```powershell
python -X utf8 tools/apply_bps.py build/SwordWorld2-English-{VERSION}.bps "ROM-Nhat.sfc" SwordWorld2-English.sfc
```

{brief} Readback 0 lệch/thiếu; 0 BLOCK; 11 static scripts; replay/rebuild khớp. Chưa full playthrough. Hướng dẫn tái build: docs/REBUILD.md. Artwork font: Lil' Manster translation team.
''',encoding='utf8')
(R/'reports/HUMAN_QA.md').write_text('''# Kiểm tay v21

Mở/reset ROM mới; giữ save thường, không dùng savestate v20. Các mục dưới đây chưa được xác nhận bằng full normal gameplay.

- Xem French Marigold ở inventory, nhặt cây và cảnh hỏi về các cây độc; kiểm đúng tên và bố cục.
- Gặp Bugbeard: kiểm tên ở mọi cửa sổ target/battle.
- Thử từ chối công việc đầu game với bốn giọng; c16 phải là lời cảnh báo khẳng định về danh tiếng.
- Đối chiếu lời ca canyon, hướng tây và nhãn Sunset Canyon; đối thoại Palmar/Parmia đúng danh hiệu.
- Trong trận, theo dõi HP/MP xuyên command, attack, dodge, damage và phép; báo kèm save thường và bước tái hiện nếu mất HUD.
- Xác định Roujin là tên riêng hay nhãn Old Man bằng cảnh sử dụng; không đổi chỉ dựa vào katakana.
- M138_008: cứu vài con cừu rồi nói Abby; M149_00F: giao hàng cho Muzzle; M16B_000: đặt cược đấu trường. Kiểm xem placeholder nguồn có hiện hoặc được thay bằng dữ liệu runtime.
- Human female Background, ALIGN-001/SOURCE-003 và các giới hạn khác vẫn ở KNOWN_ISSUES.md.
''',encoding='utf8')
print(json.dumps(summary))
