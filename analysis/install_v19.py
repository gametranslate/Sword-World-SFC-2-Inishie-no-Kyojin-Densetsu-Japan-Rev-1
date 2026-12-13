"""Install the reviewed v19 release with protected clean ROM and live SRAM."""
from pathlib import Path
import hashlib,json,shutil,sys,zipfile,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'tools'))
from release import VERSION
from apply_bps import apply
def read(p):return json.loads((R/p).read_text('utf8'))
def info(p):
 d=p.read_bytes();return dict(bytes=len(d),sha1=hashlib.sha1(d).hexdigest(),sha256=hashlib.sha256(d).hexdigest(),crc32=f'{zlib.crc32(d):08X}')
v=read('build/binary_validation.json');p=read('reports/package_validation.json');r=read('reports/runtime_validation.json')
assert VERSION=='v0.19-battle-target-ui-humanQA'
assert p['status']=='PASS' and p['output']==v['output'] and p['patch']==v['patch']
assert r['release_sha1']==v['output']['sha1']
cfg=read('data/project.json');clean=R/cfg['clean_rom'];built=R/cfg['build_rom']
patch=R/f'build/SwordWorld2-English-{VERSION}.bps';archive=R/f'handoff/SwordWorld2-English-{VERSION}.zip'
for path,key in [(clean,'clean'),(built,'output'),(patch,'patch')]:assert info(path)['sha1']==v[key]['sha1']
assert apply(clean.read_bytes(),patch.read_bytes())==built.read_bytes()
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for name,meta in json.loads(z.read('SHA256SUMS.json')).items():
  data=z.read(name);assert len(data)==meta['bytes'] and hashlib.sha256(data).hexdigest()==meta['sha256']
 assert z.read(patch.relative_to(R).as_posix())==patch.read_bytes()
protected=read('analysis/v19_baseline/protected.json');save=Path(protected['live.srm']['source']);before=info(save)
root=R/'SwordWorld2-English.sfc';old=info(root)
assert old['sha1'] in {protected['release.sfc']['sha1'],v['output']['sha1']}
assert info(R/'analysis/v19_baseline/release.sfc')['sha1']==protected['release.sfc']['sha1']
assert info(clean)['sha1']==protected['clean']['sha1']
pending=R/'SwordWorld2-English.pending.sfc';shutil.copyfile(built,pending)
assert pending.read_bytes()==built.read_bytes();pending.replace(root)
rootpatch=R/patch.name;shutil.copyfile(patch,rootpatch)
after=info(save);assert before==after
assert root.read_bytes()==built.read_bytes()==apply(clean.read_bytes(),rootpatch.read_bytes())
proof=dict(status='PASS',version=VERSION,previous_root=old,root=info(root),build=info(built),patch=info(rootpatch),archive=info(archive),root_build_bps_replay_identical=True,clean=info(clean),live_save_before=before,live_save_after=after,live_save_unchanged=True,live_save_matches_session_baseline=before['sha1']==protected['live.srm']['sha1'],baseline_preserved=True)
(R/'reports/delivery_validation_v0.19.json').write_text(json.dumps(proof,indent=2),'utf8')
s=r['summary']
(R/'CHECKPOINT_ACTIVE.md').write_text(f'''# Trạng thái phát hành — v0.19

Đã sửa FIELD-066..073, CREATE-027; bàn giao human QA. Không còn bước build/đóng gói/cài v19 đang chờ.

- ROM dùng ngay: SwordWorld2-English.sfc; SHA-1 {v['output']['sha1']}; CRC32 {v['output']['crc32']}.
- BPS: {rootpatch.name}; SHA-1 {v['patch']['sha1']}.
- ZIP: handoff/{archive.name}; SHA256 {proof['archive']['sha256']}.
- {s['routes']} tuyến, {s['frames']} frame, {s['reviewed_images']} ảnh đã xem; cache {s['max_compact_tiles']}/186, overflow0, chỉ đúng SHA phát hành.
- Căn spell/equipment; target FE72px; viền temple/giá Holy Water; tên portrait FE; attack đầy đủ, log tránh HUD và HP/MP hiện suốt trận; wipe toàn UI gồm slot đang chọn/HUD. Wipe176px v18 đã bị thay thế theo yêu cầu mới.
- Enchant/Holy Weapon qua input thật; battle/shop qua CPU fixture; engine battle chọn lệnh/ra đòn/né và HP24→13; 6537frame không ẩn HUD. Damage17 và dodge hiện đúng ở thông báo kế tiếp; không đổi tính toán.
- History33 commit/30slot, mọi index/exit/reopen/append; save/reload SRAM64KiB giữ tiền7654/equip012A.
- Readback5881/0lệch/thiếu, roundtrip5864/0byte,11static scripts, replayPython+Flips, wrongROMreject, deterministicROM/BPS, extractedZIPrebuild đạt.
- Live save trước/sau cài giống nhau {before['sha1']}; khớp baseline phiên: {proof['live_save_matches_session_baseline']}. Không ghi fixture lên live save.
- Chưa fullplaythrough/naturalcomprehensivebattle/ending/credits/emulator khác/hardware. Xem REPORT và KNOWN_ISSUES cho NOT_RUN. Không gán bằng chứng v18 thành PASS v19.
- Build tools/release.py. Probe prefix mới/state đúng SHA; không build khi queue còn copy ROM. Không chạy one-shot/historicalfinalizers.
''','utf8')
print(json.dumps(proof,indent=2))
