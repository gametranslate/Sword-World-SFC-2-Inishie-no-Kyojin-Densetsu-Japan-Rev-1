"""Validate the current header candidate and report only observed runtime coverage.

Requires local probe dumps and the private copied save fixture. Never ships them.
Run after manually reviewing the images listed in v05_reviewed_images.json.
"""
from pathlib import Path
from collections import Counter
import hashlib,json,re,sys
from PIL import Image,ImageChops
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import lean
from release import VERSION

def read(rel):return json.loads((ROOT/rel).read_text('utf8'))
def write(rel,obj):(ROOT/rel).write_text(json.dumps(obj,ensure_ascii=False,indent=2),'utf8')
def sha(data):return hashlib.sha1(data).hexdigest()

def main():
    assert VERSION=='v0.5-header-humanQA'
    binary=read('build/binary_validation.json');digest=binary['output']['sha1'];crc=binary['output']['crc32']
    assert digest=='92641597905fdbb212c4847e24e5b8848a77e7a1'
    assert sha((ROOT/'build/SwordWorld2-English.sfc').read_bytes())==digest
    assert binary['checks']['catalog_block']==0 and all(v=='PASS' for k,v in binary['checks'].items() if k!='catalog_block')
    reviewed=read('analysis/v05_reviewed_images.json')
    names='boot dice skillbase special modehelp jobhelp help choices automatic copy erase begin empty copyoccupied'.split()
    assert set(reviewed)=={'v05_'+name+'4' for name in names}
    runs=[];evidence=[];anchors=set()
    for tag,images in reviewed.items():
        folder=ROOT/'analysis'/tag
        run=read(f'analysis/{tag}/run.json');metrics=read(f'analysis/{tag}/metrics.json')
        assert run['sha1']==digest and run['exit_code']==0,tag
        assert metrics['frames']==run['frames_requested'] and metrics['initialized'] and metrics['overflow']==0,tag
        assert metrics['loaded_checkpoint']==bool(run['checkpoint_input']),tag
        assert hashlib.sha256((folder/'probe.lua').read_bytes()).hexdigest()==run['lua_sha256'],tag
        log=(folder/'log.txt').read_text('utf8',errors='replace')
        assert not re.search(r'error|exception|traceback|assert|failed',log,re.I),(tag,'Lua error')
        assert images and all((folder/(stem+'.png')).is_file() for stem in images),tag
        image_hashes={stem:hashlib.sha256((folder/(stem+'.png')).read_bytes()).hexdigest() for stem in images}
        runs.append(dict(tag=tag,**run,metrics=metrics,observed_screenshots=images,image_sha256=image_hashes))
        anchors.update(read(f'analysis/{tag}/header_checks.json'))
        evidence.extend(f'analysis/{tag}/{x}' for x in ['run.json','metrics.json','probe.lua','reader_calls.tsv','log.txt'])
        evidence.extend(f'analysis/{tag}/{stem}.png' for stem in images)
        evidence.extend([f'analysis/{tag}_schedule.json',f'analysis/{tag}_controller.lua'])
        for p in folder.glob('*checks.json'):evidence.append(p.relative_to(ROOT).as_posix())
        for name in ['controller_phases.tsv','numeric_samples.tsv','palette_samples.tsv','hdma_end_scanlines.json','early_commit_state.json']:
            if (folder/name).is_file():evidence.append(f'analysis/{tag}/{name}')
    # Check every changed heading, plus shared Help/results and both Manual layouts.
    header_expected={}
    for key,x,y in [(a['key'],a['x'],a['y']) for a in read('analysis/v05_header_anchors.json') if '_body' not in a['key']]:
        xs=x if isinstance(x,list) else [x]
        for xx in xs:
            expected=f'{key}_{xx}_{y}';assert expected in anchors,expected
            header_expected[expected]='observed'
    body_expected=['U01159F_body_3_5','U03A4CF_body_3_7','U03AA54_body_3_7','U03AAFE_body_3_7',
                   'U03AD82_body_3_7','U03B64B_body_3_7','U03BAB7_body_4_7','U03BD28_body_4_7',
                   'D03AEE0_body_3_8','D03B3CF_body_2_7','U03ADC8_body_2_7','U03B72C_body_2_7']
    assert set(body_expected)<=anchors,set(body_expected)-anchors
    rows={r['id']:r for r in lean.load_master(ROOT)};T=lean.Text(lean.load_cfg(ROOT),ROOT)
    fits={}
    audited={}
    for file in ['header_v05_alignment','header_v05_slot_prompts','header_v05_slot_fill','header_v05_return_clear']:
        for a in lean.read_tsv(ROOT/f'audit/{file}.tsv'):audited[a['id']]=a
    for a in audited.values():
        value=rows[a['id']]['en'];assert value==a['en_new']
        header=value.split('[c01:01]')[0]
        pos=re.search(r'\[c03:([0-9A-F]{2})([0-9A-F]{2})\]',header);assert pos
        x=int(pos[1],16);y=int(pos[2],16)
        if a['id']=='U01159F':header=header.split('[c05:00]')[0]
        lines=re.sub(r'\[c[^\]]*\]','',header).split('[n]')
        right=168 if a['id'].startswith('U011') and a['id']!='U01159F' else 240
        widths=[T.width(line) for line in lines]
        assert all(x*8+w<=right for w in widths),(a['id'],widths)
        assert y*8+len(lines)*16<= (48 if a['id'].startswith('U011') else 40),(a['id'],y,len(lines))
        fits[a['id']]=dict(x=x,y=y,line_widths_px=widths,right_limit_px=right)
    dice=read('analysis/v05_dice4/dice_checks.json');numeric=read('analysis/v05_dice4/numeric_checks.json')
    assert dice['rounds']==2 and dice['rolls']==20 and dice['phase']=='results'
    assert dice['palette_errors']==dice['dice_palette_errors']==0 and dice['dice_palette_samples']>=40
    assert numeric['errors']==0 and numeric['samples']>20 and numeric['source_reads']>0
    jobhelp=read('analysis/v05_jobhelp4/jobhelp_checks.json');assert jobhelp['entered'] and jobhelp['returned']
    # The native blank tile must retain the blue frame fill, not tile $0100 black.
    fill=Image.open(ROOT/'analysis/v05_erase4/02400.png').convert('RGB').getpixel((16,16))
    initial=Image.open(ROOT/'analysis/v05_copy4/01500.png').convert('RGB').crop((8,8,176,56))
    restored=Image.open(ROOT/'analysis/v05_copy4/03300.png').convert('RGB').crop((8,8,176,56))
    assert ImageChops.difference(initial,restored).getbbox() is None,'Copy cancel left stale header pixels'
    for tag,stem in [('copy','02300'),('choices','03800'),('empty','02000'),('copyoccupied','02800')]:
        im=Image.open(ROOT/f'analysis/v05_{tag}3/{stem}.png').convert('RGB')
        assert set(im.crop((16,16,71,48)).getdata())=={fill},(tag,'Header native background mismatch')
    source=(ROOT/'analysis/creation_v03_user_report/user-save.srm').read_bytes()
    assert sha(source)=='314c99ea7f6420f532249564d424c903f81eaba8'
    saves={}
    for name in ['copy','erase','begin','empty','copyoccupied']:
        data=(ROOT/f'analysis/v05_{name}4/sram.bin').read_bytes()
        assert data[:0x2000]==source[:0x2000],name
        saves[name]=dict(original_8k_unchanged=True,sha1=sha(data[:0x2000]))
    hdma={}
    for name in ['copy','erase']:
        base=f'analysis/v05_{name}4/'
        h=read(base+'hdma_checks.json');ends=read(base+'hdma_end_scanlines.json');early=read(base+'early_commit_state.json')
        assert h['commits']>100 and h['outside_vblank']==0 and min(h['scanlines'])>=225
        assert sum(ends.values())==h['commits'] and all(int(line)>=225 or int(line)==5 for line in ends)
        assert early['forced_blank'] and early['brightness']==0 and early['line']==5
        hdma[name]=dict(commits=h['commits'],start_scanlines=dict(Counter(h['scanlines'])),end_scanlines=ends,early_end=early)
    flicker=[]
    for first,allowed in [(1500,(24,124,31,134)),(2500,(24,180,31,190))]:
        folder=ROOT/'analysis/v05_copy4';ref=Image.open(folder/f'consecutive-{first:05d}.png').convert('RGB')
        union=None;changed=0
        for frame in range(first,first+120):
            p=folder/f'consecutive-{frame:05d}.png';box=ImageChops.difference(ref,Image.open(p).convert('RGB')).getbbox()
            evidence.append(p.relative_to(ROOT).as_posix())
            if box:
                assert box[0]>=allowed[0] and box[1]>=allowed[1] and box[2]<=allowed[2] and box[3]<=allowed[3],(frame,box)
                changed+=1
                union=box if union is None else (min(union[0],box[0]),min(union[1],box[1]),max(union[2],box[2]),max(union[3],box[3]))
        assert changed>0
        flicker.append(dict(first_frame=first,frames=120,changed_frames=changed,difference_bbox=union,status='Only native cursor blink differs'))
    proof=dict(release_sha1=digest,header_origins=header_expected,body_origins=body_expected,header_fit=fits,
               observed_anchors=sorted(anchors),fixture_sha1=sha(source),save_checks=saves,hdma=hdma,
               consecutive_frame_checks=flicker,dice=dice,numeric=numeric,jobhelp=jobhelp)
    write('reports/header_v05_assertions.json',proof)
    evidence+=['reports/header_v05_assertions.json','analysis/v05_reviewed_images.json','analysis/run_v05_headers.py',
               'analysis/v05_header_anchors.json','analysis/v05_header_observer.lua','analysis/v05_empty_controller.lua',
               'analysis/v04_boot_controller.lua','analysis/v04_records_controller.lua','analysis/v04_erase_controller.lua',
               'analysis/v04_record_observer.lua','analysis/v04_numeric_observer.lua','analysis/v04_jobhelp_controller.lua',
               'analysis/v03_reload_controller.lua','analysis/creation_dice_checks.lua',
               'analysis/v03_help14_schedule.json','analysis/v03_final_choices_schedule.json',
               'reports/REPORT_v0.4-charcreate-humanQA.md']
    for rel in evidence:assert (ROOT/rel).is_file(),rel
    not_run=['full playthrough','battle','shop on v0.5','ending/credits','all remaining combinations',
             'full intro on v0.5','actual Copy/Erase Yes mutations on v0.5','fresh save/reload on v0.5',
             'dedicated Start/empty-name route on v0.5','synthetic HUD stress on v0.5','HUD HP/MP above 99',
             'Snes9x','bsnes','real hardware','English cross-audit']
    write('reports/runtime_validation.json',dict(release_sha1=digest,release_crc32=crc,stage='human QA candidate',
          emulator='Mesen 2.2.1',current_runs=runs,evidence_files=sorted(set(evidence)),not_run=not_run,
          historical_runs=[dict(version='v0.4-charcreate-humanQA',sha1='629831672b297b27b37444e20dd020ed944f9e34',
            report='reports/REPORT_v0.4-charcreate-humanQA.md',scope='Historical only; not current-build runtime proof')],
          notes=['Current probes use controller inputs and passive observers; private SRAM is copied to isolated basenames.',
                 'Earlier candidates had misaligned/stale slot prompts or the wrong fill tile; only this current hash is credited.',
                 'All current observers include native-source callbacks; no early candidate callbacks are credited.',
                 'Logs include uninitialized-memory warnings; exit 0 alone is not a pass.']))
    bugs=lean.read_tsv(ROOT/'bugs.tsv')
    for r in bugs:
        if r['bug_id']=='CREATE-017':r.update(status='fixed',fix_note='16 audited headers/prompts align with body text, excluding cursor/portrait. Manual diagram uses its own origin; Help/results retain aligned origins. Two-line record prompts clear full native interior. Verified '+crc)
    lean.write_tsv(ROOT/'bugs.tsv',bugs,list(bugs[0]))
    stats=lean.write_status(ROOT,lean.load_master(ROOT),quiet=True)
    warnings=Counter(r['code'] for r in lean.read_tsv(ROOT/'audit/issues_all.tsv') if r['severity']=='WARN')
    hashes='\n'.join(f"| {label} | {binary[k]['size']:,} | {binary[k]['crc32']} | `{binary[k]['sha1']}` |" for label,k in [('ROM sạch','clean'),('ROM Anh','output'),('BPS','patch')])
    matrix='\n'.join(f"| {r['tag']} | {r['metrics']['frames']} | {r['metrics']['overflow']} |" for r in runs)
    report=f'''# Báo cáo {VERSION}

CREATE-017: căn header theo cột chữ bên dưới, không theo con trỏ. Phạm vi gồm menu đầu, bảng tên, gender/race, ability mode, Manual/Automatic, Skills, deity/song, Register, Begin/Create/Copy/Erase record và lời nhắc slot. Header record căn theo tên/Empty; Copy/Erase và lời nhắc dài dùng hai dòng trong khung gốc. Xóa đủ phần ruột header khi thay lời nhắc để tránh sót nét dòng cũ.

| Tệp | Byte | CRC32 | SHA-1 |
|---|---:|---|---|
{hashes}

## Kiểm tra bản hiện tại

- PASS: round-trip 0 byte khác; readback 0 lệch/thiếu; 0 BLOCK; checksum/vùng ghi; hai cách áp BPS, từ chối ROM sai, build/BPS lặp lại giống từng byte.
- PASS: toàn bộ header đã đổi có callback đúng tọa độ, kiểm bề rộng và ảnh đã xem; Manual diagram/results có hai gốc chữ riêng. Help/results đang thẳng hàng được giữ nguyên.
- Mesen: {len(runs)} tuyến, {sum(r['metrics']['frames'] for r in runs):,} frame; không Lua error hoặc compact overflow. Manual 20 roll/2 vòng, {dice['dice_palette_samples']} mẫu palette hoạt động, 0 lỗi; {numeric['samples']} mẫu số, 0 lỗi. Job Help vào/ra được.
- Copy browsing/cancel, Erase No, Begin browsing và hai lỗi slot: 8 KiB vùng save gốc của fixture không đổi. Không sử dụng save đang chơi của người dùng.
- Hai đoạn 120 frame chỉ khác vùng con trỏ blink. {sum(h['commits'] for h in hdma.values())} cập nhật bảng HDMA bắt đầu trong VBlank; kết thúc trong VBlank hoặc forced blank.
- FE giữ chữ trắng và drop shadow đen, không viền xám; advance Hello = 19 px. Artwork: **Lil’ Manster translation team**.
- Rebuild từ ZIP được kiểm riêng khi đóng gói; xem `reports/package_validation.json`.

| Run | Frame | Overflow |
|---|---:|---:|
{matrix}

Ảnh và SHA từng run: `reports/runtime_validation.json`. Tọa độ, fit, save, HDMA/frame và số: `reports/header_v05_assertions.json`. Các candidate trước chưa phát hành bị loại vì lời nhắc Copy lệch/sót nét và ô nền sai; không dùng evidence của nó cho bản này.

## Giới hạn và human QA

NOT_RUN trên v0.5: {', '.join(not_run)}. Các bài full intro, Start tên trống, actual Copy/Erase Yes, save/reload và HUD stress đã chạy ở v0.4; chỉ là lịch sử, không thay thế kiểm tra bản này. Một số trang Help race/deity/song chưa duyệt hết. ALIGN-001 và SOURCE-003 còn mở.

Catalog {stats['done']+stats['keep']}/{stats['total']} ({stats['pct']}%), todo {stats['todo']}, flag {stats['flag']}, note `?` {stats['uncertain']}; {warnings['GLOSSARY']} WARN glossary, {warnings['NUMBER']} WARN số. Catalog hoàn tất chưa chứng minh đầy đủ mọi nguồn chữ. Một lượt voice 3.731 dialogue hoàn tất trước đây.

Ưu tiên human QA kiểm đường thẳng đứng từ chữ đầu header xuống chữ đầu nội dung; bỏ qua cột con trỏ và portrait. Giữ basename SwordWorld2-English.sfc, dùng save thường. BPS áp lên ROM Nhật sạch CB148365; ZIP không chứa ROM/SRAM/savestate.
'''
    (ROOT/f'reports/REPORT_{VERSION}.md').write_text(report,'utf8')
    print(f'PASS v0.5: {len(runs)} reviewed runs, {len(header_expected)} observed header origins, CRC {crc}')

if __name__=='__main__':main()
