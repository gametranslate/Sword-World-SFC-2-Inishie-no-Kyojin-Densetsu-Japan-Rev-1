"""Package only exact-build, explicitly reviewed v19 runtime evidence."""
from pathlib import Path
import csv,hashlib,json,re,sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
from release import VERSION
def read(p):return json.loads((R/p).read_text('utf8'))
def write(p,d):(R/p).write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
v=read('build/binary_validation.json');sha=v['output']['sha1']
assert VERSION=='v0.19-battle-target-ui-humanQA'
assert hashlib.sha1((R/'build/SwordWorld2-English.sfc').read_bytes()).hexdigest()==sha
tags=['v19g_'+s for s in 'field temple holywater petrify command attack damage dodge target armsdetail shielddetail armordetail historystress savefixture reload64'.split()]+['v19gspell_'+s for s in 'field enhance holyweapon'.split()]+['v19g_nativecombat','v19g_hudpersistence','v19g_nativewalk']
ledger=read('reports/v19_reviewed_images.json');runs=[];evidence=set()
for tag in tags:
 folder='analysis/'+tag;r=read(folder+'/run.json');m=read(folder+'/metrics.json')
 assert r['sha1']==sha and r['exit_code']==0,tag
 assert m['initialized'] and m['frames']==r['frames_requested'] and m['overflow']==0,tag
 log=(R/folder/'log.txt').read_text(errors='replace')
 assert not any(s in log for s in ['stack traceback','Script error','Lua error','assertion failed'])
 assert ledger.get(tag),'Missing visual review: '+tag
 for rel,digest in ledger[tag].items():
  assert hashlib.sha256((R/rel).read_bytes()).hexdigest()==digest
  evidence.add(rel)
 for name in ['run.json','metrics.json','probe.lua','fixture.txt','target_calls.json','hud_assertions.json','battle.tsv','assertions.json','persistence.json','stress.tsv','economy.tsv']:
  if (R/folder/name).is_file():evidence.add(folder+'/'+name)
 runs.append(dict(tag=tag,**r,metrics=m,observed_screenshots=list(ledger[tag])))
# These assertions check actual data, not a completed harness alone.
for tag in ['v19gspell_enhance','v19gspell_holyweapon']:
 assert read(f'analysis/{tag}/target_calls.json')['target_calls']>0
h=read('analysis/v19g_historystress/assertions.json')
assert h['status']=='PASS' and h['sha1']==sha and h['retained']==30 and h['commits']==33
base=(R/'analysis/v19_baseline/live.srm').read_bytes()
assert (R/'analysis/v19g_field/sram.bin').read_bytes()[:8192]==base[:8192]
for tag in ['v19g_savefixture','v19g_reload64']:
 w=(R/f'analysis/{tag}/wram.bin').read_bytes()
 assert int.from_bytes(w[0x7A1:0x7A4],'little')==7654
 assert w[0x1B95:0x1B97]==bytes.fromhex('2A01')
p=read('analysis/v19g_reload64/persistence.json');assert p['status']=='PASS' and p['sha1']==sha and p['persisted_bytes']==65536
# The Holy Water cancellation must leave real gameplay economy untouched.
before=(R/'analysis/v19g_field/wram.bin').read_bytes();after=(R/'analysis/v19g_holywater/wram.bin').read_bytes()
assert before[0x7A1:0x7A4]==after[0x7A1:0x7A4]
assert before[0x1B4D:0x1B83]==after[0x1B4D:0x1B83]
hud=read('analysis/v19g_hudpersistence/hud_assertions.json')
assert hud['status']=='PASS' and hud['helper_preservation_checks']>100 and hud['publications']>100
battle=[line.split('\t') for line in (R/'analysis/v19g_nativecombat/battle.tsv').read_text().splitlines()]
assert all(any(x[1]==a for x in battle) for a in ['8FC5BD','8FC779','8FC725'])
entered=min(int(x[0]) for x in battle if x[1]=='8F8000')
visible=[line.split('\t') for line in (R/'analysis/v19g_nativecombat/frames.tsv').read_text().splitlines() if line and int(line.split('\t')[0])>=entered]
assert len(visible)>6000 and all(x[5]=='0' and x[6]=='0' and x[12]=='0001' for x in visible)
combat=(R/'analysis/v19g_nativecombat/wram.bin').read_bytes()
assert before[0x715]==24 and combat[0x715]==13,'Native damage must change real HP'
evidence.add('analysis/v19g_nativecombat/frames.tsv')
walk=(R/'analysis/v19g_nativewalk/wram.bin').read_bytes()
assert before[0x6D7:0x6DB]==bytes.fromhex('a000d000') and walk[0x6D7:0x6DB]==bytes.fromhex('b000d000')
walkframes=[line.split('\t') for line in (R/'analysis/v19g_nativewalk/frames.tsv').read_text().splitlines() if line and int(line.split('\t')[0])>=463]
assert len(walkframes)>1000 and all(x[5]=='0' and x[6]=='0' and x[12]=='0001' for x in walkframes)
evidence.add('analysis/v19g_nativewalk/frames.tsv')
proof=dict(status='PASS',rom_sha1=sha,battle_hud=hud,native_battle_visible_frames=len(visible),native_movement_visible_frames=len(walkframes),native_movement_pixels=16,native_damage_hp=[24,13],native_spell_targets=True,history=h,save_reload_64k=p,holywater_cancel_unchanged=True,gameplay_sram_preserved=True,visual_evidence='reports/v19_reviewed_images.json')
write('reports/v19_assertions.json',proof)
evidence.update(['reports/v19_assertions.json','reports/v19_reviewed_images.json','analysis/report_v19.py','analysis/review_v16.py','audit/v19_reported_ui.tsv','audit/v19_weapon_spacing.tsv'])
queue=['analysis/'+s for s in ['run_v19_boot.py','run_v19_controls.py','run_v19_details.py','run_v19_enhance.py','run_v18_history_stress.py','run_v18_save_compat.py','run_v16_verify.py','run_v19_battle.py','run_v19_nativecombat.py','run_v19_nativewalk.py','run_v19_hudpersistence.py']]
while queue:
 rel=queue.pop()
 if rel in evidence:continue
 evidence.add(rel);s=(R/rel).read_text('utf8')
 for dep in re.findall(r"['\"](analysis/[^'\"\n]+\.(?:py|lua))['\"]",s):
  if '{' not in dep and (R/dep).is_file() and dep not in evidence:queue.append(dep)
 for name in re.findall(r"with_name\(['\"]([^'\"]+\.py)['\"]\)",s):queue.append('analysis/'+name)
summary=dict(routes=len(runs),frames=sum(x['metrics']['frames'] for x in runs),reviewed_images=sum(len(x['observed_screenshots']) for x in runs),max_compact_tiles=max(x['metrics']['max_compact_tiles'] for x in runs),overflow=0,capacity=186)
limits='''- Chưa full playthrough, toàn bộ battle/ending/credits, mọi phép/đồ/nhánh thoại; chưa emulator khác hoặc máy thật.
- Battle/temple/equipment dùng fixture CPU, ROM không đổi. Native combat chạy engine gốc từ NPC đã được map khởi tạo và dời vị trí trong RAM: đã xem chọn lệnh, chọn mục tiêu, ra đòn/né/sát thương; HP Gaius 24→13. Có cả đòn đánh đồng đội do lựa chọn mục tiêu của fixture. Chưa chơi trận tự nhiên từ story, victory hoặc defeat. Damage/dodge vẫn là thông báo kế tiếp.
- Enchant Weapon và Holy Weapon đi bằng input thật từ fresh boot bản sao save v17 trên SHA v19; không chứng minh mọi kỹ năng. Save đang chơi không bị sửa.
- History stress dùng 33 thông báo tổng hợp qua routine commit thật; chưa chơi story tự nhiên để điền đủ 30 slot. Hồi quy v18 khác không được ghi PASS cho v19.
- Background nam/nữ không đổi trong v19. 12 nhánh race/sex đã kiểm ở v18; chưa chạy lại ma trận này ở v19. Lỗi Human nữ mất Background trước đây chưa tái hiện.
- HP/MP >99 runtime, mọi Copy/Erase và Options persistence chưa kiểm. ALIGN-001 và SOURCE-003 còn mở; catalog 100% không chứng minh mọi nguồn chữ đã được phát hiện.
- Giữ logo/bản quyền Nhật và placeholder gốc. 5 note `?`; 187 WARN glossary, 131 WARN số, 6 WARN inconsistency; chưa audit chéo toàn bộ thuật ngữ.
'''
runtime=dict(release_sha1=sha,release_crc32=v['output']['crc32'],stage='human QA candidate',emulator='Mesen 2.2.1',current_runs=runs,evidence_files=sorted(evidence),summary=summary,not_run=limits.splitlines(),scope='Exact-build targeted checks; visual review is sampled, shop/battle/History use explicit CPU fixtures. No older-ROM evidence is promoted.')
write('reports/runtime_validation.json',runtime)
brief=f"{summary['routes']} tuyến, {summary['frames']:,} frame, {summary['reviewed_images']} ảnh đã xem; cache tối đa {summary['max_compact_tiles']}/186, overflow 0."
changes='''- Căn tên phép với nội dung; căn header/nhãn chỉ số vũ khí, khiên, giáp, giữ khoảng cách Accuracy / 1H / cột số.
- Popup chọn unit dùng FE nguyên cỡ và khung HP/MP 72px, mở rộng cả vùng copy/xóa. Kiểm Enchant Weapon và Holy Weapon.
- Sửa viền dưới các prompt đền; Holy Water dùng font FE, giá và tiền nằm trong khung.
- Tên dưới portrait chiến đấu dùng FE nguyên cỡ; khung cao đủ hai hàng tile.
- Log tấn công ghép thành câu đầy đủ, ví dụ `Awkz attacked Gargoyle.`. HUD HP/MP luôn hiện suốt trận; log rộng 240px ở dưới cho đội tối đa 4 người, chuyển sang khung bên trái khi có 5–6 người. Sát thương/né hiện riêng; không đổi công thức chiến đấu.
- Begin Adventure quét đen qua toàn bộ UI, gồm tiêu đề, slot đang chọn và HUD; giữ hiệu ứng chéo và khôi phục map sau chuyển cảnh.
'''
identity='| File | Bytes | CRC32 | SHA-1 |\n|---|---:|---|---|\n'+''.join(f"| {k} | {v[k]['size']} | {v[k]['crc32']} | {v[k]['sha1']} |\n" for k in ['clean','output','patch'])
report=f'''# Báo cáo {VERSION}

Đã sửa FIELD-066..073 và CREATE-027, bàn giao human QA. {brief}

{changes}
## Nhận diện

{identity}
Catalog 5.881/5.881 (100%): 5.471 done, 410 keep, todo/flag 0, 5 note `?`.

## Kiểm tra đã chạy

- Round-trip 5.864 record, 0 byte lệch; readback 5.881 dòng, 0 lệch/thiếu; 0 BLOCK.
- 11 static scripts, layout/control/numeric/HDMA bounds, allocation và header/checksum.
- Python + Flips replay, cả hai từ chối ROM sai; rebuild ROM và BPS giống byte.
- HUD: 6.537 frame native combat và 1.037 frame tuyến di chuyển không ẩn; Plum di chuyển thật 16px. 368 lần kiểm bảo toàn thanh ghi/scratch/gameplay và 367 publish; đội 4/6 người, HP/MP đổi, clear/repaint và exit fixture.
- Runtime đúng SHA: wipe/map restore, spell target, temple/cancel, equipment details, command/attack/damage/dodge; xem ledger ảnh.
- History 33 commit giữ đúng 30 slot, xem đủ index 0..29/thoát/mở lại/append; gameplay SRAM không đổi.
- Save/reload file SRAM thực 64 KiB giữ tiền 7654 và equipment 012A; fixture riêng.
- Kết quả rebuild từ ZIP: reports/package_validation.json. Kết quả cài ROM/root/BPS replay và bảo vệ live save: reports/delivery_validation_v0.19.json (sinh sau đóng gói).

## Giới hạn / NOT_RUN

{limits}'''
assert all(r['status'] in ('done','keep') for r in csv.DictReader((R/'data/master.tsv').open(encoding='utf8'),delimiter='\t'))
(R/f'reports/REPORT_{VERSION}.md').write_text(report,'utf8')
(R/'KNOWN_ISSUES.md').write_text(f'# Hạn chế {VERSION}\n\nROM CRC32 {v["output"]["crc32"]}, SHA-1 {sha}.\n\n'+limits,'utf8')
(R/'README_VI.md').write_text(f'''# Sword World SFC 2 — English {VERSION}

Japan Rev 1 Nhật → Anh. Human QA; catalog 100%, todo/flag 0, 5 note `?`.

Mở `SwordWorld2-English.sfc` ở thư mục gốc. CRC32 **{v['output']['crc32']}**, SHA-1 **{sha}**. Reset/mở lại ROM mới; không nạp savestate bản cũ. Giữ basename để dùng save thường. ROM giao riêng; ZIP không chứa ROM/SRAM/state.

ROM sạch: 2 MiB, CRC32 CB148365, SHA-1 a90412a32828fdf02968bf7b1f2efd57453ef031.

```powershell
python -X utf8 tools/apply_bps.py build/SwordWorld2-English-{VERSION}.bps "ROM-Nhat.sfc" SwordWorld2-English.sfc
```

{changes}
{brief} Readback 0 lệch/thiếu, 0 BLOCK, 11 static scripts, replay/rebuild. Chi tiết và NOT_RUN: reports/REPORT_{VERSION}.md. FE nguyên cỡ trắng/bóng đen; artwork Lil’ Manster translation team. Chưa full playthrough.
''','utf8')
(R/'reports/HUMAN_QA.md').write_text('''# Kiểm tay v19

Mở/reset ROM mới, dùng save thường thay vì savestate bản cũ.

1. Begin Adventure: cả tiêu đề, slot đang chọn và HUD bị quét, về map không sọc.
2. Enchant Weapon / Holy Weapon và các phép khác: tên phép thẳng hàng; target đổi nhân vật/di chuyển/hủy vẫn đủ tên và HP/MP.
3. Shop weapon/shield/armor: nhãn và số không chạm, đổi món giữ đủ dấu +/- và giá trị.
4. Temple Revive/Bless/Cure Petrify: viền dưới còn đủ. Holy Water giá/tiền trong khung, thử mua và hủy.
5. Trong trận tự nhiên: HP/MP phải luôn hiện khi chọn lệnh, di chuyển, ra đòn và xem kết quả; số HP/MP cập nhật. Tên dưới portrait đủ cỡ; actor attacked target; xem tiếp damage/dodge, thử enemy tấn công player, victory/defeat.
6. History và save/load: xem lại thông báo và kiểm save thường. Gửi ảnh + thao tác dẫn tới lỗi nếu có.

Phạm vi agent đã kiểm và các phần NOT_RUN có trong REPORT_v0.19-battle-target-ui-humanQA.md. Chưa full playthrough hoặc kiểm mọi phép/trận.
''','utf8')
bugs=list(csv.DictReader((R/'bugs.tsv').open(encoding='utf8'),delimiter='\t'));fields=list(bugs[0])
for b in bugs:
 if b[fields[0]] in [f'FIELD-{i:03d}' for i in range(66,74)]+['CREATE-027']:
  b['status']='fixed';b['fix_note']=f"Fixed and targeted-tested v19 CRC {v['output']['crc32']}; reports/v19_reviewed_images.json; runtime scope/NOT_RUN in release report."
with (R/'bugs.tsv').open('w',encoding='utf8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields,delimiter='\t');w.writeheader();w.writerows(bugs)
print(brief)
