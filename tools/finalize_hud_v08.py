"""Assert exact-build HUD regressions after reviewing v08_reviewed_images.json."""
from pathlib import Path
import csv,hashlib,json,re,struct,sys
from PIL import Image,ImageChops
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
import lean
from release import VERSION
PREFIX='v08_c6_'
SHA='2fc6577190e3549dce0fba6884bf285748c3496e'
NAMES='field stress stresswalkbase walk vertical stablepartywalk menu examine stressmenu stressreturn npcreturn7 begin items statusreturn systemreturn optionsreturn magicreturn equipmentreturn'.split()
def read(p):return json.loads((R/p).read_text('utf8'))
def write(p,data):(R/p).write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
def path(name,file):return R/f'analysis/{PREFIX}{name}/{file}'
def picture(p):return Image.open(p).convert('RGB')
def same(a,b):return ImageChops.difference(a,b).getbbox() is None
def sha(b):return hashlib.sha1(b).hexdigest()
def main():
    assert VERSION=='v0.8-hud-humanQA'
    binary=read('build/binary_validation.json')
    assert binary['output']['sha1']==SHA==sha((R/'build/SwordWorld2-English.sfc').read_bytes())
    assert all(v=='PASS' for k,v in binary['checks'].items() if k!='catalog_block') and binary['checks']['catalog_block']==0
    reviewed=read('analysis/v08_reviewed_images.json');assert set(reviewed)==set(NAMES)
    evidence=[];runs=[]
    for name in NAMES:
        tag=PREFIX+name;folder=path(name,'')
        run=read(f'analysis/{tag}/run.json');metrics=read(f'analysis/{tag}/metrics.json')
        assert run['sha1']==SHA and run['exit_code']==0
        assert metrics['frames']==run['frames_requested'] and metrics['initialized'] and metrics['overflow']==0
        assert metrics['loaded_checkpoint']==bool(run['checkpoint_input'])
        assert hashlib.sha256((folder/'probe.lua').read_bytes()).hexdigest()==run['lua_sha256']
        assert not re.search(r'error|exception|traceback|assert|failed',(folder/'log.txt').read_text('utf8',errors='replace'),re.I),tag
        assert reviewed[name] and all((folder/(x+'.png')).is_file() for x in reviewed[name])
        runs.append(dict(tag=tag,**run,metrics=metrics,observed_screenshots=reviewed[name],
            image_sha256={x:hashlib.sha256((folder/(x+'.png')).read_bytes()).hexdigest() for x in reviewed[name]}))
        files=['run.json','metrics.json','probe.lua','reader_calls.tsv','log.txt']+[x+'.png' for x in reviewed[name]]
        files += [x for x in ['controller_phases.tsv','stress.json','movement.tsv','window_calls.tsv'] if (folder/x).exists()]
        evidence.extend(f'analysis/{tag}/{f}' for f in files)
        evidence.append(f'analysis/{tag}_schedule.json')
        if (R/f'analysis/{tag}_controller.lua').exists():evidence.append(f'analysis/{tag}_controller.lua')

    rings=[]
    def ring(name,x,y,w,h):
        b=path(name,'wram.bin').read_bytes()
        def tile(x,y):return struct.unpack_from('<H',b,0x4000+2*(32*y+x))[0]
        points=[(x,y,0x2101),(x+w-1,y,0x2103),(x,y+h-1,0x2106),(x+w-1,y+h-1,0x2108)]
        points += [(xx,yy,v) for xx in range(x+1,x+w-1) for yy,v in [(y,0x2102),(y+h-1,0x2107)]]
        points += [(xx,yy,v) for yy in range(y+1,y+h-1) for xx,v in [(x,0x2104),(x+w-1,0x2105)]]
        for xx,yy,v in points:assert tile(xx,yy)==v,(name,xx,yy,hex(tile(xx,yy)),hex(v))
        rings.append(dict(route=name,rect=[x,y,w,h],tile_values=[[xx,yy,tile(xx,yy)] for xx,yy,_ in points]))
    ordinary='field walk vertical menu examine npcreturn7 items statusreturn systemreturn optionsreturn magicreturn equipmentreturn'.split()
    for name in ordinary:ring(name,22,1,9,6)
    for name in ['stress','stresswalkbase','stablepartywalk','stressmenu','stressreturn']:ring(name,22,1,9,26)
    for y in [6,13,20]:ring('begin',1,y,21,7)
    ring('begin',1,1,21,5)
    hudbox=(177,9,247,55)
    hud=picture(path('field','02500.png')).crop(hudbox)
    restored='items statusreturn systemreturn optionsreturn magicreturn equipmentreturn npcreturn7'.split()
    for name in restored:
        shot='03400.png' if name=='npcreturn7' else '02300.png'
        assert same(hud,picture(path(name,shot)).crop(hudbox)),name
    stressbox=(177,9,247,215)
    assert same(picture(path('stress','02600.png')).crop(stressbox),picture(path('stressreturn','02100.png')).crop(stressbox))
    movement=[]
    for name in ['walk','vertical','stablepartywalk']:
        box=stressbox if name=='stablepartywalk' else hudbox
        folder=path(name,'');files=sorted(folder.glob('walk-*.png'));assert len(files)==1951
        ref=picture(files[0]).crop(box);refhash=hashlib.sha256(ref.tobytes()).hexdigest()
        pixel_rows=[]
        for f in files:
            im=picture(f).crop(box);digest=hashlib.sha256(im.tobytes()).hexdigest()
            assert digest==refhash,(name,f.name,'HUD changed while walking/idle')
            pixel_rows.append(dict(frame=int(f.stem.split('-')[1]),rgb_sha256=digest,png_sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
        samples=list(csv.DictReader((folder/'movement.tsv').open(),delimiter='\t'))
        samples=[s for s in samples if 50<=int(s['frame'])<=2000]
        assert len(samples)==1951 and all(s['phase']=='0000' and s['window']=='B76D' for s in samples),name
        positions={(s['playerx'],s['playery']) for s in samples}
        assert len(positions)>=20,(name,'no meaningful movement')
        calls=[s.split('\t') for s in (folder/'window_calls.tsv').read_text().splitlines()]
        assert not any(c[1]=='81B676' for c in calls),name
        commits=[c for c in calls if c[1]=='FEB700']
        assert len(commits)>=1900 and all(225<=int(c[2])<=261 for c in commits),name
        rel=f'analysis/{PREFIX}{name}/hud_frame_hashes.json'
        write(rel,pixel_rows);evidence.append(rel)
        movement.append(dict(route=name,consecutive_frames=len(files),changed_hud_frames=0,positions=len(positions),
            opaque_hud_box=box,scanline_min=min(int(c[2]) for c in commits),scanline_max=max(int(c[2]) for c in commits)))
    # Closing a six-member portrait dialog must not expose a narrow stale slice.
    # The old c4 build failed at this precise return point; final build is clear.
    return_image=picture(path('stressreturn','01100.png'))
    # Off-map space uses the map's dark brown backdrop, not RGB black.
    # Compare with the same-height unoccluded strip at the opposite edge.
    # Any residual dialogue fill, text or border makes this comparison fail.
    backdrop=return_image.crop((0,148,8,212))
    assert set(backdrop.getdata())=={(24,16,8)}
    assert same(return_image.crop((184,148,192,212)),backdrop), 'Stale dialogue slice on return'
    alignment={}
    for name,shot in [('npcreturn7','01500.png'),('examine','01100.png')]:
        im=picture(path(name,shot));origins=[]
        for ya,yb in [(128,144),(144,160)]:
            origins.append(min(x for y in range(ya,yb) for x in range(14,60) if min(im.getpixel((x,y)))>180))
        assert origins==[16,16],(name,origins)
        alignment[name]=origins
    # Verify that this route reached an NPC script, not the examine fallback.
    npc_calls={line.split('\t')[1] for line in path('npcreturn7','reader_calls.tsv').read_text().splitlines()}
    assert {'81E89E','C4EABE','D4DE37'} <= npc_calls, 'Lauda dialogue was not reached'
    fixture=(R/'analysis/creation_v03_user_report/user-save.srm').read_bytes()
    assert sha(fixture)=='314c99ea7f6420f532249564d424c903f81eaba8'
    for name in NAMES:assert path(name,'sram.bin').read_bytes()[:8192]==fixture[:8192],name
    for name,expected in read('analysis/v08_data_safety.json').items():
        p=Path(name) if Path(name).is_absolute() else R/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==expected,('Protected input changed',name)
    stress=read(f'analysis/{PREFIX}stress/stress.json')
    assert stress['members']==6 and stress['name']=='44444' and stress['hp']==stress['mp']==44 and stress['bitmap_end']<0x23E0
    proof=dict(release_sha1=SHA,frame_one_member_pixels=[72,48],font_unchanged=True,
        movement=movement,native_rings=rings,hud_restored=restored+['stressreturn'],
        modal_return_background=dict(frame=1100,rect=[184,148,192,212],reference_rect=[0,148,8,212],rgb=[24,16,8],residual_pixels=0),
        stress=stress,dialogue_origins=alignment,record_sram_unchanged=NAMES,
        protected_clean_rom_live_save_master_unchanged=True)
    write('reports/hud_v08_assertions.json',proof)
    evidence += ['reports/hud_v08_assertions.json','analysis/v08_reviewed_images.json','analysis/run_v08_hud.py',
        'analysis/v08_movement_observer.lua','analysis/v03_reload_controller.lua','analysis/v07_field_stress.lua',
        'analysis/field_v08_user_report/oversized_hud.png']
    not_run=['full playthrough','battle/shop/ending/credits','every field message and submenu branch',
        'HP/MP above 99','Snes9x/bsnes/real hardware','English cross-audit',
        'all historical creation/Copy/Erase/save-write checks repeated on v0.8']
    write('reports/runtime_validation.json',dict(release_sha1=SHA,release_crc32=binary['output']['crc32'],
        stage='human QA candidate',emulator='Mesen 2.2.1',current_runs=runs,
        evidence_files=sorted(set(evidence)),not_run=not_run,
        notes=['Exact-release-hash evidence only; earlier failed candidates excluded.',
            'Earlier NPC attempts reached self-examine or stopped inside dialogue; only npcreturn7 is credited: actual Lauda dialogue, inn menu, goodbye and return to field.',
            'Three walking routes compare the opaque native HUD and text on every frame; transparent outer-edge pixels show the moving map by design.',
            'Six-member 44444/HP44/MP44 stress is synthetic test WRAM only.',
            'Narrow stale-dialogue slice found during testing; reveal is deferred until HUD VRAM upload completes.',
            'Native compact text in deeper submenus is outside this revision.',
            'Emulator uninitialized-memory warnings remain; pixel, tile, window and SRAM assertions supplement exit codes.']))
    bugs=lean.read_tsv(R/'bugs.tsv');cols=list(bugs[0])
    for bid,note in [('FIELD-006','Native field HUD reduced from 80x64 to 72x48 for one member; FE size/layers/advances unchanged; name/cursor and HP/MP have separate safe origins. Adjacent short notifications are 48px high.'),
        ('FIELD-007','Removed movement/idle-driven HUD hide/reveal; field NMI commits explicit window phase before HDMA enable. Modal return reveals only after HUD VRAM upload; three routes/5853 consecutive frames show no HUD pixel changes.')]:
        row=next(x for x in bugs if x['bug_id']==bid)
        row.update(status='fixed',fix_note=note+' Verified '+binary['output']['crc32'])
    lean.write_tsv(R/'bugs.tsv',bugs,cols)
    stats=lean.write_status(R,lean.load_master(R),quiet=True)
    table='\n'.join(f"| {label} | {binary[k]['size']:,} | {binary[k]['crc32']} | {binary[k]['sha1']} |" for label,k in [('ROM sạch','clean'),('ROM Anh','output'),('BPS','patch')])
    report=f'''# Báo cáo {VERSION}

Sửa FIELD-006/007: thu gọn HUD và loại bỏ tự ẩn/hiện khi đi bộ. Bản để tiếp tục human QA.

- Khung một người giảm 80×64 → 72×48 px; native bevel và palette giữ nguyên. Name x192, cursor x184; HP/MP x184. FE giữ đủ cỡ, nét trắng/bóng đen, không viền xám; Hello = 19px. Font: Lil’ Manster translation team.
- Bộ đếm đi bộ/đứng yên không còn điều khiển quét ẩn HUD. Cập nhật cửa sổ ở VBlank trước bật HDMA; sau hội thoại, chỉ hiện lại khi đã upload xong HUD. Record-screen HDMA giữ nguyên.
- Thông báo examine/no items/no magic cao 48px, cùng mép trên/dưới HUD một người. Frame trái rộng 21 tile, HUD 9 tile.

| Tệp | Byte | CRC32 | SHA-1 |
|---|---:|---|---|
{table}

## Kiểm tra đã chạy

- Binary PASS: round-trip catalog, readback 5.873/0 lệch/0 thiếu, 0 BLOCK, allocation/checksum, Python và Flips replay, từ chối ROM sai, build/BPS lặp lại giống từng byte.
- Mesen 2.2.1: {len(runs)} tuyến / {sum(x['metrics']['frames'] for x in runs):,} frame. Đi ngang, đi dọc, đổi hướng/dừng và đội sáu người: 5.853 frame liên tiếp, vùng HUD không đổi pixel; window phase giữ nguyên; commit trong VBlank.
- Mở/đóng sáu submenu; NPC Lauda/self-examine; HUD khôi phục nguyên vẹn, native border đủ bốn cạnh. Đội sáu người 44444/HP44/MP44: không tràn khung/cache. Begin vẫn giữ heading/ba slot/viền gốc.
- Khung nhỏ vẫn đủ chỗ: bộ kiểm font đo 10.000 tổ hợp HP/MP hai chữ số và tên năm ký tự. Kiểm runtime không thay thế mọi giá trị/tình huống trong game.
- Save fixture 8KiB, ROM sạch, save đang chơi và master giữ nguyên hash. ZIP không có ROM/SRAM/state/raw dump; kết quả rebuild ZIP độc lập ở reports/package_validation.json.

## Chưa chạy và hạn chế

NOT_RUN: {', '.join(not_run)}. Các chữ compact trong submenu sâu chưa chuyển hết sang FE cao; ALIGN-001/SOURCE-003 vẫn mở. Catalog {stats['done']+stats['keep']}/{stats['total']} (100%), todo/flag 0; 6 note ?, 186 WARN glossary và 131 WARN số. Chưa full playthrough.

Mở ROM dựng sẵn SwordWorld2-English.sfc; giữ basename và dùng save thường. BPS chỉ áp ROM Nhật sạch CB148365. Ảnh đã xem, hashes và assertions: runtime_validation.json và hud_v08_assertions.json.
'''
    (R/f'reports/REPORT_{VERSION}.md').write_text(report,'utf8')
    print(f'PASS v0.8: {len(runs)} reviewed routes; 5853 stable walking frames; CRC '+binary['output']['crc32'])
if __name__=='__main__':main()
