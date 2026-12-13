"""Exact-SHA runtime report and explicit artifact/evidence whitelist."""
from pathlib import Path
import json,hashlib,sys,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'tools'))
import lean
from release import VERSION
assert VERSION=='v0.20-translation-audit-humanQA'
def read(p):return json.loads((R/p).read_text('utf8'))
def write(p,d):(R/p).write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
v=read('build/binary_validation.json');romsha=v['output']['sha1']
tags=['v20a_'+s for s in 'field holywater nativecombat historystress savefixture reload64 intro'.split()]+['v20spell_'+s for s in 'field enhance holyweapon'.split()]+['v20d_prayer','v20d_funds']+['v20e_render'+str(i) for i in (1,2,4,8)]
ledger={};evidence=set();runs=[]
for tag in tags:
 folder='analysis/'+tag;r=read(folder+'/run.json');m=read(folder+'/metrics.json')
 assert r['sha1']==romsha and r['exit_code']==0
 assert m['frames']==r['frames_requested'] and m['initialized'] and not m['overflow']
 log=(R/folder/'log.txt').read_text(errors='replace')
 assert not any(x in log for x in ['stack traceback','Script error','Lua error','assertion failed'])
 selected=read('analysis/'+tag+'_review_selection.json')
 assert selected
 if tag=='v20a_nativecombat':selected+=['analysis/v20a_nativecombat/'+x+'.png' for x in ['00700','01400','02500','03300']]
 ledger[tag]={rel:sha(rel) for rel in dict.fromkeys(selected)}
 evidence.update(ledger[tag])
 for name in ['run.json','metrics.json','probe.lua','fixture.txt','target_calls.json','battle.tsv','assertions.json','persistence.json','stress.tsv']:
  if (R/folder/name).is_file():evidence.add(folder+'/'+name)
 runs.append(dict(tag=tag,**r,metrics=m,observed_screenshots=list(ledger[tag])))
write('reports/v20_reviewed_images.json',ledger)
for tag in ['v20spell_enhance','v20spell_holyweapon']:assert read('analysis/'+tag+'/target_calls.json')['target_calls']>0
hist=read('analysis/v20a_historystress/assertions.json');assert hist['status']=='PASS' and hist['commits']==33 and hist['retained']==30
save=read('analysis/v20a_reload64/persistence.json');assert save['status']=='PASS' and save['persisted_bytes']==65536
for tag in ['v20a_savefixture','v20a_reload64']:
 w=(R/f'analysis/{tag}/wram.bin').read_bytes();assert int.from_bytes(w[0x7A1:0x7A4],'little')==7654 and w[0x1B95:0x1B97]==bytes.fromhex('2A01')
before=(R/'analysis/v20a_field/wram.bin').read_bytes();after=(R/'analysis/v20a_holywater/wram.bin').read_bytes()
assert before[0x7A1:0x7A4]==after[0x7A1:0x7A4] and before[0x1B4D:0x1B83]==after[0x1B4D:0x1B83]
battle=[x.split('\t') for x in (R/'analysis/v20a_nativecombat/battle.tsv').read_text().splitlines()]
assert all(any(x[1]==a for x in battle) for a in ['8FC5BD','8FC725','8FC779'])
start=min(int(x[0]) for x in battle if x[1]=='8F8000')
frames=[x.split('\t') for x in (R/'analysis/v20a_nativecombat/frames.tsv').read_text().splitlines() if int(x.split('\t')[0])>=start]
assert len(frames)>6000 and all(x[5]=='0' and x[6]=='0' and x[12]=='0001' for x in frames)
combat=(R/'analysis/v20a_nativecombat/wram.bin').read_bytes();assert before[0x715]==24 and combat[0x715]==17
proof=dict(status='PASS',sha1=romsha,native_battle_hud_visible_frames=len(frames),hp_change=[24,17],native_attack_damage_dodge_paths=True,history=hist,save_reload=save,holywater_cancel_preserved=True,
 voice_scope='Four effective M01E_029 variants decoded from release, selected by layout.variants, encoded and rendered in private History records. This is visual layout proof, not execution of native voice selectors or natural story reachability.')
write('reports/v20_assertions.json',proof)
evidence.update(['analysis/v20a_nativecombat/frames.tsv','reports/v20_assertions.json','reports/v20_reviewed_images.json','analysis/report_v20.py','analysis/review_v16.py','analysis/run_v20_text.py','analysis/v20_deep_scan.py','analysis/v20_finish_audit.py'])
queue=['analysis/'+n for n in ['run_v19_boot.py','run_v19_controls.py','run_v19_nativecombat.py','run_v19_enhance.py','run_v18_history_stress.py','run_v18_save_compat.py','run_v20_text.py']]
while queue:
 rel=queue.pop();evidence.add(rel);s=(R/rel).read_text('utf-8-sig')
 deps=re.findall(r"['\"](analysis/[^'\"\n]+\.(?:py|lua))['\"]",s)
 deps+=['analysis/'+n for n in re.findall(r"with_name\(['\"]([^'\"]+\.py)['\"]\)",s)]
 for dep in deps:
  if '{' not in dep and (R/dep).is_file() and dep not in evidence:queue.append(dep)
summary=dict(routes=len(runs),frames=sum(x['metrics']['frames'] for x in runs),reviewed_images=sum(len(v) for v in ledger.values()),max_compact_tiles=max(x['metrics']['max_compact_tiles'] for x in runs),overflow=0,capacity=186)
limits='''- Chưa full playthrough, mọi story branch, ending/credits, emulator khác hoặc máy thật. Chưa chứng minh mọi nguồn chữ/ảnh trong ROM đã được phát hiện.
- Bốn voice được đọc/kiểm control/pixel trong toàn corpus. Runtime chỉ render bốn câu hiệu dụng M01E_029 qua History fixture; chưa chạy bốn nhánh đó tự nhiên trong story. Fixture thử chèn raw multi-voice vào History không hợp lệ vì native History lưu câu đã lọc; các lượt thử đó bị loại khỏi PASS.
- Opening chỉ kiểm các card đầu trong 6.800 frame. Prayer/funds gọi CPU routine thật trong bản sao RAM, kiểm thứ tự tên/câu; không chứng minh toàn quy trình mua/chuyển tiền. Không ghi fixture vào live save.
- Battle là fixture khởi tạo engine: đã vào attack/dodge/damage, HP24→17, HUD liên tục; chưa victory/defeat hay mọi phép. Phần cuối tuyến chờ chọn lệnh. History stress dùng thông báo tổng hợp, save/reload dùng SRAM riêng.
- Human female Background chưa tái hiện; ma trận race/sex chưa chạy lại v20. HP/MP >99 runtime, mọi Copy/Erase/Options persistence chưa kiểm. ALIGN-001/SOURCE-003 còn mở.
- Logo/bản quyền Nhật giữ nguyên. Placeholder nguồn XXX/?? và các note nghi vấn còn trong AUDIT_v20.md. 5 note theo bộ đếm Lean, 6 note có dấu nghi vấn trong nội dung; WARN glossary186, số131, inconsistency6.
'''
runtime=dict(release_sha1=romsha,release_crc32=v['output']['crc32'],stage='human QA candidate',emulator='Mesen 2.2.1',current_runs=runs,evidence_files=sorted(evidence),summary=summary,not_run=limits.splitlines(),scope='Exact-build targeted checks. No historical ROM results promoted. Four audit methods detailed in AUDIT_v20.md.')
write('reports/runtime_validation.json',runtime)
identity='| File | Bytes | CRC32 | SHA-1 |\n|---|---:|---|---|\n'+''.join(f"| {k} | {v[k]['size']} | {v[k]['crc32']} | {v[k]['sha1']} |\n" for k in ['clean','output','patch'])
brief=f"{summary['routes']} tuyến, {summary['frames']:,} frame, {summary['reviewed_images']} ảnh đã xem; cache tối đa {summary['max_compact_tiles']}/186, overflow 0."
report=f'''# Báo cáo {VERSION}

Đã hoàn tất audit bốn lượt theo phương pháp trong AUDIT_v20.md và sửa 101 dòng. Hai lượt đọc toàn bộ, hai lượt quét toàn corpus kèm đối chiếu thủ công các cảnh/candidate. Bản human QA, không tuyên bố bản dịch tuyệt đối hết lỗi.

{identity}
Catalog 5.881/5.881 (100%); done 5.471, keep 410, todo/flag 0. UI v19 được giữ: FE nguyên cỡ, target HP/MP, log combat, HUD hiện suốt trận và wipe toàn UI.

## Kiểm tra đã chạy

- Readback 5.881 dòng: 0 lệch/thiếu. Round-trip 5.864 source records: 0 byte lệch. 0 BLOCK.
- 11 static scripts: control/4 voices/wrap/font/numeric/layout/bounds và presentation v19. Allocation/header/checksum đạt.
- Replay Python và Flips giống ROM build; cả hai từ chối ROM sai. Rebuild ROM/BPS giống byte.
- {brief}
- Prayer hiện `O Lord, grant Awkz / your blessing and the strength / to fulfill this sacred duty!`; funds hiện `Transferred 123 Gamel / from party funds to / Awkz.`
- Enchant/Holy Weapon qua input, target đủ HP/MP. Holy Water hủy không đổi tiền/inventory. Battle engine đi qua attack/damage/dodge; HP24→17 và {len(frames)} frame HUD hiện.
- History 33 commit/30 slot, xem mọi index, thoát/mở lại/append. Save/reload file 64 KiB giữ tiền7654 và equipment012A.
- Package rebuild từ ZIP: reports/package_validation.json, tạo sau báo cáo này. Cài root/build/replay và bảo vệ live SRAM: reports/delivery_validation_v0.20.json, tạo sau đóng gói.

## Giới hạn / NOT_RUN

{limits}'''
(R/f'reports/REPORT_{VERSION}.md').write_text(report,'utf8')
(R/'KNOWN_ISSUES.md').write_text(f'# Hạn chế {VERSION}\n\n'+limits,'utf8')
(R/'README_VI.md').write_text(f'''# Sword World SFC 2 — English {VERSION}

Audit bốn lượt, sửa101 dòng; catalog100%, todo/flag0. Chi tiết phương pháp/giới hạn: reports/AUDIT_v20.md.

Mở `SwordWorld2-English.sfc` ở thư mục gốc. CRC32 **{v['output']['crc32']}**, SHA-1 **{romsha}**. Reset/mở lại ROM mới; dùng save thường, không nạp savestate bản cũ. Basename giữ nguyên để dùng save. ROM giao riêng; ZIP không chứa ROM/SRAM/state/dump.

ROM sạch Japan Rev1: 2MiB, CRC32 CB148365, SHA-1 a90412a32828fdf02968bf7b1f2efd57453ef031.

```powershell
python -X utf8 tools/apply_bps.py build/SwordWorld2-English-{VERSION}.bps "ROM-Nhat.sfc" SwordWorld2-English.sfc
```

{brief} Readback0 lệch/thiếu,0 BLOCK,11 static scripts,replay/rebuild. Xem REPORT_{VERSION}.md trong reports/ cho PASS/NOT_RUN. Chưa full playthrough. Artwork font: Lil' Manster translation team.
''','utf8')
(R/'reports/HUMAN_QA.md').write_text('''# Kiểm tay v20

Mở/reset ROM mới, dùng save thường.

1. Thử bốn giọng player: ý đầy đủ, nữ không mất vế cuối; chú ý lời Arvel, Ketcha và lizardmen.
2. Theo story kiểm các câu về hiệp sĩ, Dudent, Yard và câu đố; xem tên/thuật ngữ thống nhất.
3. Chuyển quỹ và nhận Blessing: đúng người nhận, số tiền, tên/câu ghép tự nhiên. Fixture agent chỉ kiểm hiển thị, không thay thế thử đầy đủ giao dịch.
4. Trong trận: HP/MP luôn hiện khi chọn lệnh, di chuyển, ra đòn/kết quả; giá trị cập nhật, attack/damage/dodge đủ thông tin. Thử victory/defeat.
5. Enchant/Holy Weapon/các phép khác: tên/con trỏ/target thẳng hàng. Shop và temple không tràn viền/giá.
6. Begin Adventure quét toàn UI; History không cắt/rác; save/load giữ tiến trình. Human female Background cần kiểm lại.
7. Chụp ảnh + ghi thao tác khi gặp chữ Nhật ngoài logo/bản quyền hoặc placeholder XXX/??. Ghi race/sex/voice và địa điểm khi báo lỗi.

Phạm vi agent: REPORT_v0.20-translation-audit-humanQA.md và AUDIT_v20.md. Chưa full playthrough, mọi nhánh/ending/credits.
''','utf8')
p=R/'docs/REBUILD.md';s=p.read_text('utf8').replace('# Rebuild v0.19-battle-target-ui-humanQA','# Rebuild '+VERSION);s=s.replace('Runtime v19 uses','Historical v19 runtime uses');s+='\nV20 runtime evidence and its exact SHA are listed in reports/runtime_validation.json. Private save/state inputs must be supplied separately; the ZIP rebuild itself does not require them.\n';p.write_text(s,'utf8')
print(brief)
