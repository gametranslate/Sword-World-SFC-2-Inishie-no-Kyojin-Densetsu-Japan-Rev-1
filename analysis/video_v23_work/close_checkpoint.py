from pathlib import Path
import hashlib,json,zipfile,sys
R=Path.cwd();W=R/'analysis/video_v23_work';E=W/'edit'
qa=json.loads((E/'verification.json').read_text('utf8'))
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
film=R/'handoff'/qa['name']
assert digest(film)==qa['sha256'] and qa['full_decode']=='PASS'
version='v0.23-battle-layout-humanQA'
archive=R/f'handoff/SwordWorld2-English-{version}.zip';sha=digest(archive)
assert sha==archive.with_suffix('.zip.sha256').read_text().split()[0]
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert all(Path(n).suffix.lower() not in {'.sfc','.smc','.srm','.mss'} for n in z.namelist())
 replay=json.loads(z.read('reports/package_validation.json'))
 assert replay['rom_identical']==replay['bps_identical']=='PASS'
 assert z.read('build/SwordWorld2-English-'+version+'.bps')==(R/f'SwordWorld2-English-{version}.bps').read_bytes()
 assert json.loads(z.read('reports/runtime_validation.json'))['release_sha1']==replay['output']['sha1']
 assert hashlib.sha1((R/'SwordWorld2-English.sfc').read_bytes()).hexdigest()==replay['output']['sha1']
 assert (R/'SwordWorld2-English.sfc').read_bytes()==(R/'build/SwordWorld2-English.sfc').read_bytes()
proc=R/'reports/video_v23_validation.json';proc.write_text(json.dumps(qa,indent=2,ensure_ascii=False),'utf8')
cp=R/'CHECKPOINT_ACTIVE.md';s=cp.read_text('utf8')
s=s.replace('ROM, BPS và gói QA dùng hậu tố `v0.23-battle-layout-humanQA` cho các tệp có số bản. Video đang dựng trong `analysis/video_v23_work/`.','ROM gốc dự án `SwordWorld2-English.sfc` đã đồng bộ với bản build. Patch và ZIP đã kiểm hash, gói ZIP đã build lại độc lập.\n\n- ZIP human QA: `handoff/'+archive.name+'`, SHA-256 `'+sha+'`.\n- Video: `handoff/'+film.name+'`, dài 20 phút 26 giây, gồm 17 phút 49 giây cảnh trận và 4 đoạn JP/ENG. SHA-256 `'+qa['sha256']+'`.\n- Đã giải mã toàn bộ 36.780 frame cùng âm thanh stereo. Dữ liệu theo chương ở `reports/video_v23_validation.json`. Dựng lại từ các take bằng `analysis/video_v23_work/render.py`.')
assert qa['sha256'] in s;cp.write_text(s,'utf8')
print(sha,qa['sha256'])

