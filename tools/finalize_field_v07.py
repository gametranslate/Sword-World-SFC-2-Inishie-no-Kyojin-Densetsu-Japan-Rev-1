"""Validate the exact v0.7 runtime evidence after reviewing the named images.

Private SRAM/state/memory dumps are local assertions only, never ZIP members.
Pillow is needed for this runtime finalizer, not for the release/rebuild command.
"""
from pathlib import Path
import hashlib,json,re,struct,sys
from PIL import Image,ImageChops
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import lean
from release import VERSION
PREFIX='v07_c7_'
NAMES='field menu examine boot dice diceverify stress stressmenu stressexamine stressreturn begin npc4 items statusreturn systemreturn optionsreturn magicreturn equipmentreturn'.split()

def read(rel):return json.loads((ROOT/rel).read_text('utf8'))
def write(rel,data):(ROOT/rel).write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
def sha(b):return hashlib.sha1(b).hexdigest()
def path(name,file):return ROOT/f'analysis/{PREFIX}{name}/{file}'
def img(p):return Image.open(p).convert('RGB')
def same(a,b):return ImageChops.difference(a,b).getbbox() is None

def main():
    assert VERSION=='v0.7-field-humanQA'
    binary=read('build/binary_validation.json');digest=binary['output']['sha1'];crc=binary['output']['crc32']
    assert digest=='e734ab4c8771e157f5a641241ba2f1b9ae0b7e8d'
    assert sha((ROOT/'build/SwordWorld2-English.sfc').read_bytes())==digest
    assert binary['checks']['catalog_block']==0 and all(v=='PASS' for k,v in binary['checks'].items() if k!='catalog_block')
    reviewed=read('analysis/v07_reviewed_images.json');assert set(reviewed)==set(NAMES)
    evidence=[];runs=[]
    for name in NAMES:
        tag=PREFIX+name;folder=path(name,'')
        run=read(f'analysis/{tag}/run.json');metrics=read(f'analysis/{tag}/metrics.json')
        assert run['sha1']==digest and run['exit_code']==0
        assert metrics['frames']==run['frames_requested'] and metrics['initialized'] and metrics['overflow']==0
        assert metrics['loaded_checkpoint']==bool(run['checkpoint_input'])
        assert hashlib.sha256((folder/'probe.lua').read_bytes()).hexdigest()==run['lua_sha256']
        assert not re.search(r'error|exception|traceback|assert|failed',(folder/'log.txt').read_text('utf8',errors='replace'),re.I),tag
        assert reviewed[name] and all((folder/(x+'.png')).is_file() for x in reviewed[name])
        hashes={x:hashlib.sha256((folder/(x+'.png')).read_bytes()).hexdigest() for x in reviewed[name]}
        runs.append(dict(tag=tag,**run,metrics=metrics,observed_screenshots=reviewed[name],image_sha256=hashes))
        files=['run.json','metrics.json','probe.lua','reader_calls.tsv','log.txt']+[x+'.png' for x in reviewed[name]]
        files += [p.name for p in folder.glob('*checks.json')]
        files += [f for f in ['controller_phases.tsv','numeric_samples.tsv','palette_samples.tsv','milestones.tsv','dice-position.tsv','stress.json'] if (folder/f).exists()]
        evidence += [f'analysis/{tag}/{f}' for f in files]+[f'analysis/{tag}_schedule.json']
        if (ROOT/f'analysis/{tag}_controller.lua').exists():evidence.append(f'analysis/{tag}_controller.lua')

    dice=read(f'analysis/{PREFIX}dice/dice_checks.json')
    assert dice['rounds']==2 and dice['rolls']==20 and dice['phase']=='results'
    assert dice['palette_errors']==dice['dice_palette_errors']==0 and dice['dice_palette_samples']>=40
    background=read(f'analysis/{PREFIX}diceverify/dice_background_checks.json')
    assert background['active_rolls']==20 and background['samples']>=100 and background['background_matches']
    numeric=read(f'analysis/{PREFIX}dice/numeric_checks.json')
    assert numeric['errors']==0 and numeric['samples']>20 and numeric['source_reads']>0
    base=img(path('boot','03000.png'));rects=[]
    for x in [16,56]:
        for y in [56,88,120,152]:
            rects += [(x,y,x+40,y+8),(x,y+24,x+40,y+32),(x,y,x+8,y+32),(x+32,y,x+40,y+32)]
    manual=list(path('dice','').glob('ready-*.png'))
    manual += [path('dice',f'{f:05d}.png') for f in list(range(100,801,100))+list(range(1100,1801,100))]
    for p in manual:
        picture=img(p)
        for box in rects:assert same(base.crop(box),picture.crop(box)),(p.name,box)
        evidence.append(p.relative_to(ROOT).as_posix())
    blink=[]
    for pattern in ['ready-1-*.png','ready-2-*.png']:
        pictures=sorted(path('dice','').glob(pattern));assert len(pictures)==90
        ref=img(pictures[0]);changed=0
        for p in pictures:
            box=ImageChops.difference(ref,img(p)).getbbox()
            if box:assert box==(112,196,119,206),(p.name,box);changed+=1
        assert changed>0;blink.append(dict(pattern=pattern,frames=90,changed=changed,bbox=[112,196,119,206]))

    # Check native bevel tile identities on every side, including all corners.
    def ring(name,x,y,w,h):
        b=path(name,'wram.bin').read_bytes()
        def tile(x,y):return struct.unpack_from('<H',b,0x4000+2*(32*y+x))[0]
        for dx,dy,value in [(0,0,0x2101),(w-1,0,0x2103),(0,h-1,0x2106),(w-1,h-1,0x2108)]:
            assert tile(x+dx,y+dy)==value,(name,x+dx,y+dy,hex(tile(x+dx,y+dy)))
        for xx in range(x+1,x+w-1):assert tile(xx,y)==0x2102 and tile(xx,y+h-1)==0x2107,name
        for yy in range(y+1,y+h-1):assert tile(x,yy)==0x2104 and tile(x+w-1,yy)==0x2105,name
    ordinary=['field','menu','examine','items','statusreturn','systemreturn','optionsreturn','magicreturn','equipmentreturn']
    for name in ordinary:ring(name,21,1,10,8)
    for name in ['stress','stressmenu','stressreturn']:ring(name,21,1,10,26)
    for y in [6,13,20]:ring('begin',1,y,21,7)
    ring('begin',1,1,21,5)
    # Native left bevel's outermost pixel is transparent and shows animated map
    # pixels. Compare the opaque inner bevel and complete text area; the tile
    # identities above separately validate the entire native border.
    hudbox=(169,9,247,71)
    restored=['items','statusreturn','systemreturn','optionsreturn','magicreturn','equipmentreturn']
    hud=img(path('field','02500.png')).crop(hudbox)
    for name in restored:assert same(hud,img(path(name,'02300.png')).crop(hudbox)),name
    assert same(img(path('stress','02600.png')).crop((169,9,247,215)),img(path('stressreturn','02100.png')).crop((169,9,247,215)))
    stress=read(f'analysis/{PREFIX}stress/stress.json')
    assert stress['members']==6 and stress['name']=='44444' and stress['hp']==stress['mp']==44 and stress['bitmap_end']<0x23E0
    # Validate speaker/body origin from actually reached NPC and self-examine.
    alignment={}
    for name,shot in [('npc4','01500.png'),('examine','01100.png')]:
        picture=img(path(name,shot));origins=[]
        for ya,yb in [(128,144),(144,160)]:
            origins.append(min(x for y in range(ya,yb) for x in range(14,60) if min(picture.getpixel((x,y)))>180))
        assert origins==[16,16],(name,origins)
        alignment[name]=origins
    # Browsing/confirming examine/menus must not modify any persisted record.
    fixture=(ROOT/'analysis/creation_v03_user_report/user-save.srm').read_bytes()
    assert sha(fixture)=='314c99ea7f6420f532249564d424c903f81eaba8'
    save_names=['field','menu','examine','begin','npc4']+restored
    for name in save_names:assert path(name,'sram.bin').read_bytes()[:8192]==fixture[:8192],name
    safety=read('analysis/v07_data_safety.json')
    for name,expected in safety.items():
        p=Path(name) if Path(name).is_absolute() else ROOT/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==expected,('Protected input changed',name)

    proof=dict(release_sha1=digest,manual_bevel_images=len(manual),ready_blink=blink,
        dice=dice,dice_background=background,numeric=numeric,full_native_hud_rings=ordinary+['stress','stressmenu','stressreturn'],
        hud_restored=restored+['stressreturn'],stress=stress,dialogue_origins=alignment,
        unchanged_record_sram=save_names,clean_rom_and_live_save_unchanged=True)
    write('reports/field_v07_assertions.json',proof)
    evidence+=['reports/field_v07_assertions.json','analysis/v07_reviewed_images.json','analysis/run_v07_field.py',
        'analysis/v03_reload_controller.lua','analysis/v04_boot_controller.lua','analysis/v04_numeric_observer.lua',
        'analysis/v06_manual_observer.lua','analysis/creation_dice_checks.lua','analysis/v07_dice_background_observer.lua',
        'analysis/v07_field_stress.lua','analysis/v07_border_observer.lua']
    not_run=['full playthrough','battle/shop/ending/credits','every field message and submenu branch',
        'HP/MP above 99','Snes9x/bsnes/real hardware','English cross-audit','repeat of all historical creation Copy/Erase/save-write cases on v0.7']
    write('reports/runtime_validation.json',dict(release_sha1=digest,release_crc32=crc,stage='human QA candidate',emulator='Mesen 2.2.1',
        current_runs=runs,evidence_files=sorted(set(evidence)),not_run=not_run,
        notes=['Only exact-release-hash evidence is credited. Earlier failed candidates are excluded.',
               'The original npc3 movement schedule reached examine instead of Man on this build; npc4 was rerouted with controller input and its actual dialogue reviewed.',
               'Six-member 44444/HP44/MP44 stress uses test WRAM; ordinary routes use controller input.',
               'Private save fixture copied per ROM basename; live user save and clean ROM SHA256 unchanged.',
               'Native compact field submenus are not all converted to full-height FE in this HUD/layout revision.',
               'Uninitialized-memory warnings remain; assertions, pixel checks and save comparisons supplement exit status.']))
    bugs=lean.read_tsv(ROOT/'bugs.tsv');cols=list(bugs[0]);notes=[
        ('FIELD-001','Manual dice','Black backdrop behind dice','Native dice palette background now copies window color; 20 rolls and at least 100 active palette checks; native cells and ready blink retained.'),
        ('FIELD-002','Begin Adventure','Header not aligned to cursor','Heading at x3/y3 with other record headings; native 21-column frame and three 56px slots preserved.'),
        ('FIELD-003','Field HUD / notifications','Small font, unequal top/height, overlapping adjacent frames','Full-size FE name/HP/MP in native x21/y1/w10 HUD; 20-column left panels and 64px minimum notification height; six-member cache stress and HUD restoration passed.'),
        ('FIELD-004','NPC / self-examine dialogue','Indented dialogue body relative to speaker','Both native body origins move from x3 to x2; actual Man dialogue and self-examine pixels align at x16.'),
        ('FIELD-005','Main menu / submenus','Cursor erases Status/System/Options; columns too far right','Labels x3/x12 with cursors x2/x11; shared viewport/clear aligned; Status/Options/Equipment copy bounds adjusted and numeric source controls preserved. Six menu selections and returns checked.')]
    for bid,where,what,note in notes:
        found=next((r for r in bugs if r['bug_id']==bid),None)
        if found is None:found={k:'' for k in cols};bugs.append(found)
        found.update(bug_id=bid,build_crc32='8EBA884F',where=where,what=what,screenshot='analysis/field_v07_user_report/',status='fixed',fix_note=note+' Verified '+crc)
    lean.write_tsv(ROOT/'bugs.tsv',bugs,cols)
    stats=lean.write_status(ROOT,lean.load_master(ROOT),quiet=True)
    hashes='\n'.join(f"| {label} | {binary[k]['size']:,} | {binary[k]['crc32']} | `{binary[k]['sha1']}` |" for label,k in [('ROM sạch','clean'),('ROM Anh','output'),('BPS','patch')])
    matrix='\n'.join(f"| {r['tag']} | {r['metrics']['frames']} | PASS trong phạm vi tuyến |" for r in runs)
    report=f'''# Báo cáo {VERSION}

Sửa FIELD-001..005 theo tám ảnh QA: xúc xắc, Begin, HUD trong game, hội thoại và bố cục menu. Bản bàn giao để tiếp tục human QA.

- Xúc xắc giữ artwork gốc, nền cùng màu cửa sổ. Begin thẳng cột con trỏ. FE giữ kích thước, nét trắng/bóng đen, bỏ viền xám; Hello = 19 px. Font: Lil’ Manster translation team.
- HUD name/HP/MP dùng FE đầy đủ; native frame rộng 10 tile, phần trái 20 tile. Thông báo examine/no items/no magic cùng mép trên và chiều cao 64 px với HUD một người. Đội sáu người dùng khung 208 px; khi mở portrait dialogue thì HUD tạm ẩn và phục hồi nguyên vẹn khi đóng.
- Nội dung thoại Man và self-examine cùng x16 với tên người nói. Menu chính dành cột riêng cho con trỏ; Status/System/Options không bị xóa chữ. Đã sửa vùng copy/clear của Status, Options và Equipment sát HUD mới.

| Tệp | Byte | CRC32 | SHA-1 |
|---|---:|---|---|
{hashes}

## Kiểm tra đúng ROM bàn giao

- PASS: round-trip catalog, readback 5.873 dòng/0 lệch/0 thiếu, 0 BLOCK; checksum/vùng ghi; áp BPS bằng Python và Flips; cả hai từ chối ROM sai; build và BPS lặp lại giống từng byte.
- Mesen 2.2.1: {len(runs)} tuyến, {sum(r['metrics']['frames'] for r in runs):,} frame. Ảnh đã xem và hash nằm trong runtime_validation.json. Phép kiểm chi tiết: field_v07_assertions.json.
- Manual: hai lượt 20 roll kiểm số/white-shadow, thêm 20 roll với {background['samples']} mẫu xác nhận nền bằng cửa sổ. {len(manual)} ảnh có toàn bộ viền ô không đổi; hai chuỗi 90 frame chỉ thay đổi vùng con trỏ Create.
- Sáu mục menu được chọn; mở Items, Magic, Equipment, Status, System, Options rồi trở về. Kiểm tile viền HUD gốc và so ảnh HUD phục hồi. Synthetic stress sáu người 44444/HP44/MP44: tối đa {max(r['metrics']['max_compact_tiles'] for r in runs)}/186 tile, không overflow.
- NPC Man được tiếp cận bằng input thật trong game. Speaker/body và self-examine đều x16. Save fixture 8 KiB không thay đổi khi duyệt các tuyến; hash ROM sạch và save đang chơi của chủ dự án giữ nguyên.
- Rebuild từ ZIP chạy riêng sau đóng gói: reports/package_validation.json. ZIP không chứa ROM, SRAM, state hoặc raw memory dump.

| Tuyến | Frame | Kết quả |
|---|---:|---|
{matrix}

## Phạm vi còn lại

NOT_RUN: {', '.join(not_run)}. Các submenu field vốn dùng chữ compact chưa được chuyển toàn bộ sang FE cao trong đợt sửa HUD/bố cục này. ALIGN-001/SOURCE-003 còn mở. Catalog {stats['done']+stats['keep']}/{stats['total']} ({stats['pct']}%), todo/flag {stats['todo']}/{stats['flag']}; 6 note `?`, 186 WARN glossary, 131 WARN số. Catalog hoàn tất chưa chứng minh đủ mọi nguồn chữ trong game. Một lượt voice đã hoàn tất trước đây.

Giữ basename SwordWorld2-English.sfc và dùng save/load thường. BPS chỉ áp vào ROM Nhật sạch CB148365.
'''
    (ROOT/f'reports/REPORT_{VERSION}.md').write_text(report,'utf8')
    print(f'PASS v0.7: {len(runs)} reviewed routes; {sum(r["metrics"]["frames"] for r in runs)} frames; CRC {crc}')

if __name__=='__main__':main()
