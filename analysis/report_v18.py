"""Build exact-ROM human QA documentation after assertions and visual review."""
from pathlib import Path
import csv,hashlib,json,re,sys
R=Path(__file__).resolve().parents[1];P=sys.argv[1];E=sys.argv[2]
sys.path.insert(0,str(R/'tools'))
from release import VERSION
def read(p):return json.loads((R/p).read_text('utf8'))
def write(p,d):(R/p).write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
v=read('build/binary_validation.json');target=v['output']['sha1']
assert hashlib.sha1((R/'build/SwordWorld2-English.sfc').read_bytes()).hexdigest()==target
proof=read('reports/v18_assertions.json');assert proof['status']=='PASS' and proof['rom_sha1']==target
names='field choice0 choice1 historylogged historylong2 historystress thief thiefbuy goodsall goodsedge goods instruments enhance magic magicpriest equipment status speed display battleoptions savefixture reloadfixture reload64'.split()
names += [f'{mode}_s{s}r{r}' for s in range(2) for r in range(6) for mode in ['boot','dice']]
ledger=read('reports/v18_reviewed_images.json');runs=[];evidence=set()
for tag in [P+'_'+name for name in names]+[E+'_field',E+'_enhance']:
 folder='analysis/'+tag
 data=read(folder+'/run.json');metrics=read(folder+'/metrics.json')
 assert data['sha1']==target and data['exit_code']==0,tag
 assert metrics['frames']==data['frames_requested'] and metrics['initialized'] and metrics['overflow']==0,tag
 log=(R/folder/'log.txt').read_text(errors='replace')
 assert not any(x in log for x in ['stack traceback','Script error','Lua error','assertion failed']),tag
 selected=ledger.get(tag,{})
 assert selected,'Not visually reviewed: '+tag
 for p,digest in selected.items():
  assert hashlib.sha256((R/p).read_bytes()).hexdigest()==digest,p
  evidence.add(p)
 for filename in ['run.json','metrics.json','probe.lua','fixture.txt','economy.tsv','choices.tsv','creation.tsv','dice_checks.json','milestones.tsv','history.tsv','stress.tsv','assertions.json','persistence.json','controller_phases.tsv','settings.tsv']:
  if (R/folder/filename).is_file():evidence.add(folder+'/'+filename)
 runs.append(dict(tag=tag,**data,metrics=metrics,observed_screenshots=list(selected),scope='Selected images and data assertions; not exhaustive per-frame review'))
evidence.update(['reports/v18_reviewed_images.json','reports/v18_assertions.json','analysis/verify_v18.py','analysis/report_v18.py','analysis/v18_review_ledger.py','analysis/review_v16.py','audit/v18_reported_text.tsv','audit/v18_choice_gutter.tsv','audit/v18_choice_gutter_final.tsv'])
queue=['analysis/'+p for p in ['run_v18.py','run_v18_history.py','run_v18_history_stress.py','run_v18_choices.py','run_v18_creation.py','run_v18_more.py','run_v18_regression.py','run_v18_save_compat.py','run_v17_shops.py','run_v17_enhance.py','run_v11_regressions.py','run_v11_options.py','run_v16_verify.py']]
while queue:
 p=queue.pop()
 if p in evidence:continue
 evidence.add(p);source=(R/p).read_text('utf8')
 for rel in re.findall(r"['\"](analysis/[^'\"\n]+\.(?:py|lua))['\"]",source):
  if '{' not in rel and (R/rel).is_file() and rel not in evidence:queue.append(rel)
 for short in re.findall(r"with_name\(['\"]([^'\"]+\.py)['\"]\)",source):
  rel='analysis/'+short
  if rel not in evidence:queue.append(rel)
summary=dict(routes=len(runs),frames=sum(r['metrics']['frames'] for r in runs),reviewed_images=sum(len(r['observed_screenshots']) for r in runs),max_compact_tiles=max(r['metrics']['max_compact_tiles'] for r in runs),capacity=186,overflow=0)
not_run=['Full playthrough and exhaustive dialogue variants','Comprehensive battle, ending and credits','Natural story route populating 30 History records','Other emulators and hardware','All Copy/Erase branches','Options persistence across restart','HP/MP above 99 runtime','Every shop/instrument/skill and transition frame','Human female missing Background: not reproduced; all fresh sex/race cases checked']
runtime=dict(release_sha1=target,release_crc32=v['output']['crc32'],stage='human QA candidate',emulator='Mesen 2.2.1',current_runs=runs,evidence_files=sorted(evidence),summary=summary,not_run=not_run,scope='Exact-ROM targeted regression; CPU fixtures for shops/choices/History. Native character creation uses controller input only. Old release evidence is not promoted to the new SHA.')
write('reports/runtime_validation.json',runtime)
rows=list(csv.DictReader((R/'data/master.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
assert len(rows)==5881 and all(r['status'] in ('done','keep') for r in rows)
issues=list(csv.DictReader((R/'audit/issues_all.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
assert not any(r['severity']=='BLOCK' for r in issues)
brief=f"{summary['routes']} tuyến, {summary['frames']:,} frame, {summary['reviewed_images']} ảnh đã xem trên đúng SHA phát hành; cache tối đa {summary['max_compact_tiles']}/186 tile, overflow 0."
changes='''- Sửa vùng sao chép/xóa và con trỏ lựa chọn thoại: đủ chữ ở cả hai dòng, xác nhận trả về đúng nhánh 0/1; B không tự xác nhận.
- Đổi `Thief's Wit` thành `Thief's Wisdom` theo `盗賊の知恵` (không tuyên bố tên Anh chính thức); giá/tiền dùng FE nguyên cỡ, nằm trong khung.
- Tách cột Buy Instrument/Buy Items và dịch cả sáu icon/khung chọn shop vào trong mép HUD.
- Mô tả Magic căn cùng mép icon; kiểm lại mũi tên Enchant sau tăng/giảm/chuyển dòng.
- History giữ 30 bản ghi, mỗi bản 1.024 byte thay cho 128 byte; staging riêng, tránh đọc quá terminator. Xóa con trỏ System cũ trước khi vẽ History.
- Giữ hiệu ứng cuộn đen Begin Adventure, giới hạn ở 176px để không phủ HUD.
- Căn Money với xúc xắc/kết quả ở nhánh không có Background. Kiểm 2 giới tính × 6 lựa chọn race, mỗi nhánh 2 vòng tung.
'''
background='''Background phụ thuộc race/upbringing, không phụ thuộc giới tính: Human và Half-Elf / Human-raised có Background; Elf, Dwarf, Grassrunner và Half-Elf / Elf-raised không có. Cả Human nam/nữ đều hiện trong 12 tuyến kiểm trên bản này. Chưa tái hiện báo cáo Human nữ mất Background; không sửa luật race/sex gốc.'''
limits='''- Chưa full playthrough, toàn bộ battle/ending/credits, mọi nhánh thoại/phép/đồ hay mọi frame chuyển tiếp; chưa emulator khác hoặc máy thật.
- History đã kiểm thoại dài thật qua redirect + bật cờ log, và 33 bản tổng hợp qua routine commit thật: đủ 30 slot, cuộn hai đầu, thoát/mở lại, ghi thêm. Chưa chơi tuyến story tự nhiên để điền đủ 30 bản.
- Shop/lựa chọn thoại dùng redirect CPU trong tiến trình thử, ROM không đổi; không chứng minh đường vào tự nhiên hoặc tác động quest của mọi nhánh. Creation chỉ dùng controller, không ép RNG/race/sex. Save mới nhất dẫn vào thông báo No staff equipped ở Sorcery; bài kiểm mũi tên Enchant dùng bản sao save v17, fresh boot trên SHA v18, không nạp state cũ hoặc sửa save đang chơi.
- Chưa mọi Copy/Erase, Options persistence sau restart, HP/MP >99 runtime, mọi instrument/Mana Crystal Cost; coverage v17 không được gán PASS cho SHA v18.
- ALIGN-001 (giá shop tĩnh M004_026..02D/M004_031) và SOURCE-003 (placeholder/nguồn chữ chưa quan sát) còn mở. Catalog 100% không chứng minh đủ mọi nguồn chữ trong game.
- Giữ 17 scan false positives không chèn, logo/bản quyền Nhật và placeholder gốc; tên tối đa 5 ký tự/11 byte; codec không hỗ trợ `[p]`.
- 5 note `?`; 187 WARN glossary, 131 WARN số, 6 WARN inconsistency, 0 BLOCK. Chưa audit chéo toàn bộ thuật ngữ.
'''
identity='| File | Bytes | CRC32 | SHA-1 |\n|---|---:|---|---|\n'+''.join(f"| {key} | {v[key]['size']} | {v[key]['crc32']} | {v[key]['sha1']} |\n" for key in ['clean','output','patch'])
report=f'''# Báo cáo {VERSION}

Đã sửa FIELD-060..065 và CREATE-025..026 trong phạm vi kiểm, bàn giao human QA. {brief}

{changes}
## Background

{background}

## Nhận diện

{identity}
Catalog 5.881/5.881 (100%): 5.471 done, 410 keep, todo/flag 0, 5 note `?`. FE giữ nguyên cỡ, trắng/bóng đen; HUD 72px.

## Kiểm tra

| Kiểm tra | Kết quả/phạm vi |
|---|---|
| Source round-trip | PASS: 5.864 record, 0 byte lệch |
| Readback | PASS: 5.881 dòng, 0 lệch/thiếu |
| Catalog/static | PASS: 0 BLOCK, 10 test scripts, allocation/header/checksum |
| Patch replay | PASS: Python và Flips; cả hai từ chối ROM sai |
| Rebuild | PASS: build lặp ROM/BPS giống byte; kết quả rebuild từ ZIP ở package_validation.json |
| Lựa chọn thoại | PASS: ảnh hai dòng, B giữ lựa chọn, A trả 0/1 đúng |
| Creation | PASS: 12 tổ hợp, 2 vòng mỗi tổ hợp; Background đúng điều kiện race |
| History | PASS: 2 thoại thật đầy đủ, 33 commit giữ 30 slot đúng thứ tự; mọi index 0..29, exit/reopen/append |
| Save | PASS: save 16 KiB cũ được đọc khi header SRAM là 64 KiB; 8 KiB gameplay giữ nguyên; reload cả snapshot 16 KiB và file SRAM 64 KiB do emulator ghi đều trả tiền 7654/equipment 012A |
| Begin Adventure/shop/Magic/Enchant | PASS trong các ảnh đã xem; Enchant có kiểm silhouette/baseline pixel |
| Full playthrough/battle/ending/credits | NOT_RUN |
| Emulator khác/hardware | NOT_RUN |

## Giới hạn

{limits}
## Bằng chứng và giao file

`runtime_validation.json` liệt kê tuyến/ảnh đúng SHA; `v18_reviewed_images.json` lưu hash ảnh đã xem; `v18_assertions.json` lưu assertion dữ liệu. Harness hoàn tất không tự chứng minh hình ảnh đúng. Gói ZIP không chứa ROM/SRAM/state/dump bộ nhớ; ROM giao riêng.

Proof cài root = build = BPS replay, cùng hash save thật trước/sau, ở `delivery_validation_v0.18.json` sau bước đóng gói/cài đặt. Không khôi phục fixture lên live save.
'''
(R/f'reports/REPORT_{VERSION}.md').write_text(report,'utf8')
(R/'KNOWN_ISSUES.md').write_text(f'# Hạn chế {VERSION}\n\nROM CRC32 {v["output"]["crc32"]}, SHA-1 {target}.\n\n'+limits+'\n'+background+'\n','utf8')
qa=f'''# Human QA — {VERSION}

Dùng ROM CRC32 **{v['output']['crc32']}**. Mở lại/reset và nạp save thường; state cũ không dùng cho ROM mới. Giữ basename `SwordWorld2-English.sfc`.

1. Lựa chọn Go to the Ruins / Decline: đổi dòng, thử B, xác nhận từng nhánh; chữ đầu không mất hoặc nhân đôi.
2. Thief shop: Thief's Wisdom, mô tả/giá; thử mua/hủy. Shop thường: Buy Instrument tách cột, icon cuối và khung chọn ở trong viền.
3. Magic: mô tả cùng mép icon. Enchant: mũi tên/số cùng dòng sau tăng/giảm và Back.
4. Nói chuyện dài rồi mở History; cuộn lên/xuống, đóng/mở, nói thêm rồi xem lại. Không chữ rác trên đỉnh hoặc con trỏ thừa gần portrait.
5. Begin Adventure: phần cuộn đen giữ nguyên hiệu ứng và không ăn cột tên/HP/MP.
6. Creation: Human nam/nữ và các race; Money/xúc xắc/kết quả cùng dòng. {background}
7. Save/load thường rồi restart; tiếp tục kiểm battle, ending/credits, mọi shop và full playthrough.

Đã kiểm: {brief} Xem REPORT và KNOWN_ISSUES để phân biệt fixture với chơi tự nhiên. Gửi ảnh kèm race/sex và các bước quay lại nếu Human nữ vẫn mất Background.
'''
(R/'reports/HUMAN_QA.md').write_text(qa,'utf8')
(R/'README_VI.md').write_text(f'''# Sword World SFC 2 — English {VERSION}

Japan Rev 1 Nhật → Anh, human QA. Catalog 5.881/5.881 (100%), todo/flag 0, 5 note `?`.

## Dùng ngay

Mở `SwordWorld2-English.sfc` ở thư mục gốc. 4.194.304 byte, CRC32 **{v['output']['crc32']}**, SHA-1 **{target}**. Giữ basename để dùng save thường; reset/mở lại ROM mới, không nạp state cũ. Save đang chơi được giữ nguyên. ROM giao riêng; ZIP không có ROM/SRAM/state.

## Áp patch

ROM sạch Japan Rev 1 không copier header: 2.097.152 byte, CRC32 **CB148365**, SHA-1 **a90412a32828fdf02968bf7b1f2efd57453ef031**.

```powershell
python -X utf8 tools/apply_bps.py build/SwordWorld2-English-{VERSION}.bps "duong-dan-ROM-Nhat.sfc" SwordWorld2-English.sfc
```

## Thay đổi

{changes}
{background}

## Kiểm tra

{brief} Readback 0 lệch/thiếu, 0 BLOCK; 10 static scripts, round-trip và replay/rebuild. Rebuild một lệnh theo docs/REBUILD.md. Phạm vi/NOT_RUN ở reports/REPORT_{VERSION}.md, reports/HUMAN_QA.md và KNOWN_ISSUES.md.

Giữ FE nguyên cỡ trắng/bóng đen, HUD 72px. Artwork: **Lil’ Manster translation team**. Chưa full playthrough/battle/ending/credits.
''','utf8')
p=R/'docs/REBUILD.md';s=p.read_text('utf8');s=re.sub(r'^# Rebuild .*',f'# Rebuild {VERSION}',s)
s=s[:s.index('The runtime harness uses')]+f'''The runtime harness uses private 16 KiB SRAM fixtures at `analysis/v18_baseline/live.srm` (SHA-1 0f0dfe59976877645652a4d88d87830587bf5455) for the main prefix and `analysis/v17_baseline/live.srm` (SHA-1 ca7210d0abb10ee3ccfb80d356338e0d4bf5ad99) for the separate Enchant prefix. Both are freshly loaded on SHA-1 {target}. The main fixture reaches No staff equipped, so it does not prove Enchant arrow alignment. No ROM, SRAM, state or memory dump is included in the ZIP. Binary rebuilding needs no runtime fixture.

Use two unused prefixes and run sequentially with `python -X utf8`: `analysis/run_v18.py <prefix> field`, `analysis/run_v18_choices.py <prefix>`, `analysis/run_v18_history.py <prefix> historylogged historylong2`, `analysis/run_v18_history_stress.py <prefix>`, `analysis/run_v18_more.py <prefix> thief thiefbuy goodsall goodsedge magicpriest`, then `analysis/run_v18_regression.py <prefix>`. This covers the sex/race matrix, selected shops/menus/options and save/reload (including the actual 64 KiB emulator-written SRAM). Run `analysis/run_v17_enhance.py <second-prefix>` for a fresh field boot and Enchant navigation using the v17 private SRAM fixture on the current ROM. The selected routes reuse only field checkpoints from the same ROM SHA; no historical state is required. Mesen 2.2.1, Pillow for image analysis and the separately supplied private fixtures are needed for runtime QA.

Probe processes share an OS lock. Do not build until all queues finish, or create `analysis/<prefix>.stop` and wait for the current route to finish. The wrapper may copy ROM files before taking the probe lock. Do not reuse prefixes or states from another SHA. Review actual screenshots before recording them with `analysis/v18_review_ledger.py <reviewed-route-tags>`. After every required route completes and visual review is recorded, run `python -X utf8 analysis/verify_v18.py <prefix> <second-prefix>` and `python -X utf8 analysis/report_v18.py <prefix> <second-prefix>`, then package with `python -X utf8 tools/package_handoff.py`.

Exact observed evidence is in reports/runtime_validation.json. Do not rerun historical finalizers or one-shot audit scripts, particularly analysis/implement_v16.py and analysis/prepare_v18_sources.py. Checkpoints preserve recovery data; continue authorized work through verification and delivery.
''';p.write_text(s,'utf8')
bugs=list(csv.DictReader((R/'bugs.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
for row in bugs:
 if row['bug_id'] in [f'FIELD-{i:03d}' for i in range(60,66)]+['CREATE-025','CREATE-026']:
  row['status']='fixed';row['screenshot']='reports/v18_reviewed_images.json' if 'screenshot' in row else row.get('screenshot','')
  row['fix_note']=f"Verified targeted exact-ROM {P}, CRC {v['output']['crc32']}; v18_assertions.json and reviewed images. Human female Background loss not reproduced; native race/upbringing condition preserved."
with (R/'bugs.tsv').open('w',encoding='utf8',newline='') as f: w=csv.DictWriter(f,fieldnames=bugs[0],delimiter='\t');w.writeheader();w.writerows(bugs)
print(brief)
print('Exact-build reports ready; packaging and root installation are separate gates.')
