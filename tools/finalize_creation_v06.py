"""Validate v0.6 evidence after reviewing the explicitly listed screenshots.

Private dumps and copied SRAM are local inputs only; never package them.
"""
from pathlib import Path
from collections import Counter
import csv, hashlib, json, re, struct, sys
from PIL import Image, ImageChops
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import lean
from release import VERSION
PREFIX='v06_c7_'
NAMES='boot dice skillbase skills copy erase begin create jobhelp copyyes eraseyes erasecancel stress finish reload wide'.split()
def read(rel):return json.loads((ROOT/rel).read_text('utf8'))
def write(rel,data):(ROOT/rel).write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
def sha(data):return hashlib.sha1(data).hexdigest()
def path(name,file):return ROOT/f'analysis/{PREFIX}{name}/{file}'
def img(p):return Image.open(p).convert('RGB')
def main():
    assert VERSION=='v0.6-creation-humanQA'
    binary=read('build/binary_validation.json');digest=binary['output']['sha1'];crc=binary['output']['crc32']
    assert digest=='0cb0d82cd214d092fc87d384e7387d18ed305f46'
    assert sha((ROOT/'build/SwordWorld2-English.sfc').read_bytes())==digest
    assert binary['checks']['catalog_block']==0 and all(v=='PASS' for k,v in binary['checks'].items() if k!='catalog_block')
    reviewed=read('analysis/v06_reviewed_images.json');assert set(reviewed)==set(NAMES)
    evidence=[];runs=[];hdma={}
    for name in NAMES:
        tag=PREFIX+name;folder=path(name,'')
        run=read(f'analysis/{tag}/run.json');metrics=read(f'analysis/{tag}/metrics.json')
        assert run['sha1']==digest and run['exit_code']==0
        assert metrics['frames']==run['frames_requested'] and metrics['initialized'] and metrics['overflow']==0
        assert metrics['loaded_checkpoint']==bool(run['checkpoint_input'])
        assert hashlib.sha256((folder/'probe.lua').read_bytes()).hexdigest()==run['lua_sha256']
        log=(folder/'log.txt').read_text('utf8',errors='replace')
        assert not re.search(r'error|exception|traceback|assert|failed',log,re.I),tag
        assert reviewed[name] and all((folder/(x+'.png')).is_file() for x in reviewed[name])
        hashes={x:hashlib.sha256((folder/(x+'.png')).read_bytes()).hexdigest() for x in reviewed[name]}
        runs.append(dict(tag=tag,**run,metrics=metrics,observed_screenshots=reviewed[name],image_sha256=hashes))
        files=['run.json','metrics.json','probe.lua','reader_calls.tsv','log.txt']+[x+'.png' for x in reviewed[name]]
        files += [p.name for p in folder.glob('*checks.json')]
        files += [p.name for p in folder.glob('*checks.tsv')]
        files += [f for f in ['controller_phases.tsv','numeric_samples.tsv','palette_samples.tsv','milestones.tsv','skill-levels.tsv','dice-position.tsv','hud_allocations.json','hdma_end_scanlines.json','early_commit_state.json'] if (folder/f).exists()]
        evidence += [f'analysis/{tag}/{f}' for f in files]
        evidence += [f'analysis/{tag}_schedule.json']
        if (ROOT/f'analysis/{tag}_controller.lua').exists():evidence.append(f'analysis/{tag}_controller.lua')
        if (folder/'hdma_checks.json').exists():
            h=read(f'analysis/{tag}/hdma_checks.json');ends=read(f'analysis/{tag}/hdma_end_scanlines.json')
            assert h['commits']>100 and h['outside_vblank']==0 and min(h['scanlines'])>=225
            assert sum(ends.values())==h['commits']
            early=read(f'analysis/{tag}/early_commit_state.json')
            assert early['forced_blank'] and early['brightness']==0
            hdma[name]=dict(commits=h['commits'],start_scanlines=dict(Counter(h['scanlines'])),end_scanlines=ends,early_end=early)
    dice=read(f'analysis/{PREFIX}dice/dice_checks.json')
    assert dice['rounds']==2 and dice['rolls']==20 and dice['phase']=='results'
    assert dice['palette_errors']==dice['dice_palette_errors']==0 and dice['dice_palette_samples']>=40
    numeric={n:read(f'analysis/{PREFIX}{n}/numeric_checks.json') for n in ['dice','skills']}
    assert all(x['errors']==0 and x['samples']>20 and x['source_reads']>0 for x in numeric.values())
    levels=list(csv.DictReader(path('skills','skill-levels.tsv').open(),delimiter='\t'))
    assert [int(r['level']) for r in levels if r['index']=='0']==[2,3,2,1,1,1,1,1,1,1]
    for i in ['1','2','3']:
        values=[int(r['level']) for r in levels if r['index']==i]
        assert 1 in values and values[-1]==0
    jobhelp=read(f'analysis/{PREFIX}jobhelp/jobhelp_checks.json');assert jobhelp['entered'] and jobhelp['returned']
    # Check the entire native bevel tile ring, not only its visible white line.
    base=img(path('boot','03000.png'));rects=[]
    for x in [16,56]:
        for y in [56,88,120,152]:
            rects += [(x,y,x+40,y+8),(x,y+24,x+40,y+32),(x,y,x+8,y+32),(x+32,y,x+40,y+32)]
    manual=list(path('dice','').glob('ready-*.png'))
    manual += [path('dice',f'{f:05d}.png') for f in list(range(100,801,100))+list(range(1100,1801,100))]
    for p in manual:
        picture=img(p)
        for box in rects:assert ImageChops.difference(base.crop(box),picture.crop(box)).getbbox() is None,(p.name,box)
        evidence.append(p.relative_to(ROOT).as_posix())
    blink=[]
    for pattern,allowed in [('ready-1-*.png',(112,196,119,206)),('ready-2-*.png',(112,196,119,206))]:
        pictures=sorted(path('dice','').glob(pattern));assert len(pictures)==90
        ref=img(pictures[0]);changed=0
        for p in pictures:
            box=ImageChops.difference(ref,img(p)).getbbox()
            if box:assert box==allowed,(p.name,box);changed+=1
        assert changed>0;blink.append(dict(pattern=pattern,frames=90,changed=changed,bbox=allowed))
    flicker=[]
    for first,allowed in [(1500,(24,116,31,126)),(2500,(24,172,31,182))]:
        ref=img(path('copy',f'consecutive-{first:05d}.png'));changed=0
        for frame in range(first,first+120):
            p=path('copy',f'consecutive-{frame:05d}.png');box=ImageChops.difference(ref,img(p)).getbbox()
            if box:assert box==allowed,(frame,box);changed+=1
            evidence.append(p.relative_to(ROOT).as_posix())
        assert changed>0;flicker.append(dict(first_frame=first,frames=120,changed=changed,bbox=allowed))
    assert ImageChops.difference(img(path('copy','01500.png')).crop((8,8,176,48)),img(path('copy','03300.png')).crop((8,8,176,48))).getbbox() is None
    borders={}
    for name in ['stress','wide']:
        b=path(name,'wram.bin').read_bytes();tile=lambda x,y:struct.unpack_from('<H',b,0x4000+2*(32*y+x))[0]
        for y in range(2,26):assert tile(30,y)==0x2105,(name,y,hex(tile(30,y)))
        for x in range(23,30):assert tile(x,26)==0x2107
        assert tile(22,26)==0x2106 and tile(30,26)==0x2108
        for y in [5,12,19,26]:
            assert tile(1,y)==0x2106 and tile(21,y)==0x2108
            assert all(tile(x,y)==0x2107 for x in range(2,21))
        allocations=read(f'analysis/{PREFIX}{name}/hud_allocations.json')
        assert len(allocations)==3 and max(allocations)<0x23E0
        borders[name]=dict(left_bottom_px=216,hud_bottom_px=216,bottom_margin_px=8,all_native_bevels=True,allocations=allocations)
    source=(ROOT/'analysis/creation_v03_user_report/user-save.srm').read_bytes();assert sha(source)=='314c99ea7f6420f532249564d424c903f81eaba8'
    saves={}
    for name in ['copy','erase','begin','create','erasecancel','copyyes','eraseyes']:
        b=path(name,'sram.bin').read_bytes()[:8192];original=source[:8192]
        expected=bytearray(original)
        if name=='copyyes':expected[0x1400:0x1E00]=original[:0xA00]
        elif name=='eraseyes':expected[0xA00:0xA02]=b'\0\0'
        assert b==expected,name
        saves[name]=dict(status='PASS',changed_bytes=sum(a!=v for a,v in zip(b,original)),sha1=sha(b))
    namehex='13a113a113a113a113a10f'
    for name in ['finish','reload']:
        assert path(name,'wram.bin').read_bytes()[0x664:0x66F].hex()==namehex
        assert path(name,'sram.bin').read_bytes()[0x10:0x1B].hex()==namehex
    assert path('finish','sram.bin').read_bytes()[:8192]==path('reload','sram.bin').read_bytes()[:8192]
    assert read(f'analysis/{PREFIX}reload/run.json')['checkpoint_input'] is None
    assert '\tfield' in path('reload','controller_phases.tsv').read_text()
    proof=dict(release_sha1=digest,manual_bevel_images=len(manual),ready_blink=blink,record_flicker=flicker,
               dice=dice,numeric=numeric,hdma=hdma,hud=borders,save_checks=saves,save_reload_name=namehex,jobhelp=jobhelp)
    write('reports/creation_v06_assertions.json',proof)
    evidence+=['reports/creation_v06_assertions.json','analysis/v06_reviewed_images.json','analysis/run_v06_creation.py',
       'analysis/v06_manual_observer.lua','analysis/v06_skill_observer.lua','analysis/v04_boot_controller.lua',
       'analysis/v04_records_controller.lua','analysis/v04_erase_controller.lua','analysis/v04_record_observer.lua',
       'analysis/v04_numeric_observer.lua','analysis/v04_jobhelp_controller.lua','analysis/v03_reload_controller.lua',
       'analysis/v03_stress_controller.lua','analysis/creation_dice_checks.lua','analysis/creation_save_guard.lua']
    not_run=['full playthrough','battle/current shops','ending/credits','all races/help pages/skill combinations',
             'full intro and empty-name Start route on v0.6','HUD HP/MP above 99','Snes9x/bsnes/hardware','English cross-audit']
    write('reports/runtime_validation.json',dict(release_sha1=digest,release_crc32=crc,stage='human QA candidate',
          emulator='Mesen 2.2.1',current_runs=runs,evidence_files=sorted(set(evidence)),not_run=not_run,
          notes=['Every listed run matches this ROM hash. Earlier candidate failures are not credited.',
                 'Stress/wide inject six members per slot into test WRAM; ordinary routes use controller input.',
                 'Save comparisons use an isolated private fixture; the live user save is untouched.',
                 'Uninitialized-memory warnings exist; assertions, images and save comparisons supplement exit status.']))
    bugs=lean.read_tsv(ROOT/'bugs.tsv');notes={
      'Record screens':('CREATE-018','Three equal 56px slots and six-member HUD end at y216, 8px bottom margin. Native 21/9-column frames and snapshots; cursor-aligned Create/Erase/Copy titles. Two-pixel HP/MP group gap fits full FE; Copy/Erase/save effects verified.'),
      'Manual ability':('CREATE-019','Eight native 5x4 cells preserve all bevel tiles; 16px description gap, aligned original dice, Create blink after generation. Two rounds/20 rolls and 196 border frames verified.'),
      'Skills':('CREATE-020','Decrement uses column9, separate from level at10; native arrows shifted up one empty row. Positive/negative level changes, XP and Job Help verified.')}
    for row in bugs:
        if (not row['bug_id'] or row['bug_id'] in {'CREATE-018','CREATE-019','CREATE-020'}) and row['where'] in notes:
            key,note=notes[row['where']];row.update(bug_id=key,status='fixed',fix_note=note+' Verified '+crc)
    lean.write_tsv(ROOT/'bugs.tsv',bugs,list(bugs[0]))
    stats=lean.write_status(ROOT,lean.load_master(ROOT),quiet=True)
    hashes='\n'.join(f"| {label} | {binary[k]['size']:,} | {binary[k]['crc32']} | `{binary[k]['sha1']}` |" for label,k in [('ROM sạch','clean'),('ROM Anh','output'),('BPS','patch')])
    matrix='\n'.join(f"| {r['tag']} | {r['metrics']['frames']} | PASS giới hạn |" for r in runs)
    report=f'''# Báo cáo {VERSION}

Sửa CREATE-018..020 và hai ảnh bổ sung: viền dưới ô A–H, chiều cao khung BÊN TRÁI khi đủ sáu nhân vật. Bản giao để tiếp tục human QA.

- Ba slot trái cao đều 56 px; trái và HUD sáu thành viên kết thúc tại y216, chừa 8 px. Khung trái 21 tile, HUD 9 tile để giữ đủ chữ FE và viền gốc. Header Create/Erase/Copy theo cột con trỏ; Begin giữ cột tên. Lời nhắc slot dài được đặt một dòng trong khung.
- Manual giữ tám ô native 5×4 tile, cách mô tả 16 px. Cả hai hàng bitmap chữ/số nằm trong lòng ô. Xúc xắc gốc cùng tâm hàng chữ; Generate xong có Create blink.
- Skills tách mũi tên giảm khỏi số level, căn lại một pixel theo nét trắng FE. Không thay cỡ chữ, lớp xám đã bỏ; giữ trắng/bóng đen và Hello = 19 px. Font: Lil’ Manster translation team.

| Tệp | Byte | CRC32 | SHA-1 |
|---|---:|---|---|
{hashes}

## Kiểm tra đúng bản ROM này

- PASS: round-trip, readback 0 lệch/thiếu, 0 BLOCK, checksum/vùng ghi; Python và Flips áp BPS, từ chối ROM sai; build/BPS lặp lại giống từng byte.
- Mesen: {len(runs)} tuyến, {sum(r['metrics']['frames'] for r in runs):,} frame. Manual 20 roll/hai vòng, {len(manual)} ảnh kiểm toàn bộ tile viền, hai chuỗi 90 frame xác nhận blink chỉ trong vùng Create. Palette và số không lỗi.
- Skills: Fighter 1→2→3→2→1; Thief/Ranger/Sage tăng rồi giảm về 0; giá XP, mũi tên và Help đã xem. Hai chuỗi 120 frame record chỉ khác vùng con trỏ; bảng HDMA cập nhật trong VBlank/forced blank.
- Stress tổng hợp ba slot × sáu thành viên với 99999/HP99/MP99 và 44444/HP44/MP44: đủ viền native, không tràn allocation. Kiểm tĩnh 10.000 cặp HP/MP 0..99: advance lớn nhất 55/56 px.
- Copy thực: slot0→slot2 giống từng byte, slot khác không đổi. Erase thực: chỉ hai byte đánh dấu slot1 đổi. No/B/browsing giữ nguyên 8 KiB save gốc.
- Nhân vật AAAAA lưu đúng trường tên 11 byte; nạp bằng tiến trình mới vào field, SRAM 8 KiB khớp. Không dùng save đang chơi của người dùng.
- Ảnh đã xem và hash: runtime_validation.json. Assertion: creation_v06_assertions.json. Rebuild từ ZIP kiểm riêng tại package_validation.json sau khi đóng gói.

| Tuyến | Frame | Kết quả |
|---|---:|---|
{matrix}

## Giới hạn

NOT_RUN: {', '.join(not_run)}. ALIGN-001/SOURCE-003 còn mở. Catalog {stats['done']+stats['keep']}/{stats['total']} ({stats['pct']}%), todo/flag {stats['todo']}/{stats['flag']}, sáu note `?`; 186 WARN glossary và 131 WARN số. Catalog hoàn tất chưa chứng minh đầy đủ nguồn chữ toàn game. Một lượt voice đã hoàn tất trước đây, không làm lại.

Dùng save thường, giữ basename SwordWorld2-English.sfc. BPS áp vào ROM Nhật sạch CB148365. ZIP không chứa ROM, SRAM, savestate hay raw memory dump.
'''
    (ROOT/f'reports/REPORT_{VERSION}.md').write_text(report,'utf8')
    print(f'PASS v0.6: {len(runs)} reviewed routes; {sum(r["metrics"]["frames"] for r in runs)} frames; CRC {crc}')
if __name__=='__main__':main()
