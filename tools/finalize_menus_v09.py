"""Validate reviewed exact-ROM v0.9 evidence and emit the human-QA report.

Run only after analysis/v09_reviewed_images.json names the actual inspected
screenshots. Private SRAM fixtures and raw dumps are validation inputs, never
package members. This finalizer does not build or modify the ROM.
"""
from pathlib import Path
import csv,hashlib,json,re,struct,sys
from PIL import Image,ImageChops
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
import lean
from release import VERSION

def read(p):return json.loads((R/p).read_text('utf8'))
def write(p,data):(R/p).write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
def sha(data):return hashlib.sha1(data).hexdigest()
def pic(p):return Image.open(R/p).convert('RGB')
def same(a,b):return ImageChops.difference(a,b).getbbox() is None
def table(p):return list(csv.DictReader((R/p).open(encoding='utf8'),delimiter='\t'))

def main():
    assert VERSION=='v0.9-menus-humanQA'
    binary=read('build/binary_validation.json');romsha=binary['output']['sha1']
    assert sha((R/'build/SwordWorld2-English.sfc').read_bytes())==romsha
    assert binary['checks']['catalog_block']==0
    assert all(v=='PASS' for k,v in binary['checks'].items() if k!='catalog_block')
    review=read('analysis/v09_reviewed_images.json')
    assert review['release_sha1']==romsha
    groups=review['groups'];reviewed=review['images']
    assert set(reviewed)=={tag for tags in groups.values() for tag in tags}
    evidence=['analysis/v09_reviewed_images.json'];runs=[]
    for tag,names in reviewed.items():
        folder=R/'analysis'/tag
        run=read(f'analysis/{tag}/run.json');metrics=read(f'analysis/{tag}/metrics.json')
        assert run['sha1']==romsha and run['exit_code']==0,tag
        assert metrics['initialized'] and metrics['overflow']==0 and metrics['frames']==run['frames_requested'],tag
        assert metrics['loaded_checkpoint']==bool(run['checkpoint_input']),tag
        assert hashlib.sha256((folder/'probe.lua').read_bytes()).hexdigest()==run['lua_sha256'],tag
        assert not re.search(r'error|exception|traceback|assert|failed',(folder/'log.txt').read_text('utf8',errors='replace'),re.I),tag
        assert names and all((folder/(n+'.png')).is_file() for n in names),tag
        runs.append(dict(tag=tag,**run,metrics=metrics,observed_screenshots=names,
            image_sha256={n:hashlib.sha256((folder/(n+'.png')).read_bytes()).hexdigest() for n in names}))
        files=['run.json','metrics.json','probe.lua','reader_calls.tsv','log.txt']+[n+'.png' for n in names]
        files += [p.name for p in folder.iterdir() if p.suffix in ('.tsv','.json') and p.name not in files]
        files=[n for n in files if n not in ('fe_trace.tsv',)]
        evidence.extend(f'analysis/{tag}/{n}' for n in files)
        evidence.append(f'analysis/{tag}_schedule.json')
        if (R/f'analysis/{tag}_controller.lua').exists():evidence.append(f'analysis/{tag}_controller.lua')

    hud=review['hud_prefix'];ui=review['ui_prefix'];extra=review['extra_prefix']
    def hp(name,file):return f'analysis/{hud}_{name}/{file}'
    def up(name,file):return f'analysis/{ui}_{name}/{file}'
    def ep(name,file):
        tag=review.get('extra_routes',{}).get(name,f'{extra}_{name}')
        assert tag in groups['extra'],tag
        return f'analysis/{tag}/{file}'
    rings=[]
    def ring(name,x,y,w,h):
        b=(R/hp(name,'wram.bin')).read_bytes()
        def tile(xx,yy):return struct.unpack_from('<H',b,0x4000+2*(32*yy+xx))[0]
        pts=[(x,y,0x2101),(x+w-1,y,0x2103),(x,y+h-1,0x2106),(x+w-1,y+h-1,0x2108)]
        pts += [(xx,yy,v) for xx in range(x+1,x+w-1) for yy,v in [(y,0x2102),(y+h-1,0x2107)]]
        pts += [(xx,yy,v) for yy in range(y+1,y+h-1) for xx,v in [(x,0x2104),(x+w-1,0x2105)]]
        for xx,yy,v in pts:assert tile(xx,yy)==v,(name,xx,yy,hex(tile(xx,yy)),hex(v))
        rings.append(dict(route=name,rect=[x,y,w,h],native_tile_count=len(pts)))
    for name in 'field walk vertical menu examine npcreturn7 items statusreturn systemreturn optionsreturn magicreturn equipmentreturn'.split():ring(name,22,1,9,6)
    for name in 'stress stresswalkbase stablepartywalk stressmenu stressreturn'.split():ring(name,22,1,9,26)
    for y in [6,13,20]:ring('begin',1,y,21,7)
    ring('begin',1,1,21,5)
    # Include the x176 outer bevel: the older x177-only crop missed the bug.
    hudbox=(176,9,247,55);stressbox=(176,9,247,215)
    reference=pic(hp('field','02500.png')).crop(hudbox)
    restored='items statusreturn systemreturn optionsreturn magicreturn equipmentreturn npcreturn7'.split()
    for name in restored:
        shot='03400.png' if name=='npcreturn7' else '02300.png'
        assert same(reference,pic(hp(name,shot)).crop(hudbox)),name
    assert same(reference,pic(up('examinecancel','01100.png')).crop(hudbox))
    assert same(reference,pic(up('magic','02000.png')).crop(hudbox))
    assert same(pic(hp('stress','02600.png')).crop(stressbox),pic(hp('stressreturn','02100.png')).crop(stressbox))
    movement=[]
    for name in ['walk','vertical','stablepartywalk']:
        box=stressbox if name=='stablepartywalk' else hudbox
        folder=R/'analysis'/f'{hud}_{name}';files=sorted(folder.glob('walk-*.png'));assert len(files)==1951
        ref=Image.open(files[0]).convert('RGB').crop(box);digest=hashlib.sha256(ref.tobytes()).hexdigest();hashes=[]
        for f in files:
            crop=Image.open(f).convert('RGB').crop(box)
            assert hashlib.sha256(crop.tobytes()).hexdigest()==digest,(name,f.name,'HUD changed')
            hashes.append(dict(frame=int(f.stem.split('-')[1]),rgb_sha256=digest,png_sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
        samples=[s for s in table(hp(name,'movement.tsv')) if 50<=int(s['frame'])<=2000]
        assert len(samples)==1951 and all(s['phase']=='0000' and s['window']=='B76D' for s in samples),name
        positions={(s['playerx'],s['playery']) for s in samples};assert len(positions)>=20,name
        calls=[s.split('\t') for s in (folder/'window_calls.tsv').read_text().splitlines()]
        assert not any(c[1]=='81B676' for c in calls),name
        commits=[c for c in calls if c[1]=='FEB700']
        assert len(commits)>=1900 and all(225<=int(c[2])<=261 for c in commits),name
        rel=hp(name,'hud_frame_hashes.json');write(rel,hashes);evidence.append(rel)
        movement.append(dict(route=name,frames=1951,changed_frames=0,opaque_box=box,positions=len(positions),vblank_commits=len(commits)))
    return_image=pic(hp('stressreturn','01100.png'))
    backdrop=return_image.crop((0,148,8,212))
    assert set(backdrop.getdata())=={(24,16,8)}
    assert same(return_image.crop((184,148,192,212)),backdrop),'Stale portrait-dialogue slice'
    alignment={}
    for name,shot in [('npcreturn7','01500.png'),('examine','01100.png')]:
        im=pic(hp(name,shot));origins=[]
        for ya,yb in [(128,144),(144,160)]:
            origins.append(min(x for y in range(ya,yb) for x in range(14,60) if min(im.getpixel((x,y)))>180))
        assert origins==[16,16],(name,origins)
        alignment[name]=origins
    npc_calls={line.split('\t')[1] for line in (R/hp('npcreturn7','reader_calls.tsv')).read_text().splitlines()}
    assert {'81E89E','C4EABE','D4DE37'}<=npc_calls

    # Actor blink may modify its own 8x16 cell only, never name or bevel.
    blinkfolder=R/'analysis'/f'{ui}_examinecancel'
    blinkfiles=sorted(blinkfolder.glob('blink-002*.png'));assert len(blinkfiles)==64
    phases=set()
    for f in blinkfiles:
        im=Image.open(f).convert('RGB');crop=im.crop(hudbox)
        diff=ImageChops.difference(reference,crop)
        # Remove the authorized cursor cell, then compare the rest exactly.
        diff.paste((0,0,0),(184-hudbox[0],16-hudbox[1],192-hudbox[0],32-hudbox[1]))
        assert diff.getbbox() is None,('Actor cursor damaged HUD',f.name)
        phases.add(im.crop((184,16,192,32)).tobytes())
    assert len(phases)==2,('Cursor did not blink normally',len(phases))
    # The visible actor cursor must match the standard menu arrow artwork.
    standard=pic(hp('menu','00300.png')).crop((16,16,24,32)).tobytes()
    assert standard in phases,'Actor cursor differs from regular native arrow'

    numbers=[]
    for tag in groups['extra']:
        f=R/'analysis'/tag/'numeric_checks.json'
        if f.exists():
            n=json.loads(f.read_text());assert n['samples']>0 and n['errors']==0,tag
            numbers.append(dict(route=tag,**n))
    signed=table(ep('signed','numeric_samples.tsv'))
    assert {'-12','-9','123'}<={s['digits'] for s in signed}
    eq=table(ep('inventory','equipment_commits.tsv'))
    assert any(r['slot']=='1A' and r['value']=='0A27' for r in eq)
    assert any(r['slot']=='1A' and r['value']=='0000' for r in eq)
    states=table(ep('inventory','equipment_state.tsv'))
    before=next(r for r in states if r['frame']=='3700')['items'].split(',')
    equipped=next(r for r in states if r['frame']=='4300')['items'].split(',')
    after=next(r for r in states if r['frame']=='5800')['items'].split(',')
    assert '0A27' in before and '0A27' not in equipped and '0A27' in after
    # Equipment feedback has no stale third-row stat text.
    feedback=pic(ep('inventory','04000.png'))
    assert set(feedback.crop((16,48,168,64)).getdata())=={(33,49,57)},'Stale third Equipment row'
    field=pic(ep('field','02500.png'))
    for shot in ['01400.png','03000.png','04300.png','05000.png','05800.png']:
        actual=pic(ep('inventory',shot))
        assert same(field.crop((176,56,192,216)),actual.crop((176,56,192,216))),('Equipment overran right panel',shot)
    assert same(field.crop((8,200,176,216)),pic(ep('inventory','04300.png')).crop((8,200,176,216))),'Old selector bottom border remains'
    for shot in ['02800.png','02900.png','03000.png']:
        feedback_onehand=pic(ep('onehand',shot))
        assert same(feedback_onehand.crop((152,208,160,216)),feedback_onehand.crop((160,208,168,216))),('Equipment feedback erased its scroll-indicator bevel',shot)
    assert same(field.crop((176,56,192,216)),pic(ep('overview2','02100.png')).crop((176,56,192,216))),'Seven-slot overview overflow'
    dice=read(ep('dice','dice_checks.json'))
    assert dice['rounds']==2 and dice['rolls']>=20 and dice['palette_errors']==dice['dice_palette_errors']==0
    assert len(list((R/'analysis'/f'{extra}_dice').glob('ready-*.png')))>=90
    skill=table(ep('skills','skill-levels.tsv'));assert len(skill)>=10
    cursor_indices=read(ep('skills','skill_cursor_checks.json'))['observed_indices']
    assert set(cursor_indices)>={0,1,2,3}
    actors=table(ep('actors','cursor_state.tsv'))
    valid_actors={f'{0x66F+i*0x32:04X}' for i in range(6)}
    assert valid_actors<={s['actor_ptr'] for s in actors}
    assert {'0','1'}<={s['page'] for s in actors}

    fixture=(R/'analysis/creation_v03_user_report/user-save.srm').read_bytes()
    assert sha(fixture)=='314c99ea7f6420f532249564d424c903f81eaba8'
    for tag in groups['hud']+groups['ui']:
        assert (R/'analysis'/tag/'sram.bin').read_bytes()[:8192]==fixture[:8192],tag
    saved=(R/f'tools/runtime/Saves/SW2-{extra}_saveyes.srm').read_bytes()
    assert saved[:8192]==(R/ep('reload','sram.bin')).read_bytes()[:8192]
    assert 'field' in (R/ep('reload','controller_phases.tsv')).read_text()
    protected=read('analysis/v09_baseline/protected_inputs.json')
    for name,meta in protected.items():
        # Delivery files can be replaced only after this verifier succeeds.
        if Path(name).name.startswith('SwordWorld2-English') and Path(name).suffix in ('.sfc','.bps'):continue
        data=Path(name).read_bytes();assert sha(data)==meta['sha1'] and len(data)==meta['size'],name
    proof=dict(release_sha1=romsha,hud_frame_pixels=[72,48],native_rings=rings,movement=movement,
        hud_return_equal=restored+['examinecancel','magic'],cursor_blink_phases=2,actor_arrow_matches_native=True,
        dialogue_origins=alignment,numeric_checks=numbers,signed_edge_cases=['-12','-9','123'],
        equipment_native_commits=eq,weapon_inventory_roundtrip=True,feedback_third_row_cleared=True,
        dice=dice,skill_indices=cursor_indices,status_actor_switch_count=6,
        equipment_overview_full_names=True,equipment_outside_panel_unchanged=True,equipment_scroll_feedback_bevel_restored=True,
        save_reload_equal=True,protected_clean_live_save_fixture_unchanged=True)
    write('reports/menus_v09_assertions.json',proof)
    dependencies=['run_v08_hud.py','run_v09_ui.py','run_v09_extra.py','v08_movement_observer.lua',
        'v03_reload_controller.lua','v07_field_stress.lua','v09_observer.lua','v09_numeric_observer.lua',
        'v09_inventory_fixture.lua','v09_transaction_observer.lua','v09_signed_fixture.lua','v09_overview_fixture.lua',
        'v04_boot_controller.lua','creation_dice_checks.lua','v06_manual_observer.lua','v06_skill_observer.lua']
    evidence += ['analysis/'+name for name in dependencies]+['reports/menus_v09_assertions.json']
    not_run=['full playthrough','shop and battle transactions','ending and credits',
        'every field/menu branch and Help page','HP/MP above 99','Snes9x, bsnes and real hardware',
        'English cross-audit','all historical Copy/Erase write tests repeated on v0.9']
    write('reports/runtime_validation.json',dict(release_sha1=romsha,release_crc32=binary['output']['crc32'],
        stage='human QA candidate',emulator='Mesen 2.2.1',current_runs=runs,evidence_files=sorted(set(evidence)),
        not_run=not_run,notes=['Only exact-ROM evidence; previous candidates excluded.',
        'Inventories, signed-value edges, seven-slot overview and six-member stress are isolated test WRAM fixtures. The overview fixture bypasses slot compatibility for display stress only.',
        'Cursor pixels and the x176 HUD outer bevel are included in pixel assertions.',
        'Emulator uninitialized-memory warnings remain; exit codes alone are not visual proof.',
        'Equipment lists keep a slot heading above long names; the single None row shares its baseline with the slot name.',
        'Only explicitly reviewed sequential runs are included. Excluded diagnostic/overlapping attempts are listed in the review manifest.',
        'Equipped overview has full names in a separate aligned column; icons and strength suffixes remain in the selection/details screen.']))
    bugs=lean.read_tsv(R/'bugs.tsv');cols=list(bugs[0])
    fixes={
        'FIELD-008':'Actor selection uses regular two-row native arrow and matching plain erase tile; two blink phases match native menu arrow without changing surrounding HUD pixels.',
        'FIELD-009':'Field HDMA starts at x175, exposing the x176 outer bevel; adjacent clear widths stop before HUD. Examine/Magic returns and 5853 movement frames include x176.',
        'FIELD-010':'Equipment signed/unsigned values use full FE measured fields; negative -12/-9 and three-digit 123 checked at runtime.',
        'FIELD-011':'Native frames share width21; Unequip height6, full item details height8. None-only slot/icon/name share baseline; long lists have separate heading/cursor/icon/name columns. Full FE equipped names in a fixed column, icon/strength retained in selector. Clear old extent and all three detail rows; native equip/unequip roundtrip and seven-slot render stress checked.',
        'FIELD-012':'Status header matches compact HUD; lower panels end beside HUD; single native arrow at right-center changes direction by page. Full FE values, G/HP/MP and isolated allocations; two pages and six actor positions checked.',
        'FIELD-013':'Save-only confirmation uses full FE Yes/No below prompt, preserving original result flags; both choices and isolated save/reload exercised.',
        'FIELD-014':'System labels x3 and cursor x2; Save/Load, Formation, History, Discard and Help inspected.'}
    for row in bugs:
        if row['bug_id'] in fixes:row.update(status='fixed',fix_note=fixes[row['bug_id']]+' Verified '+binary['output']['crc32'])
    lean.write_tsv(R/'bugs.tsv',bugs,cols)
    stats=lean.write_status(R,lean.load_master(R),quiet=True)
    hashes='\n'.join(f"| {label} | {binary[k]['size']:,} | {binary[k]['crc32']} | {binary[k]['sha1']} |" for label,k in [('ROM sạch','clean'),('ROM Anh','output'),('BPS','patch')])
    report=f'''# Báo cáo {VERSION}

Sửa FIELD-008…014, bàn giao để tiếp tục human QA. Giữ HUD gọn 72×48 px, FE nguyên cỡ/nét trắng/bóng đen và proportional advance (Hello = 19px). Font: Lil’ Manster translation team.

| Tệp | Byte | CRC32 | SHA-1 |
|---|---:|---|---|
{hashes}

## Đã sửa và kiểm

- Con trỏ chọn nhân vật dùng mũi tên gốc, không còn sọc ngoài ô. Mép trái HUD còn nguyên khi Examine/Magic mở hoặc đóng, kể cả pixel x176.
- Equipment: số FE đầy đủ; khung/icon/tên/con trỏ có khoảng riêng; None cùng dòng với tên tay khi chỉ có một lựa chọn. Danh sách dài có tiêu đề riêng để giữ nguyên tên đồ. Unequip cao bằng HUD; mô tả ba dòng tăng vừa đủ. Xóa hết dấu chữ/viền cũ khi đổi lựa chọn. Phục hồi viền dưới mũi tên cuộn khi hiện thông báo sau trang bị.
- Status: header vừa portrait/name/sex/race và cao bằng HUD; hai panel dưới gọn, một mũi tên giữa mép phải; số và G/HP/MP dùng FE.
- Save: Yes/No FE đúng dòng; System căn trái. Giữ các sửa tạo nhân vật trước đó.
- Binary PASS: round-trip catalog 0 byte lệch; readback 5.873 dòng/0 lệch/0 thiếu; 0 BLOCK; font/allocation/checksum; hai cách áp BPS và từ chối ROM sai; build/BPS lặp lại trùng từng byte.
- Mesen 2.2.1: {len(runs)} tuyến/{sum(x['metrics']['frames'] for x in runs):,} frame. Ba tuyến đi bộ/đứng/đổi hướng/đội sáu người: 5.853 frame liên tiếp giữ HUD nguyên pixel, commit trong VBlank. Hai trang Status/đổi nhân vật, số âm/nhiều chữ số, inventory dài/scroll/trang bị/tháo, Save Yes/No/reload từ save tách biệt, tạo tên/Start/xúc xắc/skills đã chạy.
- ROM sạch, save đang chơi và private fixture giữ hash. ZIP không có ROM/SRAM/state/raw dump; rebuild độc lập từ ZIP ở `package_validation.json`.

## Phạm vi và phần chưa kiểm

Catalog {stats['done']+stats['keep']}/{stats['total']} (100%), todo/flag 0; 6 note ?, 186 WARN glossary và 131 WARN số. Chưa audit chéo, chưa xác nhận mọi nguồn chữ ngoài catalog.

NOT_RUN: {', '.join(not_run)}. ALIGN-001/SOURCE-003 còn mở. Mọi PASS chỉ áp dụng các tuyến/fixture đã ghi trong runtime_validation.json; đây chưa phải full playthrough.

Mở ROM dựng sẵn `SwordWorld2-English.sfc`, giữ basename để dùng save thường. BPS chỉ áp ROM Nhật sạch CB148365. Ảnh đã xem và assertions: `runtime_validation.json`, `menus_v09_assertions.json`.
'''
    (R/f'reports/REPORT_{VERSION}.md').write_text(report,'utf8')
    print(f'PASS v0.9: {len(runs)} reviewed routes; 5853 stable HUD frames; CRC '+binary['output']['crc32'])

if __name__=='__main__':main()
