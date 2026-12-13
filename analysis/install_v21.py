"""Install only a fully validated v21 build; preserve clean ROM and live save."""
from pathlib import Path
import sys,json,hashlib,shutil,zipfile,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'tools'))
from apply_bps import apply
from release import VERSION
assert VERSION=='v0.21-cross-audit-humanQA'
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
def info(p):
 d=p.read_bytes();return dict(bytes=len(d),sha1=hashlib.sha1(d).hexdigest(),sha256=hashlib.sha256(d).hexdigest(),crc32=f'{zlib.crc32(d):08X}')
v=read('build/binary_validation.json');p=read('reports/package_validation.json');rt=read('reports/runtime_validation.json');cfg=read('data/project.json');base=read('analysis/v21_baseline/protected.json')
assert p['status']=='PASS' and p['output']==v['output'] and p['patch']==v['patch'] and rt['release_sha1']==v['output']['sha1']
clean=R/cfg['clean_rom'];built=R/cfg['build_rom'];patch=R/f'build/SwordWorld2-English-{VERSION}.bps';archive=R/f'handoff/SwordWorld2-English-{VERSION}.zip'
for path,key in [(clean,'clean'),(built,'output'),(patch,'patch')]:assert info(path)['sha1']==v[key]['sha1']
assert apply(clean.read_bytes(),patch.read_bytes())==built.read_bytes()
with zipfile.ZipFile(archive) as bundle:
 assert bundle.testzip() is None
 for name,meta in json.loads(bundle.read('SHA256SUMS.json')).items():
  d=bundle.read(name);assert len(d)==meta['bytes'] and hashlib.sha256(d).hexdigest()==meta['sha256']
 assert bundle.read(patch.relative_to(R).as_posix())==patch.read_bytes()
 assert bundle.read('data/master.tsv')==(R/'data/master.tsv').read_bytes()
 assert bundle.read('data/glossary.tsv')==(R/'data/glossary.tsv').read_bytes()
root=R/'SwordWorld2-English.sfc';previous=info(root)
assert previous['sha256']==base['SwordWorld2-English.sfc']['sha256']
assert info(clean)['sha256']==base['clean']['sha256']
save=Path(base['live_save']['path']);before=info(save)
assert before['sha256']==base['live_save']['sha256'],'Live save changed outside this task; do not overwrite it'
pending=R/'SwordWorld2-English.pending.sfc';shutil.copyfile(built,pending);assert pending.read_bytes()==built.read_bytes();pending.replace(root)
rootpatch=R/patch.name;shutil.copyfile(patch,rootpatch)
after=info(save);assert before==after
assert root.read_bytes()==built.read_bytes()==apply(clean.read_bytes(),rootpatch.read_bytes())
proof=dict(status='PASS',version=VERSION,previous_root=previous,root=info(root),build=info(built),patch=info(rootpatch),archive=info(archive),root_build_bps_replay_identical=True,clean_unchanged=True,live_save_before=before,live_save_after=after,live_save_unchanged=True)
(R/'reports/delivery_validation_v0.21.json').write_text(json.dumps(proof,indent=2),encoding='utf8')
s=rt['summary']
(R/'CHECKPOINT_ACTIVE.md').write_text(f'''# Trạng thái phát hành — v0.21

Đã xử lý hai ZIP audit session01 từ v20, verify và áp 12 sửa qua TSV có en_old; cập nhật 2 thuật ngữ. Đã build, kiểm, đóng gói và cài root. Không còn bước bàn giao v21 đang chờ.

- ROM: SwordWorld2-English.sfc; SHA-1 {v['output']['sha1']}; CRC32 {v['output']['crc32']}.
- BPS: {rootpatch.name}; SHA-1 {v['patch']['sha1']}.
- ZIP: handoff/{archive.name}; SHA256 {proof['archive']['sha256']}.
- Claude khai báo 63 chunk; Codex kiểm 13 đề xuất, 2 KEEP và 3 dòng glossary phụ thuộc. Không xác nhận đọc lại toàn 5881 dòng. Gemini có script tự sinh done; không tính là audit độc lập.
- Sửa Bugbeard, French Marigold (4 dòng), canyon (4 dòng), Palmar the Freeman (2 dòng), c16 M00A_01E (1 dòng). M06F_018 rewrap 221px→171px. Giữ annotation ok:tokens.
- Catalog5881: done5471 keep410 todo/flag0; 0 BLOCK. Lean4 note?,5 note chứa dấu?. WARN186glossary/131number/6inconsistency.
- Bốn REVIEW còn: Roujin và placeholder M138_008/M149_00F/M16B_000. Linked Stones cần landmark; M006_00B nghi lỗi chữ JP. Xem reports/AUDIT_v21.md.
- Readback5881/0lệch/thiếu; source roundtrip5864/0byte;11static scripts;replayPython+Flips;wrongROMreject;deterministicROM/BPS;extractedZIPrebuild đạt.
- Runtime {s['routes']} tuyến/{s['frames']}frame/{s['reviewed_images']}ảnh đã xem,overflow0. 18 text fixtures từ built records; không phải natural story/selector/caller. Battle v21b command/attack/dodge/damage,HP24→20,HUD6537frame; v21a_battle sai save bị loại.
- UI v19 được giữ. Live save và ROM sạch không đổi; root=build=BPS replay. Không chạy lại historical one-shot hoặc apply v20/v21 fixes.
- NOT_RUN: fullplaythrough,mọi storybranches,ending/credits,mọi nativecaller,emulator khác/hardware;HumanfemaleBackground,ALIGN-001/SOURCE-003 còn. Chi tiết KNOWN_ISSUES.md.
''',encoding='utf8')
print(json.dumps(proof,indent=2))
