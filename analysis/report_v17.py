"""Assemble exact-build evidence after visual review and binary release gates.

Does not alter translations, build a ROM, or install a release.
"""
from pathlib import Path
import csv,hashlib,json,re,sys,zlib
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
from release import VERSION
TOWN=sys.argv[1];GUILD=sys.argv[2]
def read(p):return json.loads((R/p).read_text('utf8'))
def write(p,d):(R/p).write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
def sha(p):return hashlib.sha1((R/p).read_bytes()).hexdigest()
validation=read('build/binary_validation.json');target=validation['output']['sha1']
assert sha('build/SwordWorld2-English.sfc')==target
expected={TOWN:('field goodspoor sellitems sellequipment sellitemyes sellequipyes enhance arms goods instruments dagger sword1 sword2 axe spear blunt bow arrows shield armor itemsagain crystalcost goodsbuy instrumentfull saveback').split(),
 GUILD:('field buyitems buystaff buyrunes heartdone runedone staffdone guildcancel save history discard help exit guild world saveyes formation discardfull magic equipmulti discardno discardback savefixture reloadfixture saveno status equipment examinecancel walk attributes skills race speed display battleoptions boot dice skillbase creation_skills').split()}
ledger=read('reports/v17_reviewed_images.json');runs=[];evidence=set()
for prefix,names in expected.items():
 for name in names:
  tag=prefix+'_'+name;folder='analysis/'+tag
  data=read(folder+'/run.json');metrics=read(folder+'/metrics.json')
  assert data['sha1']==target and data['exit_code']==0,tag
  assert metrics['frames']==data['frames_requested'] and metrics['overflow']==0 and metrics['initialized'],tag
  log=(R/folder/'log.txt').read_text(errors='replace')
  assert not any(x in log for x in ['stack traceback','Script error','Lua error','assertion failed']),tag
  selected=ledger.get(tag,{})
  assert selected,'Not visually reviewed: '+tag
  for p,digest in selected.items():
   assert hashlib.sha256((R/p).read_bytes()).hexdigest()==digest,p
   evidence.add(p)
  for filename in ['run.json','metrics.json','log.txt','probe.lua','fixture.txt','economy_fixture.txt','economy.tsv','controller_phases.tsv','navigation.tsv','help_selection.tsv','settings.tsv']:
   if (R/folder/filename).is_file():evidence.add(folder+'/'+filename)
  runs.append(dict(tag=tag,**data,metrics=metrics,observed_screenshots=list(selected),scope='Sampled images, not exhaustive transitions'))
arrows=read('reports/arrow_v17_assertions.json');assert arrows['status']=='PASS' and arrows['rom_sha1']==target
transactions=read('reports/transactions_v17_assertions.json');assert transactions['status']=='PASS' and transactions['rom_sha1']==target
evidence.update(['reports/v17_reviewed_images.json','reports/arrow_v17_assertions.json','reports/transactions_v17_assertions.json','analysis/verify_v17_arrows.py','analysis/verify_v17_transactions.py','analysis/review_v16.py','analysis/v17_review_ledger.py','analysis/report_v17.py','analysis/run_v17_release_probes.py','analysis/run_v17_sales_yes.py','analysis/run_v17_save_no.py','analysis/run_v17_attributes.py'])
# Preserve the runner source dependency closure, never private save/state data.
queue=['analysis/'+p for p in ['run_v17_regression.py','run_v17.py','run_v17_shops.py','run_v17_matrix.py','run_v17_enhance.py','run_v17_transactions.py','run_v16.py','run_v16_more.py','run_v16_final.py','run_v16_verify.py','run_v11_regressions.py','run_v11_options.py','run_v09_ui.py','run_v10_complete.py']]
while queue:
 p=queue.pop()
 if p in evidence:continue
 evidence.add(p);source=(R/p).read_text('utf8')
 for rel in re.findall(r"['\"](analysis/[^'\"\n]+\.(?:py|lua))['\"]",source):
  if '{' not in rel and (R/rel).is_file() and rel not in evidence:queue.append(rel)
 for short in re.findall(r"with_name\(['\"]([^'\"]+\.py)['\"]\)",source):
  rel='analysis/'+short
  if rel not in evidence:queue.append(rel)
navigation=(R/f'analysis/{GUILD}_attributes/navigation.tsv').read_text().splitlines()[1:]
assert {int(line.split('\t')[1]) for line in navigation}==set(range(16)), 'Incomplete Attributes navigation'
frames=sum(r['metrics']['frames'] for r in runs);images=sum(len(r['observed_screenshots']) for r in runs);cache=max(r['metrics']['max_compact_tiles'] for r in runs)
runtime=dict(release_sha1=target,release_crc32=validation['output']['crc32'],stage='human QA candidate',emulator='Mesen 2.2.1',current_runs=runs,evidence_files=sorted(evidence),summary=dict(routes=len(runs),frames=frames,reviewed_images=images,max_compact_tiles=cache,capacity=186,overflow=0),scope='Exact-ROM sampled regression; debug CPU shop fixtures do not prove natural shop reachability.',not_run=['Full playthrough','Comprehensive battle/ending/credits','Populated History scrolling','Options persistence across restart','All Copy/Erase branches','HP/MP above 99 runtime','Other emulators or hardware','M004 static shop price columns','Mana Crystal Cost value changes','Flute-specific instrument screen'])
write('reports/runtime_validation.json',runtime)
rows=list(csv.DictReader((R/'data/master.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
assert len(rows)==5881 and all(r['status'] in ('done','keep') for r in rows)
issues=list(csv.DictReader((R/'audit/issues_all.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
assert not any(r['severity']=='BLOCK' for r in issues)
summary=f"{len(runs)} tuyến trên đúng SHA phát hành, {frames:,} frame; {images} ảnh đã xem. Cache tối đa {cache}/186 tile, overflow 0."
changes='''- Căn mũi tên tăng/giảm Enchant Weapon lên 4px, cùng tâm dòng số FE; giữ nguyên hình mũi tên, kiểm sau tăng/giảm/chuyển dòng và Back.
- Đồng bộ số FE ở Enchant, Strength, Mana Crystal; giữ các lần đọc nút bằng cách chỉ vẽ lại giá trị thay đổi.
- Sửa category 2H Sword, range, Bow header và scroll arrows; bổ sung nguồn mô tả Arrow/Bolt/nhạc cụ và đơn vị.
- Sửa lề, vùng xóa và vùng cấp phát ở shop mua/bán, Items/Discard; thông báo thiếu tiền và History rỗng hiện đúng.
- Sửa sale quantity/title, currency animation và phản hồi nút. Kiểm giao dịch bằng tiền/túi đồ thực tế trong dữ liệu thử riêng.
'''
limits='''- Chưa full playthrough, toàn bộ battle/ending/credits, mọi phép/đồ/nhánh thoại hoặc mọi chuyển tiếp từng frame.
- Chưa History có nội dung và cuộn dài, Options persistence sau restart, mọi Copy/Erase, HP/MP >99 runtime, emulator khác hoặc máy thật.
- Mana Crystal Cost đã xem số/mũi tên và Back; chưa xác nhận đổi giá trị thành công. Nhạc cụ đã xem Harp/Lute; chưa kiểm riêng Flute.
- Shop tổng hợp dùng redirect CPU từ Items trong tiến trình thử, ROM không đổi; chưa chứng minh đường vào shop tự nhiên. Guild dùng một SRAM thử cũ khác vị trí, nhưng được fresh boot với đúng SHA mới. Equipmulti và Save fixture dùng túi đồ/tiền đặt riêng để kiểm, không thay đổi save đang chơi.
- ALIGN-001 (các giá shop tĩnh M004_026..02D/M004_031) và SOURCE-003 (placeholder/nguồn chữ chưa quan sát) còn mở. Không dùng các ảnh candidate cũ làm PASS cho SHA cuối.
- Catalog 100% không chứng minh đủ mọi nguồn chữ trong game. Giữ 17 scan false positives không chèn, logo/bản quyền Nhật và các placeholder gốc; tên tối đa5 ký tự/11 byte; codec không hỗ trợ `[p]`.
- Năm note `?`;187 WARN glossary,131 WARN số,6 WARN inconsistency;0 BLOCK. Chưa audit chéo mọi khác biệt thuật ngữ.
'''
identity='| File | Bytes | CRC32 | SHA-1 |\n|---|---:|---|---|\n'+''.join(f"| {k} | {validation[k]['size']} | {validation[k]['crc32']} | {validation[k]['sha1']} |\n" for k in ['clean','output','patch'])
report=f'''# Báo cáo {VERSION}

Đã sửa các lỗi FIELD-050..059 trong phạm vi hình ảnh và tuyến đã kiểm; bàn giao human QA. {summary}

{changes}
## Nhận diện

{identity}
Catalog5.881/5.881:5.471 done,410 keep,todo/flag0,năm note?. ROM sạch và save đang chơi giữ nguyên; ZIP không có ROM/save/state.

## Kiểm tra

Readback5.881 dòng0 lệch/thiếu; round-trip5.864 nguồn active. Chín script font/layout/FE/numeric/creation/field/status/Options/town, allocation/header/checksum, Python+Flips replay, từ chối ROM sai và build lặp lại đều PASS theo `build/binary_validation.json`. Rebuild từ ZIP được kiểm riêng bởi `reports/package_validation.json`.

`reports/arrow_v17_assertions.json`: hai hàng Enchant, bốn trạng thái, digits y+3..11 và arrow y+4..10; silhouette nguyên sau thay đổi. `reports/transactions_v17_assertions.json`: mua/bán/thiếu tiền/túi đầy, Discard, Formation, Save+fresh reload theo từng assertion.

| Phần runtime | Phạm vi |
|---|---|
| Enchant | Số FE, arrows, tăng/giảm, chọn dòng và Back |
| Shop | Tám nhóm vũ khí, shield/armor, hàng thường/nhạc cụ, mua/bán/No/B, thiếu tiền/túi đầy |
| Guild | Crystal/Heart/Rune/Staff và giao dịch trên fixture cũ, ROM mới |
| Field | Items, Equipment, Status, Magic, System/History rỗng/Discard/Save/Formation/Help, world map, đi bộ |
| Options/creation | Speed/Display/Battle Options; boot/new character/dice/skills lấy mẫu |
| Save | Yes/No/B trong tuyến lấy mẫu; fixture save và fresh-process reload |
| Các phần còn lại | NOT_RUN theo danh sách hạn chế |

## Hạn chế

{limits}
## Bằng chứng

`reports/runtime_validation.json` liệt kê đúng các tuyến, ảnh và file đóng gói; `reports/v17_reviewed_images.json` giữ cả lịch sử nhưng chỉ các prefix {TOWN}/{GUILD} được dùng cho bản này. Harness complete chỉ xác nhận frame/hash/cache và không phát hiện lỗi qua log; kết luận hình ảnh đến từ danh sách đã xem. Attributes có thêm proof đủ16 mục, giao dịch có assertion dữ liệu riêng.

Kết quả cài ROM/root/replay và hash save trước/sau được ghi riêng ở `reports/delivery_validation_v0.17.json` sau bước đóng gói.
'''
(R/f'reports/REPORT_{VERSION}.md').write_text(report,'utf8')
(R/'KNOWN_ISSUES.md').write_text(f"# Hạn chế {VERSION}\n\nROM CRC32 {validation['output']['crc32']}, SHA-1 {target}.\n\n"+limits,'utf8')
qa=f'''# Human QA — {VERSION}

Dùng ROM CRC32 **{validation['output']['crc32']}**. Mở lại/reset rồi nạp save thường; không nạp state của build cũ.

1. Enchant Weapon: More Targets và Longer Duration. Tăng/giảm, chuyển dòng rồi Back: mũi tên cùng tâm chữ số, không mất nửa hình hoặc đè số.
2. Weapon shop: mọi category, nhất là 2H Sword/Bow/Arrows, đầu-cuối danh sách; Strength/range và mũi tên đúng vị trí.
3. Shop đồ/nhạc cụ: tên/mô tả/giá, Yes/No/B, thiếu tiền/túi đầy; bán số lượng và bán equipment, số tiền/túi đồ thay đổi đúng.
4. Items → mở/đóng/dùng; System → Discard và History; viền không đè HUD. Kiểm thêm History có nội dung dài.
5. Guild, Equipment, Status, Help, Magic, Formation, Options và Save/Load; thử save thường sau restart.
6. Kiểm tiếp M004 static prices, Options persistence, battle, ending/credits và full playthrough.

Đã kiểm: {summary} Phạm vi/NOT_RUN chi tiết trong báo cáo và KNOWN_ISSUES.md. Shop CPU fixture không thay thế chơi qua lối vào thực tế.

Gửi ảnh và thao tác tái hiện hoặc cập nhật bugs.tsv. Checkpoint chỉ để khôi phục công việc.
'''
(R/'reports/HUMAN_QA.md').write_text(qa,'utf8')
readme=f'''# Sword World SFC 2 — English {VERSION}

Japan Rev1 Nhật → Anh, human QA. Catalog5.881/5.881 (100%):5.471 done,410 keep,todo/flag0,năm note?.

## Dùng ngay

Mở `SwordWorld2-English.sfc` ở thư mục gốc:4.194.304 byte, CRC32 **{validation['output']['crc32']}**, SHA-1 **{target}**. Giữ basename để dùng save thường. Reset/mở lại ROM mới; không dùng state build cũ. Save đang chơi được giữ nguyên. ZIP không có ROM/SRAM/state; ROM được giao riêng.

## Áp patch

ROM sạch Japan Rev1, không copier header:2.097.152 byte, CRC32 **CB148365**, SHA-1 **a90412a32828fdf02968bf7b1f2efd57453ef031**.

```powershell
python -X utf8 tools/apply_bps.py build/SwordWorld2-English-{VERSION}.bps "duong-dan-ROM-Nhat.sfc" SwordWorld2-English.sfc
```

## Thay đổi

{changes}
Giữ FE nguyên cỡ trắng/bóng đen, bỏ lớp xám; HUD72px, `HP 11/MP 7`. Artwork: **Lil’ Manster translation team**.

## Kiểm tra và giới hạn

{summary} Readback0 lệch/thiếu;0 BLOCK; chín script tĩnh, round-trip, binary replay/rebuild đạt. Xem `reports/REPORT_{VERSION}.md`, `reports/runtime_validation.json`, `reports/package_validation.json` và `reports/HUMAN_QA.md`.

Chưa full playthrough/battle/ending/credits; các phần NOT_RUN và ALIGN-001/SOURCE-003 ở KNOWN_ISSUES.md. Build một lệnh theo docs/REBUILD.md.
'''
(R/'README_VI.md').write_text(readme,'utf8')
p=R/'docs/REBUILD.md';s=p.read_text('utf8');s=re.sub(r'v0\.16-guild-menu-humanQA',VERSION,s)
s=s[:re.search(r'The runtime harness (?:requires|uses)',s).start()]+f'''The runtime harness uses separately supplied private fixtures: `analysis/v17_baseline/live.srm` (SHA-1 ca7210d0abb10ee3ccfb80d356338e0d4bf5ad99) for {TOWN}, and `analysis/v16_baseline/live.srm` (SHA-1 f5ba001e59401a7e4a717a88fb83d9b3a880a9d5) for {GUILD}. They are fresh-booted on release SHA-1 {target}. No ROM/SRAM/state/WRAM dump is shipped. The runtime scripts declare CPU/economy fixtures; they never write the live save. For new runs use unused prefixes, supply the private fixture paths, and preserve dependencies between checkpoint-producing routes and consumers. The same SHA is mandatory for every state.

Run `analysis/run_v17_release_probes.py <fresh-town-prefix> <fresh-guild-prefix>` and the separate `analysis/run_v17_sales_yes.py <town-prefix> sellitemyes sellequipyes`, then `analysis/run_v17_save_no.py <guild-prefix> saveno`. Probe processes share an OS lock. Build only after all queues finish or stop at a route boundary.

Exact observed evidence is in reports/runtime_validation.json. Do not rerun historical finalizers or analysis/implement_v16.py. Binary rebuilding needs no runtime fixture. Checkpoints preserve recovery data; continue authorized work through verification and delivery.
''';p.write_text(s,'utf8')
bugs=list(csv.DictReader((R/'bugs.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
for row in bugs:
 if row['bug_id'] in [f'FIELD-{i:03d}' for i in range(50,60)]:
  row['status']='fixed';row['fix_note']=f"Verified sampled exact-ROM routes {TOWN}/{GUILD}, CRC {validation['output']['crc32']}. See runtime_validation.json and arrow/transaction assertions; full coverage not claimed."
f=(R/'bugs.tsv').open('w',encoding='utf8',newline='');w=csv.DictWriter(f,fieldnames=bugs[0],delimiter='\t');w.writeheader();w.writerows(bugs);f.close()
print(summary)
print('Exact-build report ready; package rebuild and delivery are separate gates.')
