"""Data assertions supplement the separately recorded visual review."""
from pathlib import Path
import csv,hashlib,json,sys
from PIL import Image
R=Path(__file__).resolve().parents[1];P=sys.argv[1];E=sys.argv[2]
sys.path[:0]=[str(R/'tools'),str(R/'adapter')]
from codec import read_built
target=hashlib.sha1((R/'build/SwordWorld2-English.sfc').read_bytes()).hexdigest()
def folder(name):return R/'analysis'/((E+'_enhance') if name=='enhance' else (P+'_'+name))
def data(name,file):
 d=folder(name);r=json.loads((d/'run.json').read_text())
 assert r['sha1']==target and r['exit_code']==0,name
 return (d/file).read_bytes()
matrix=[]
for sex in range(2):
 for race in range(6):
  tag=f's{sex}r{race}';mode=race if race<4 else race-4
  rows=[line.split('\t') for line in data('boot_'+tag,'creation.tsv').decode().splitlines()]
  assert rows and all(list(map(int,r[2:5]))==[sex,race,mode] for r in rows),tag
  dice=json.loads(data('dice_'+tag,'dice_checks.json'))
  assert dice['rounds']==2 and dice['rolls']==(20 if mode==0 else 18),tag
  assert dice['phase']=='results' and dice['dice_palette_errors']==0,tag
  matrix.append(dict(sex=sex,race=race,background=(mode==0),rounds=2,rolls=dice['rolls']))
choices=[]
for index in range(2):
 lines=[r.split('\t') for r in data('choice'+str(index),'choices.tsv').decode().splitlines()]
 returns=[int(r[2]) for r in lines if r[1]=='return']
 assert returns==[index]
 assert [int(r[2]) for r in lines if r[0]=='1800']==[index]
 choices.append(dict(selection=index,returned=returns[0],back_did_not_select=True))
rows={r['id']:r for r in csv.DictReader((R/'data/master.tsv').open(encoding='utf8'),delimiter='\t')}
h=data('historylong2','history.bin')
for off,rid in [(0x7002,'M078_08D'),(0x7402,'M0C8_003')]:
 text,end=read_built(h,off)
 assert text==rows[rid]['en'].replace('[wait]','') and end<off+1022
stress=json.loads(data('historystress','assertions.json'))
assert stress['status']=='PASS' and stress['sha1']==target
# Private save fixture must survive a fresh emulator process and SRAM reload.
saved=data('savefixture','wram.bin');loaded=data('reloadfixture','wram.bin')
loaded64=data('reload64','wram.bin')
persistence=json.loads(data('reload64','persistence.json'))
assert persistence['status']=='PASS' and persistence['sha1']==target and persistence['persisted_bytes']==65536
for w in (saved,loaded,loaded64):
 assert int.from_bytes(w[0x7A1:0x7A4],'little')==7654
 assert w[0x1B95:0x1B97]==bytes.fromhex('2A01')
baseline=(R/'analysis/v18_baseline/live.srm').read_bytes()
assert data('field','sram.bin')[:0x2000]==baseline[:0x2000]
# Thief purchase adds item $0A and deducts 2000G; cancellation preserves both.
def inventory(w):return {w[i]:int.from_bytes(w[i+1:i+3],'little') for i in range(0x1B4D,0x1B83,3) if w[i]}
original=data('field','wram.bin');cancel=data('thief','wram.bin');purchase=data('thiefbuy','wram.bin')
money=lambda w:int.from_bytes(w[0x7A1:0x7A4],'little')
assert money(cancel)==money(original)==7490 and inventory(cancel)==inventory(original)
expected=inventory(original);expected[10]=expected.get(10,0)+1
assert money(purchase)==5490 and inventory(purchase)==expected
# Retain the complete Enchant arrow shape centered against the FE digits.
shape=['........']*4+['.#.#....','.#.##...','.#.###..','.#.####.','.#.###..','.#.##...','.#.#....']+['........']*5
for frame in ('02400','02800','03200','03600'):
 data('enhance',frame+'.png')
 im=Image.open(folder('enhance')/(frame+'.png')).convert('RGB')
 for y0 in (48,64):
  actual=[''.join('#' if im.getpixel((x,y))==(214,214,214) else '.' for x in range(152,160)) for y in range(y0,y0+16)]
  assert actual==shape,(frame,y0)
  ys=[y for y in range(y0,y0+16) for x in range(136,152) if im.getpixel((x,y))==(214,214,214)]
  assert ys and min(ys)==y0+3 and max(ys)==y0+11
proof=dict(status='PASS',rom_sha1=target,creation_matrix=matrix,choices=choices,
 history_full_translated_records=True,history_stress=stress,
 legacy_16k_save_gameplay_bytes_preserved=True,fresh_save_load_money=7654,fresh_save_load_equipment='012A',full_64k_sram_reload=persistence,
 enchant_whole_arrows_centered=True,enchant_tag=E+'_enhance',thief_purchase_money_delta=-2000,thief_purchase_item='0A +1',thief_cancel_unchanged=True,
 scope='Controlled runtime fixtures and sampled frames; visual conclusions require reviewed-image ledger.')
(R/'reports/v18_assertions.json').write_text(json.dumps(proof,indent=2),'utf8')
print('PASS: 12 creation branches, both choice results, History records/depth/navigation, legacy save and fresh save/load, Enchant arrow pixels')
