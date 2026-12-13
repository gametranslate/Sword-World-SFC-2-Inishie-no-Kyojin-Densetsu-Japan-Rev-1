from pathlib import Path
import sys,csv
sys.path[:0]=['tools','adapter']
from dis65816 import a2o
clean=next(Path('rom').glob('*.sfc')).read_bytes()
p=Path('adapter/field_ui.py');s=p.read_text();edits=[]
def edit(a,new,why):
    b=bytes.fromhex(new)
    edits.append((a,clean[a2o(a):a2o(a)+len(b)].hex(),new,why))
edit(0x8090BF,'2200c8fe','Invalidate modal cursor pointers before clearing tiles and uploading HUD')
for a in [0x82B2E3,0x82B683,0x82B875,0x82AEB1,0x82AFDF]:
    edit(a,'2280c8fe','Refresh Help description only when table or selection changes')
edit(0x82AA1F,'2200c9fe60','Draw and erase Display/Sound markers inside native frame')
for a in [0x82AB2D,0x82AB30,0x82AB33,0x82AD0F,0x82AD12,0x82AD15]:
    edit(a,'02','Options cursor x2 before label x3')
for a in [0x82AB48,0x82AD2A,0x82A8CD]:
    edit(a,'03','Options first label aligns at x3')
edit(0x82A8A9,'01050402020c02090c020c0c020f080212','Display cursor moves with full-height controls')
edit(0x82A8CB,'16','Display/Sound frame contains full-height controls through row21')
for a in [0x82ABFD,0x82AC05,0x82AC0D]:
    edit(a,'0306','Current battle mode aligns below Battle Mode heading')
for a in [0x82AE01,0x82AE12,0x82AE27]:
    old=int.from_bytes(clean[a2o(a):a2o(a)+3],'little')
    edit(a,(old-4).to_bytes(3,'little').hex(),'Speed slider x10 inside frame')
for a in [0x82AE5B,0x82AE63,0x82AE6B]:
    edit(a,'031011','Battle speed extra text stays inside left frame')
edit(0x82AEFA,'010404020a0c020c0c020e080210','Battle modes: cursor before label and body below description')
edit(0x82AF0A,'03','Battle mode first label x3')
edit(0x82AF0B,'0a','Battle mode first row10')
edit(0x82AF19,'0109150a','Battle mode native body frame')
for a in [0x82AFA8,0x82AFB0]:
    edit(a,'031011','Battle mode guide label copy/clear follows its row')
edit(0x82B00C,'03','Battle icon guide labels align x3')
edit(0x82B018,'01091510','Battle icon guide body native frame below description')
for a in range(0x82AFF6,0x82B009,3):
    edit(a,'02','Battle guide cursor x2')
assert 'field-v11' not in s
s=s.replace('\n]\n','\n    # field-v11\n'+''.join('    '+repr(e)+',\n' for e in edits)+']\n')
p.write_text(s)
rows={r['id']:r for r in csv.DictReader(open('data/master.tsv',encoding='utf8'),delimiter='\t')}
def pos(x,y):return f'[c03:{x:02X}{y:02X}]'
def rail(x,y,n):return '[c0E:0100][c0E:0200]'+pos(x,y)+'[gED]'+'[gEE]'*(n-2)+'[gEF][c0E:0180]'
out=[]
def row(id,en):
    out.append(dict(id=id,en=en,note='field-v11: native frames, full FE controls, label x3/cursor x2; preserve settings semantics ok:tokens'))
row('U01333B',rows['U01333B']['en'].replace('[icon:physical] ','').replace('[icon:mental] ',''))
row('U012B4A','Speed'+pos(3,5)+'Battle Mode'+pos(3,10)+'Display / Sound[c09:00200A062001][c03:0020][c05:01]Dice Battle[n]Text Battle[n]Action Battle[c05:00]')
s='Movement Speed'+pos(3,7)+'Dialogue Speed'+pos(3,12)+'Battle Text Speed[c03:0020][c05:01]Wait for Button: On[n]Show Window: Off[c05:00]'
for y in [4,9,14]:s+=pos(3,y)+'Slow'+pos(18,y)+'Fast'+rail(10,y,5)
row('U012D2C',s)
s='Brightness'+pos(3,7)+'Window Color'+pos(3,18)+'Sound'+pos(3,4)+'Dark'+pos(17,4)+'Bright'+rail(10,4,5)
for label,y in [('Red',9),('Green',12),('Blue',15)]:s+=pos(3,y)+label+rail(10,y,10)
s+=pos(4,20)+'Mono'+pos(12,20)+'Stereo'
row('U0128D2',s)
row('U012F1D','Dice Battle'+pos(3,12)+'Text Battle'+pos(3,14)+'Action Battle[c03:0020][c05:02]Battle Icon Guide[c05:00][c00:000302120801000000][c01:00][c02][c08:01011508]')
row('U01301C',rows['U01301C']['en'].replace('[c00:000202150601000000]','[c00:000302120601000000]').replace('[c08:01011708]','[c08:01011508]'))
f=Path('audit/field_v11_options.tsv').open('w',encoding='utf8',newline='')
w=csv.DictWriter(f,fieldnames=['id','en','note'],delimiter='\t')
w.writeheader();w.writerows(out);f.close()
