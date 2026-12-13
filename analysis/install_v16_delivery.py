"""Install the verified v0.16 artifacts; never touch live SRAM or the clean ROM."""
from pathlib import Path
import datetime, hashlib, json, sys, zipfile, zlib

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / 'tools'))
from apply_bps import apply

VERSION = 'v0.16-guild-menu-humanQA'
def read(p): return json.loads((R / p).read_text('utf8'))
def info(b): return dict(size=len(b), sha1=hashlib.sha1(b).hexdigest(), crc32=f'{zlib.crc32(b):08X}')
def write_json(p, value): (R / p).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf8')

binary = read('build/binary_validation.json')
package = read('reports/package_validation.json')
runtime = read('reports/runtime_validation.json')
protected = read('analysis/v16_baseline/protected.json')
assert binary['version'] == VERSION
assert package['status'] == 'PASS' and package['output'] == binary['output'] and package['patch'] == binary['patch']
rom = (R / 'build/SwordWorld2-English.sfc').read_bytes()
patch_name = f'SwordWorld2-English-{VERSION}.bps'
patch = (R / 'build' / patch_name).read_bytes()
assert info(rom) == binary['output'] and info(patch) == binary['patch']
assert runtime['release_sha1'] == info(rom)['sha1']
clean_path = Path(protected['clean']['path'])
live_path = Path(protected['live']['path'])
clean_before = clean_path.read_bytes()
live_before = live_path.read_bytes()
assert info(clean_before) == binary['clean']
root_rom = R / 'SwordWorld2-English.sfc'
old_rom = root_rom.read_bytes()
backup = R / 'analysis/v16_baseline/release.sfc'
assert info(old_rom)['sha1'] == protected['release']['sha1']
assert backup.read_bytes() == old_rom
replayed = apply(clean_before, patch)
assert replayed == rom

zip_path = R / 'handoff' / f'SwordWorld2-English-{VERSION}.zip'
zip_bytes = zip_path.read_bytes()
assert len(zip_bytes) < 30*1024*1024
zip_sha = hashlib.sha256(zip_bytes).hexdigest()
assert zip_path.with_suffix('.zip.sha256').read_text('ascii').split()[0] == zip_sha
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None
    names = z.namelist()
    assert len(names) == len(set(names))
    manifest = json.loads(z.read('SHA256SUMS.json'))
    assert set(names) == set(manifest) | {'SHA256SUMS.json'}
    for name, meta in manifest.items():
        b = z.read(name)
        assert len(b) == meta['bytes'] and hashlib.sha256(b).hexdigest() == meta['sha256'], name
        assert Path(name).suffix.lower() not in {'.sfc','.smc','.srm','.sav','.state','.mss'}, name
        assert hashlib.sha1(b).hexdigest() not in {binary['clean']['sha1'], binary['output']['sha1']}, name
    assert z.read('build/' + patch_name) == patch
    assert json.loads(z.read('reports/package_validation.json')) == package
    assert json.loads(z.read('reports/runtime_validation.json')) == runtime

def atomic_install(dest, data):
    stage = dest.with_name(dest.name + '.installing')
    assert not stage.exists(), stage
    stage.write_bytes(data)
    assert stage.read_bytes() == data
    stage.replace(dest)

root_patch = R / patch_name
if root_patch.exists(): assert root_patch.read_bytes() == patch
atomic_install(root_patch, patch)
atomic_install(root_rom, rom)
assert root_rom.read_bytes() == rom == replayed
assert root_patch.read_bytes() == patch
assert clean_path.read_bytes() == clean_before
assert live_path.read_bytes() == live_before
proof = dict(status='PASS', version=VERSION,
    installed_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    output=info(rom), patch=info(patch), clean=info(clean_before),
    ready_rom=str(root_rom), ready_patch=str(root_patch), zip=str(zip_path),
    zip_bytes=len(zip_bytes), zip_sha256=zip_sha, manifest_members=len(manifest),
    root_rom_equals_build_and_replay=True, prior_root_backup=str(backup),
    runtime_routes=len(runtime['current_runs']),
    runtime_frames=sum(r['frames_requested'] for r in runtime['current_runs']),
    reviewed_screenshots=read('reports/v16_reviewed_images.json')['count'],
    protected_inputs_unchanged=True, live_save_preserved_sha1=info(live_before)['sha1'],
    live_save_matches_initial_baseline=info(live_before)['sha1']==protected['live']['sha1'])
write_json('reports/delivery_validation_v0.16.json', proof)
checkpoint = f'''# Trạng thái phát hành — v0.16

Đã hoàn tất FIELD-045..049, đóng gói và cài bản human QA. Checkpoint chỉ lưu dữ liệu phục hồi; không dừng/chờ continue. Khi nhận lỗi mới, sửa, kiểm tra và bàn giao đầy đủ.

- ROM dùng ngay: `SwordWorld2-English.sfc`; SHA-1 `{info(rom)['sha1']}`; CRC32 `{info(rom)['crc32']}`.
- Patch: `{patch_name}`; SHA-1 `{info(patch)['sha1']}`.
- ZIP: `handoff/{zip_path.name}`; {len(zip_bytes):,} bytes; SHA256 `{zip_sha}`.
- Proof: `reports/delivery_validation_v0.16.json`, `reports/package_validation.json`, `reports/guild_v16_assertions.json`.
- World map: đáy khung trái ngang HUD của bốn thành viên. Guild: FE quantity/currency/range, viền và vùng vẽ. Discard Yes/No/B và Save Yes/No/fresh boot đã kiểm. Magic/lề/con trỏ được căn lại trong phạm vi các tuyến đã xem.
- Equip: cùng fixture hai món, 31/32/32/30 → 8/6/6/6 frame. Không khẳng định mọi menu có độ trễ bằng 0.
- 28 tuyến v16j/k/l trên đúng SHA, 62.450 frame; 240 ảnh đã xem; cache tối đa 82/186 tile, overflow 0. Fixture có bốn thành viên gốc; sáu thành viên trước đây chỉ là stress test tổng hợp.
- Build/replay/rebuild từ ZIP khớp từng byte, readback 0 lệch/thiếu. Catalog 100%, todo/flag 0, năm note ?. Giữ font FE trắng/bóng đen, HUD 72px, `HP 11/MP 7`.
- Chưa full playthrough, toàn bộ battle/ending/menu, nút B tại xác nhận Save, Options persistence, HP/MP >99, emulator khác/máy thật. ALIGN-001 và SOURCE-003 còn mở; xem KNOWN_ISSUES.md.
- Save đang chơi SHA-1 `{info(live_before)['sha1']}` được giữ nguyên. Không khôi phục fixture đè save thật. ROM v0.15 đã giữ ở `analysis/v16_baseline/release.sfc` và các gói phát hành cũ được giữ lại.
- Không chạy lại finalizer/one-shot cũ, đặc biệt `analysis/implement_v16.py`. Probe tuần tự với basename mới và state cùng SHA. Không còn tác vụ đóng gói/cài v0.16 đang chờ.
'''
(R / 'CHECKPOINT_ACTIVE.md').write_text(checkpoint, encoding='utf8')
print(json.dumps(proof, ensure_ascii=False, indent=2))
