"""Install the validated v18 candidate, never restore a fixture over live SRAM."""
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
assert VERSION=='v0.18-history-creation-humanQA'
assert package['status']=='PASS' and package['output']==v['output'] and package['patch']==v['patch']
assert runtime['release_sha1']==v['output']['sha1']
cfg=read('data/project.json');clean=R/cfg['clean_rom'];built=R/cfg['build_rom']
patch=R/f'build/SwordWorld2-English-{VERSION}.bps';archive=R/f'handoff/SwordWorld2-English-{VERSION}.zip'
for path,key in [(clean,'clean'),(built,'output'),(patch,'patch')]:assert info(path)['sha1']==v[key]['sha1']
assert apply(clean.read_bytes(),patch.read_bytes())==built.read_bytes()
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 manifest=json.loads(z.read('SHA256SUMS.json'))
 for name,meta in manifest.items():
  data=z.read(name);assert len(data)==meta['bytes'] and hashlib.sha256(data).hexdigest()==meta['sha256']
 assert z.read(patch.relative_to(R).as_posix())==patch.read_bytes()
protected=read('analysis/v18_baseline/protected.json')
save=Path(protected['live.srm']['source']);before=info(save)
rootrom=R/'SwordWorld2-English.sfc';old=info(rootrom)
assert old['sha1'] in {protected['release.sfc']['sha1'],v['output']['sha1']},'Unexpected root ROM; preserve before installation.'
assert info(R/'analysis/v18_baseline/release.sfc')['sha1']==protected['release.sfc']['sha1']
assert info(clean)['sha1']==protected['clean']['sha1']
pending=R/'SwordWorld2-English.pending.sfc';shutil.copyfile(built,pending)
assert pending.read_bytes()==built.read_bytes();pending.replace(rootrom)
rootpatch=R/patch.name;shutil.copyfile(patch,rootpatch)
after=info(save);assert before==after
assert rootrom.read_bytes()==built.read_bytes()==apply(clean.read_bytes(),rootpatch.read_bytes())
proof=dict(status='PASS',version=VERSION,previous_root=old,root=info(rootrom),build=info(built),patch=info(rootpatch),archive=info(archive),root_build_bps_replay_identical=True,clean=info(clean),live_save_before=before,live_save_after=after,live_save_unchanged=True,live_save_matches_session_baseline=before['sha1']==protected['live.srm']['sha1'],baseline_preserved=True)
(R/'reports/delivery_validation_v0.18.json').write_text(json.dumps(proof,indent=2),'utf8')
s=runtime['summary']
(R/'CHECKPOINT_ACTIVE.md').write_text(f'''# Trạng thái phát hành — v0.18

Đã sửa FIELD-060..065, CREATE-025..026, kiểm và giao human QA. Checkpoint chỉ để khôi phục, không phải yêu cầu dừng/chờ continue.

- ROM dùng ngay: SwordWorld2-English.sfc; SHA-1 {v['output']['sha1']}; CRC32 {v['output']['crc32']}.
- Patch: {rootpatch.name}; SHA-1 {v['patch']['sha1']}.
- ZIP: handoff/{archive.name}; SHA256 {proof['archive']['sha256']}.
- Proof: reports/delivery_validation_v0.18.json, package_validation.json, runtime_validation.json, v18_assertions.json, v18_reviewed_images.json.
- {s['routes']} tuyến, {s['frames']} frame, {s['reviewed_images']} ảnh đã xem; cache {s['max_compact_tiles']}/186, overflow 0. Chỉ exact-final SHA.
- Lựa chọn thoại có gutter riêng; Thief's Wisdom/currency; cột shop/icon; mô tả Magic; History 30×1024 byte, staging SRAM riêng; wipe176px; Money không-Background cùng dòng.
- 12 nhánh sex/race, 2 vòng mỗi nhánh: Human và Half-Elf Human-raised có Background ở cả hai giới tính. Human female mất Background chưa tái hiện; không đổi điều kiện native.
- History: 2 thoại thật đầy đủ qua fixture, 33 commit tổng hợp giữ đúng 30 slot, cuộn đủ0..29, exit/reopen/append. 8KiB savegame nguyên vẹn; save/restart kiểm tiền7654/equipment012A.
- Catalog5881/5881, todo/flag0,5note?. Readback0lệch/thiếu, roundtrip,10static scripts,replayPython+Flips,wrongROMreject,deterministicROM/BPS,rebuildZIP đạt.
- Live save trước/sau cài giống nhau: SHA-1 {before['sha1']}; khớp baseline phiên: {proof['live_save_matches_session_baseline']}. Không khôi phục fixture lên live save.
- Chưa fullplaythrough/comprehensivebattle/ending/credits, History 30records qua story tự nhiên, mọiCopy/Erase, Optionspersistence,HP/MP>99runtime,emulator khác/hardware. ALIGN-001/SOURCE-003 còn mở.
- Không chạy historicalfinalizers/one-shot: analysis/implement_v16.py, analysis/prepare_v18_sources.py. Build tools/release.py; probe prefix mới/state cùng SHA/OSlock. Không build khi queue còn có thể copy ROM. Không còn bước cài/đóng gói v18 đang chờ.
''','utf8')
print(json.dumps(proof,indent=2))
