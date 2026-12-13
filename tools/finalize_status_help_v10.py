"""Validate reviewed current-ROM Status/Help and scoped HUD regression evidence.

Private dumps/fixtures remain local. This validates a human-QA build, not a
complete playthrough. Historical v0.9 coverage is never counted as current.
"""
from pathlib import Path
from collections import Counter
import csv,hashlib,json,re,struct,sys
from PIL import Image,ImageChops
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
import lean
from release import VERSION

def read(p):return json.loads((R/p).read_text('utf8'))
def write(p,data):(R/p).write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
def sha(data):return hashlib.sha1(data).hexdigest()
def table(p):return list(csv.DictReader((R/p).open(encoding='utf8'),delimiter='\t'))
def pic(p):return Image.open(R/p).convert('RGB')
def same(a,b):return ImageChops.difference(a,b).getbbox() is None

def main():
 assert VERSION=='v0.10-status-help-humanQA'
 binary=read('build/binary_validation.json');romsha=binary['output']['sha1']
 assert romsha=='9886789fac7d2b2e4fc0d97358d0e03cc18f84e2'
 assert sha((R/'build/SwordWorld2-English.sfc').read_bytes())==romsha
 assert binary['checks']['catalog_block']==0
 assert all(v=='PASS' for k,v in binary['checks'].items() if k!='catalog_block')
 review=read('analysis/v10_reviewed_images.json');assert review['release_sha1']==romsha
 assert set(review['images'])=={tag for tags in review['groups'].values() for tag in tags}
 evidence=['analysis/v10_reviewed_images.json'];runs=[]
 for tag,names in review['images'].items():
  folder=R/'analysis'/tag;run=read(f'analysis/{tag}/run.json');m=read(f'analysis/{tag}/metrics.json')
  assert run['sha1']==romsha and run['exit_code']==0,tag
  assert m['initialized'] and m['overflow']==0 and m['frames']==run['frames_requested'],tag
  assert m['loaded_checkpoint']==bool(run['checkpoint_input']),tag
  if run['checkpoint_input']:
   state=Path(json.loads(run['checkpoint_input']))
   assert json.loads((state.parent/'run.json').read_text('utf8'))['sha1']==romsha
  assert hashlib.sha256((folder/'probe.lua').read_bytes()).hexdigest()==run['lua_sha256'],tag
  assert not re.search(r'error|exception|traceback|assert|failed',(folder/'log.txt').read_text('utf8',errors='replace'),re.I),tag
  assert names and all((folder/(n+'.png')).is_file() for n in names)
  runs.append(dict(tag=tag,**run,metrics=m,observed_screenshots=names,
   image_sha256={n:hashlib.sha256((folder/(n+'.png')).read_bytes()).hexdigest() for n in names}))
  files=['run.json','metrics.json','probe.lua','log.txt','reader_calls.tsv']+[n+'.png' for n in names]
  files += [p.name for p in folder.iterdir() if p.suffix in ('.tsv','.json') and p.name not in files and p.name!='fe_trace.tsv']
  evidence.extend(f'analysis/{tag}/{n}' for n in files)
  evidence.extend([f'analysis/{tag}_schedule.json',f'analysis/{tag}_controller.lua'])

 coverage={}
 for tag,fun,expected in [('v10d_stats','82B3C9',set(range(16))),('v10d_skills','82B975',{0,1,3,4,6,7,9,10,11,12,13,14,16}),('v10b_race','82B727',set(range(6)))]:
  samples=table(f'analysis/{tag}/help_selection.tsv')
  observed={int(r['index']) for r in samples if r['function']==fun}
  assert observed==expected,(tag,observed)
  if tag.startswith('v10d'):
   nav=table(f'analysis/{tag}/navigation.tsv')
   assert {int(r['index']) for r in nav}==expected
   assert {r['image'] for r in nav}<=set(review['images'][tag])
  # Cursor word is the byte offset in the native 32-tile map.
  for row in samples:
   if row['function']!=fun:continue
   idx=int(row['index']);offset=int(row['cursor'],16)
   x=(offset%64)//2;y=offset//64
   if tag=='v10d_stats':expected_x=2 if idx%2==0 else 11;expected_y=10+(idx//2)*2
   elif tag=='v10b_race':expected_x=2;expected_y=10+idx*2
   else:expected_x=[2,11,15][idx%3];expected_y=10+(idx//3)*2
   assert (x,y)==(expected_x,expected_y),(tag,idx,x,y)
  coverage[tag]=sorted(observed)
 # Compare actual visible text starts, including the user's example.
 origins={}
 for tag,name in [('v10d_stats','selected-00'),('v10d_skills','selected-00'),('v10b_race','01200')]:
  im=pic(f'analysis/{tag}/{name}.png')
  first=[]
  for lo,hi in [(16,32),(80,96)]:
   first.append(min(x for y in range(lo,hi) for x in range(24,80) if min(im.getpixel((x,y)))>180))
  assert first==[24,24],(tag,first)
  origins[tag]={'description':first[0],'option':first[1],'cursor':16}
 # Native shared border artwork, tested on pixels of every reviewed Help item.
 def border(im,rect):
  x,y,w,h=rect
  return [im.crop((x,y,x+w,y+2)).tobytes(),im.crop((x,y+h-2,x+w,y+h)).tobytes(),
          im.crop((x,y,x+2,y+h)).tobytes(),im.crop((x+w-2,y,x+w,y+h)).tobytes()]
 for tag,rect in [('v10d_stats',(8,72,168,144)),('v10d_skills',(8,72,168,112))]:
  names=[n for n in review['images'][tag] if n.startswith('selected-')]
  base=pic(f'analysis/{tag}/{names[0]}.png')
  for n in names:
   im=pic(f'analysis/{tag}/{n}.png')
   assert border(im,rect)==border(base,rect),(tag,n,'Help border changed')
   assert border(im,(8,8,168,64))==border(base,(8,8,168,64)),(tag,n,'Header border changed')

 numbers=[];edges=[]
 for tag in ['v10b_signed','v10d_actors']:
  n=read(f'analysis/{tag}/numeric_checks.json');assert n['samples']>0 and n['errors']==0
  numbers.append(dict(route=tag,**n))
  rows=table(f'analysis/{tag}/status_edges.tsv');assert rows
  for r in rows:
   source=int(r['source'],16);end=int(r['edge'])
   if 0x1EE1<=source<=0x1EE6:assert end==144
   else:assert end in (84,157)
  assert {84,144,157}=={int(r['edge']) for r in rows}
  edges.append(dict(route=tag,fields=len(rows),endpoints=sorted({int(r['edge']) for r in rows})))
 assert {'-12','-9','123'}<={r['digits'] for r in table('analysis/v10b_signed/numeric_samples.tsv')}
 actors=table('analysis/v10d_actors/cursor_state.tsv')
 valid={f'{0x66F+i*0x32:04X}' for i in range(6)}
 assert valid<={r['actor_ptr'] for r in actors} and {'0','1'}<={r['page'] for r in actors}
 page0={r['actor_ptr'] for r in actors if r['page']=='0'};assert valid<=page0

 rings=[]
 for tag,h in [('v10b_field',6),('v10b_status',6),('v10f_walk',6),('v10b_examinecancel',6),('v10b_magic',6),('v10d_stats',6),('v10d_skills',6),('v10b_partybase',26),('v10d_actors',26)]:
  data=(R/f'analysis/{tag}/wram.bin').read_bytes();x,y,w=22,1,9
  def tile(xx,yy):return struct.unpack_from('<H',data,0x4000+2*(32*yy+xx))[0]
  pts=[(x,y,0x2101),(x+w-1,y,0x2103),(x,y+h-1,0x2106),(x+w-1,y+h-1,0x2108)]
  pts += [(xx,yy,v) for xx in range(x+1,x+w-1) for yy,v in [(y,0x2102),(y+h-1,0x2107)]]
  pts += [(xx,yy,v) for yy in range(y+1,y+h-1) for xx,v in [(x,0x2104),(x+w-1,0x2105)]]
  for xx,yy,v in pts:assert tile(xx,yy)==v,(tag,xx,yy,hex(tile(xx,yy)))
  rings.append(dict(route=tag,rect=[x,y,w,h],native_tile_count=len(pts)))
 hudbox=(176,9,247,55);ref=pic('analysis/v10b_field/02500.png').crop(hudbox)
 returns=[('v10b_status','02600'),('v10b_examinecancel','00500'),('v10b_magic','01000'),('v10d_stats','06000'),('v10d_skills','06000')]
 for tag,name in returns:assert same(ref,pic(f'analysis/{tag}/{name}.png').crop(hudbox)),tag
 partybox=(176,9,247,215)
 # Compare field before/after, not a field screenshot against an open menu.
 assert same(pic('analysis/v10b_partybase/02600.png').crop(partybox),pic('analysis/v10e_actorsreturn/04200.png').crop(partybox))
 # This historical one-pixel field-window limitation is still present. Keep
 # the full comparison above; never crop it away or claim an intact bevel.
 menu=pic('analysis/v10e_actorsreturn/03800.png');field=pic('analysis/v10e_actorsreturn/04200.png')
 clipped=[(x,y) for y in range(9,215) for x in range(176,247) if menu.getpixel((x,y))!=field.getpixel((x,y))]
 assert clipped==[(176,y) for y in range(192,215)],clipped
 frames=sorted((R/'analysis/v10f_walk').glob('walk-*.png'));assert len(frames)==651
 digest=hashlib.sha256(ref.tobytes()).hexdigest();framehashes=[]
 for f in frames:
  actual=Image.open(f).convert('RGB').crop(hudbox)
  assert same(ref,actual),f.name
  framehashes.append(dict(frame=int(f.stem.split('-')[1]),rgb_sha256=digest,png_sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
 samples=[r for r in table('analysis/v10f_walk/movement.tsv') if 50<=int(r['frame'])<=700]
 assert len(samples)==651 and all(r['phase']=='0000' and r['window']=='B76D' for r in samples)
 positions={(r['playerx'],r['playery']) for r in samples};assert len(positions)>=20
 calls=[r.split('\t') for r in (R/'analysis/v10f_walk/window_calls.tsv').read_text().splitlines()]
 assert not any(r[1]=='81B676' for r in calls)
 commits=[r for r in calls if r[1]=='FEB700'];assert len(commits)>=650 and all(225<=int(r[2])<=261 for r in commits)
 write('analysis/v10f_walk/hud_frame_hashes.json',framehashes);evidence.append('analysis/v10f_walk/hud_frame_hashes.json')
 phases=set();blink=sorted((R/'analysis/v10b_examinecancel').glob('blink-002*.png'));assert len(blink)==64
 for f in blink:
  im=Image.open(f).convert('RGB');diff=ImageChops.difference(ref,im.crop(hudbox))
  diff.paste((0,0,0),(184-hudbox[0],16-hudbox[1],192-hudbox[0],32-hudbox[1]))
  assert diff.getbbox() is None,('Cursor changed neighboring HUD pixels',f.name)
  phases.add(im.crop((184,16,192,32)).tobytes())
 assert len(phases)==2
 standard=pic('analysis/v10d_stats/selected-00.png').crop((16,80,24,96)).tobytes()
 assert standard in phases,'Actor cursor differs from native Help cursor'
 write('analysis/v10b_examinecancel/blink_hashes.json',{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in blink})
 evidence.append('analysis/v10b_examinecancel/blink_hashes.json')

 protected=read('analysis/v10_baseline/protected_inputs.json')
 continuation=read('analysis/v10_baseline/continuation_inputs.json')
 for name,meta in protected.items():
  if Path(name)==R/'SwordWorld2-English.sfc':continue # replaced only by guarded delivery
  data=Path(name).read_bytes()
  if Path(name)==Path(continuation['path']):
   assert meta['sha1']==continuation['original_baseline_sha1']
   assert data==Path(continuation['backup']).read_bytes()
   assert sha(data)==continuation['current_sha1'] and len(data)==continuation['size']
  else:assert sha(data)==meta['sha1'] and len(data)==meta['size'],name
 fixture=(R/'analysis/creation_v03_user_report/user-save.srm').read_bytes()
 for tag in review['images']:
  assert (R/f'analysis/{tag}/sram.bin').read_bytes()[:8192]==fixture[:8192],tag
 assertions=dict(status='PASS',release_sha1=romsha,help_coverage=coverage,text_origins=origins,
   help_options_total=sum(map(len,coverage.values())),native_rings=rings,numeric_checks=numbers,status_edges=edges,
   status_actor_positions=6,status_pages=[0,1],all_six_actors_on_page0=True,
   hud_return_equal=[t for t,n in returns]+['v10e_actorsreturn'],
   known_six_member_field_bevel_clip={'x':176,'y_inclusive':[192,214],'pixels':len(clipped),'status':'OPEN; pre-existing in v0.9'},
   movement=dict(frames=651,changed_hud_frames=0,positions=len(positions),vblank_commits=len(commits)),
   cursor_blink_phases=2,actor_arrow_matches_help_arrow=True,protected_clean_fixture_prior_patch_unchanged=True,
   live_save_preserved_since_continuation=True,live_save_original_baseline_unchanged=False,
   live_save_note=continuation['note'],live_save_original_sha1=continuation['original_baseline_sha1'],
   live_save_preserved_sha1=continuation['current_sha1'],live_save_last_write_utc=continuation['last_write_utc'],private_sram_first8KiB_unchanged=True)
 write('reports/status_help_v10_assertions.json',assertions)
 deps=['run_v09_ui.py','run_v10_help.py','run_v10_regressions.py','run_v10_complete.py','v10_help_observer.lua','v10_status_observer.lua',
 'v09_observer.lua','v09_numeric_observer.lua','v09_signed_fixture.lua','v08_movement_observer.lua','v03_reload_controller.lua','v07_field_stress.lua','run_v10_return.py','record_v10_review.py']
 evidence += ['analysis/'+n for n in deps]+['reports/status_help_v10_assertions.json']
 not_run=['full playthrough, shop/battle/ending/credits','all unrelated field/menu branches rerun on v0.10',
 'all character-creation, Copy/Erase and save-write routes rerun on v0.10','HP/MP above 99',
 'Snes9x, bsnes and real hardware','English cross-audit and exhaustive game-source discovery']
 old=read('reports/runtime_validation.json')
 if old['release_sha1']!=romsha:
  assert old['release_sha1']=='389b3650e2e2ade65ba526f7211d0341eac5deec'
  write('reports/runtime_validation_v0.9.json',old)
 write('reports/runtime_validation.json',dict(release_sha1=romsha,release_crc32=binary['output']['crc32'],stage='human QA candidate',
  emulator='Mesen 2.2.1',current_runs=runs,evidence_files=sorted(set(evidence)),not_run=not_run,
  notes=['Only reviewed current-SHA evidence; v0.9 and superseded v10a evidence not counted.',
  'Six-actor and signed-number edge cases use isolated WRAM fixtures; no fixture changes are shipped in the ROM.',
  'Status page 0 checked at all six actor positions; page 1 checked at two positions. Not a complete 6-by-2 matrix.',
  'Six-member field HUD retains the historical one-pixel outer bevel clip at x176/y192..214. Field-before and field-after match; this does not prove an intact six-member bevel.',
  'Help adaptive routes send controller inputs and observe native selection; they never force selection RAM.',
  'Mesen uninitialized-memory warnings remain; exit code alone is not visual proof.',
  'FE white strokes/black shadow only, original advances; Hello = 19px. Font artwork: Lil’ Manster translation team.']))
 bugs=lean.read_tsv(R/'bugs.tsv');cols=list(bugs[0])
 fixes={'FIELD-015':'Left Status divider x88; numeric endpoints x84/x144/x157. Shared shield/head resistance icons, values and XP aligned. Two pages, six actor positions, signed edge cases inspected.',
 'FIELD-016':'Native Help header/body width21, body below header. Cursor x16, label/description x24. All 16 Stats descriptions navigated; resistance icons repeated in descriptions and labels.',
 'FIELD-017':'All 6 Race and 13 Skill/patron Help options inspected; five gods use full FE, three-line descriptions fit. Native cursor columns and return paths preserved.'}
 for row in bugs:
  if row['bug_id'] in fixes:row.update(status='fixed',fix_note=fixes[row['bug_id']]+' Verified '+binary['output']['crc32'])
 lean.write_tsv(R/'bugs.tsv',bugs,cols)
 stats=lean.write_status(R,lean.load_master(R),quiet=True)
 warns=Counter(r['code'] for r in lean.read_tsv(R/'audit/issues_all.tsv') if r['severity']=='WARN')
 hashes='\n'.join(f"| {label} | {binary[k]['size']:,} | {binary[k]['crc32']} | {binary[k]['sha1']} |" for label,k in [('ROM sạch','clean'),('ROM Anh','output'),('BPS','patch')])
 report=f'''# Báo cáo {VERSION}

Sửa FIELD-015…017, sẵn sàng human QA. Font FE nguyên cỡ, nét trắng/bóng đen và proportional advance (Hello = 19px); credit Lil’ Manster translation team.

| Tệp | Byte | CRC32 | SHA-1 |
|---|---:|---|---|
{hashes}

## Thay đổi đã kiểm

- Help: con trỏ cột trái x16 sát viền; chữ lựa chọn và mô tả trên cùng x24. Khung trên/dưới rộng 168px, không chồng viền. Đã xem đủ 16 Stats + 6 Race + 13 Skills/thần = 35 mục; năm tên thần dùng FE đầy đủ.
- Status: thu panel trái 8px, chừa khoảng trước viền; cột số trái kết thúc x84, score x144, modifier/resistance/XP x157. Physical/Mental dùng biểu tượng khiên/đầu có tia sáng; biểu tượng có trong Help. Nhãn panel ngắn “Bonus D.”; Help giữ “Bonus Dmg”.
- Binary: 0 BLOCK, readback 5.873 dòng/0 lệch/0 thiếu; round-trip nguồn 0 byte lệch; checksum/allocation/font; hai cách áp BPS và từ chối ROM sai; ROM/BPS build lặp lại trùng byte.
- Mesen 2.2.1: {len(runs)} tuyến, {sum(r['metrics']['frames'] for r in runs):,} frame, {sum(len(v) for v in review['images'].values())} ảnh đã xem. Status trang 0 đủ sáu vị trí nhân vật; trang 1 hai vị trí; fixture số -12/-9/123. Không ép RAM lựa chọn Help.
 - HUD: 651 frame liên tiếp khi đi/dừng/đổi hướng không đổi pixel HUD; commit trong VBlank. HUD một người trở về giữ nguyên cả bevel x176. Đội sáu người: so sánh cùng chế độ field trước/sau trùng pixel; vẫn còn lỗi cũ mất 1px viền x176/y192–214 trong field (FIELD-018), chưa sửa trong đợt Status/Help. Con trỏ chỉ đổi trong ô riêng, hai pha khớp mũi tên gốc.
 - ROM sạch và fixture giữ hash; SRAM fixture 8KiB đầu không đổi. Live save đã thay đổi so với mốc đầu v0.10 trước lượt tiếp tục (mtime 01:50:06 UTC); giữ nguyên bản hiện tại SHA-1 6c1924442d9c56623628c052df1aad06a5dd1955, không phục hồi đè save cũ. Không xác định tác nhân ghi save. ZIP không chứa ROM/SRAM/state/raw dump. Kết quả rebuild từ ZIP nằm trong package_validation.json.

## Phạm vi

Catalog {stats['done']+stats['keep']}/{stats['total']} (100%), todo/flag 0; 6 note ?, WARN {dict(warns)}. Chưa audit chéo và chưa xác nhận mọi nguồn chữ ngoài catalog. ALIGN-001/SOURCE-003 còn mở.

NOT_RUN: {', '.join(not_run)}. Kiểm tra v0.9 là bằng chứng lịch sử, không tính vào số liệu v0.10. Đây chưa phải full playthrough.

Mở SwordWorld2-English.sfc ở gốc dự án bằng reset hoặc save thường, giữ basename. BPS áp ROM Nhật sạch CB148365. Assertions và danh sách ảnh: status_help_v10_assertions.json, runtime_validation.json.
'''
 (R/f'reports/REPORT_{VERSION}.md').write_text(report,'utf8')
 print(f"PASS v0.10: {len(runs)} routes, 35 Help options, 651 stable HUD frames; CRC {binary['output']['crc32']}")

if __name__=='__main__':main()
