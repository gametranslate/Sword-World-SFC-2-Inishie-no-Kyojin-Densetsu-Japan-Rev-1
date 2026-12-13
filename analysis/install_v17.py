"""Install only a validated v0.17 package; preserve the live SRAM and baseline."""
from pathlib import Path
import hashlib,json,shutil,sys,zipfile,zlib
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
from apply_bps import apply
from release import VERSION
def read(p):return json.loads((R/p).read_text('utf8'))
def info(p):
 d=p.read_bytes();return dict(bytes=len(d),sha1=hashlib.sha1(d).hexdigest(),sha256=hashlib.sha256(d).hexdigest(),crc32=f'{zlib.crc32(d):08X}')
v=read('build/binary_validation.json');package=read('reports/package_validation.json');runtime=read('reports/runtime_validation.json')
assert package['status']=='PASS' and package['output']==v['output'] and package['patch']==v['patch']
assert runtime['release_sha1']==v['output']['sha1']
cfg=read('data/project.json');clean=R/cfg['clean_rom'];built=R/cfg['build_rom']
patch=R/f'build/SwordWorld2-English-{VERSION}.bps';archive=R/f'handoff/SwordWorld2-English-{VERSION}.zip'
assert info(clean)['sha1']==v['clean']['sha1'] and info(built)['sha1']==v['output']['sha1'] and info(patch)['sha1']==v['patch']['sha1']
assert apply(clean.read_bytes(),patch.read_bytes())==built.read_bytes()
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 manifest=json.loads(z.read('SHA256SUMS.json'))
 for name,meta in manifest.items():
  data=z.read(name);assert len(data)==meta['bytes'] and hashlib.sha256(data).hexdigest()==meta['sha256']
 assert z.read(patch.relative_to(R).as_posix())==patch.read_bytes()
protected=read('analysis/v17_baseline/protected.json')
save=Path(protected['live.srm']['source']);before=info(save)
rootrom=R/'SwordWorld2-English.sfc';old=info(rootrom)
assert old['sha1'] in {protected['release.sfc']['sha1'],v['output']['sha1']},'Unexpected root ROM; preserve it before installation.'
assert info(R/'analysis/v17_baseline/release.sfc')['sha1']==protected['release.sfc']['sha1']
pending=R/'SwordWorld2-English.pending.sfc';shutil.copyfile(built,pending)
assert pending.read_bytes()==built.read_bytes();pending.replace(rootrom)
rootpatch=R/patch.name;shutil.copyfile(patch,rootpatch)
after=info(save);assert before==after
assert rootrom.read_bytes()==built.read_bytes()==apply(clean.read_bytes(),rootpatch.read_bytes())
proof=dict(status='PASS',version=VERSION,previous_root=old,root=info(rootrom),build=info(built),patch=info(rootpatch),archive=info(archive),root_build_bps_replay_identical=True,clean=info(clean),live_save_before=before,live_save_after=after,live_save_unchanged=True,live_save_matches_session_baseline=before['sha1']==protected['live.srm']['sha1'],baseline_preserved=True)
(R/'reports/delivery_validation_v0.17.json').write_text(json.dumps(proof,indent=2),'utf8')
s=runtime['summary']
(R/'CHECKPOINT_ACTIVE.md').write_text(f'''# Trạng thái phát hành — v0.17

Đã sửa FIELD-050..059, kiểm và bàn giao human QA. Checkpoint chỉ lưu dữ liệu phục hồi, không phải yêu cầu dừng/chờ continue.

- ROM dùng ngay: SwordWorld2-English.sfc; SHA-1 {v['output']['sha1']}; CRC32 {v['output']['crc32']}.
- Patch: {rootpatch.name}; SHA-1 {v['patch']['sha1']}.
- ZIP: handoff/{archive.name}; SHA256 {proof['archive']['sha256']}.
- Proof: reports/delivery_validation_v0.17.json, package_validation.json, runtime_validation.json, arrow_v17_assertions.json, transactions_v17_assertions.json.
- {s['routes']} tuyến, {s['frames']} frame, {s['reviewed_images']} ảnh đã xem; cache{s['max_compact_tiles']}/186, overflow0. Exact-final SHA only. Shops dùng CPU fixture; Guild dùng private SRAM cũ fresh boot trên ROM mới.
- Enchant arrows nâng4px, giữ nguyên silhouette, centered với FE digits; tăng/giảm/chuyển dòng/Back đã kiểm. Bổ sung sửa category/range/Bow/scroll/Items/History/mua-bán/thông báo và sale quantity/cache.
- Catalog5881/5881, todo/flag0,5note?. Readback0lệch/thiếu, roundtrip,9static suites, replay Python+Flips, wrong-ROM rejection, deterministic ROM/BPS và rebuild từ ZIP đạt.
- Save đang chơi trước/sau cài giống nhau: SHA-1 {before['sha1']}. Không khôi phục fixture đè save thật. Baselinev0.16 và patch/ZIP cũ được giữ.
- Chưa fullplaythrough, comprehensivebattle/ending/credits, History có nội dung dài, Options persistence, mọi Copy/Erase, HP/MP>99runtime, emulator khác/máy thật. ALIGN-001 và SOURCE-003 còn mở; xem KNOWN_ISSUES.md.
- Không chạy historicalfinalizers/one-shot, đặc biệt analysis/implement_v16.py. Build bằng tools/release.py; probe cần prefix mới, state cùng SHA và OSlock. Không còn bước đóng gói/cài v0.17 đang chờ.
''','utf8')
print(json.dumps(proof,indent=2))
