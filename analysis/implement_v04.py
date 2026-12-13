from pathlib import Path
import sys,json,shutil,struct
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'tools'),str(R/'adapter')]
import lean
from dis65816 import a2o
clean=next((R/'rom').glob('*.sfc')).read_bytes()
backup=R/'analysis/v04_source_before';backup.mkdir(exist_ok=True)
for name in ['creation_runtime.asm','creation_ui.py','name_entry.py','font_runtime.asm']:
    shutil.copyfile(R/'adapter'/name,backup/name)

# Stay one complete character cell inside the right bevel.
p=R/'adapter/name_entry.py';s=p.read_text('utf8').replace('range(2,30,3)','(2,5,8,11,14,16,19,22,25,27)');p.write_text(s,'utf8')
from name_entry import texts
rows=lean.load_master(R);byid={r['id']:r for r in rows};fixes={}
def put(id,en):fixes[id]=en
def xy(x,y):return f'[c03:{x:02X}{y:02X}]'
def num(addr,size,fmt):return '[c06:'+struct.pack('<HBBB',addr,0,size,fmt).hex().upper()+']'
put('U03A4CF',texts()['U03A4CF'])
put('U01159F','Sword World SFC 2[c05:00]'+xy(3,5)+'Begin Adventure[n]Create Character[n]Erase Adventure Record[n]Copy Adventure Record')
labels=['Dexterity','Agility','Intelligence','Strength','Vitality','Spirit']
nums=''.join(xy(10,7+i*2)+num(0x1e70+i*2,1,0x22)+'/+'+num(0x1e71+i*2,1,0x40) for i in range(6))
nums+=xy(9,20)+num(0x1e7c,2,0x25)+xy(9,22)+num(0x1e7e,2,0x25)
labels_text=xy(2,7)+'[n]'.join(labels)+xy(2,20)+'Money[n]XP'+xy(16,7)+'Skills'+xy(16,20)+'Is this all right?'+xy(17,22)+'Yes'+xy(24,22)+'No'+xy(16,17)
# The native entry prints the first score before entering this direct alias.
# Restart all positioned fields, including score one, in its own allocation.
put('D03B3CF',nums+'[c0E:0180]'+labels_text)
put('U03B444',labels_text)
reg='Register Character[c01:01][c02]'+''.join(xy(10,12+i*2)+num(0x1e70+i*2,1,0x22)+'/+'+num(0x1e71+i*2,1,0x40) for i in range(6))
reg+=xy(9,24)+num(0x1e7c,2,0x25)+xy(22,12)+num(0x1e5e,2,0x25)+'[c0E:0180]'+xy(2,12)+'[n]'.join(labels)+'[n]Money'+xy(17,12)+'XP'+xy(22,7)+'Register[n]Start Over'
put('U03BFAC',reg)
put('U03B64B',byid['U03B64B']['en'].replace('[c06:5E1E000201]','[c06:5E1E000225]').replace('[c03:0D18]','[c03:0E18]'))
manual=''.join(xy(3 if i%2==0 else 9,8+(i//2)*4)+chr(65+i) for i in range(8))
manual+=''.join(xy(14,7+i*2)+label+': '+pair for i,(label,pair) in enumerate(zip(labels,['A+B','C+B','C+D','E+F','G+F','G+H'])))
put('D03AEE0',manual+'[c0E:0180]'+xy(14,20))
put('U03AF7A','Background'+xy(14,22)+'Money'+xy(15,24)+'Create'+xy(24,24)+'[c05:02]Help[c05:00]')
put('U03AF84',xy(14,22)+'Money'+xy(15,24)+'Create'+xy(24,24)+'[c05:02]Help[c05:00]')
audit=[dict(id=id,en_old=byid[id]['en'],en_new=en,reason='Human QA v0.4: full FE layout, aligned numeric fields, safe grid margins. ok:tokens') for id,en in fixes.items()]
lean.write_tsv(R/'audit/creation_v04_layout.tsv',audit,['id','en_old','en_new','reason'])

p=R/'adapter/creation_ui.py';s=p.read_text('utf8')
# Replace prior edits at the same source address instead of layering patches.
existing={}
for line in s.splitlines():
    if line.strip().startswith('(0x'):
        try:
            item=eval(line.strip().rstrip(','));existing[item[0]]=item
        except Exception:pass
def edit(a,data,why):
    data=bytes.fromhex(data) if isinstance(data,str) else bytes(data)
    existing[a]=(a,clean[a2o(a):a2o(a)+len(data)].hex(),data.hex(),why)
edit(0x829DAB,'5c0090feea','Queue native HDMA tables for the renderer VBlank')
edit(0x82E5F1,'220091feea','Commit queued record-window tables in VBlank before enabling HDMA')
edit(0x82959B,'1e','Main menu full width')
for a in [0x829610,0x829613,0x829616,0x829619]:edit(a,'02','Main choice cursor aligns with title')
# Standard frame tiles: no FE-palette border artwork or text in the bevel.
for a,data in [(0x829990,'091601091a0001'),(0x82999E,'0a0020091a16010309080e0180'),(0x8299AC,'0a0920091a160103090f0e0180'),(0x8299BA,'0a1220091a16010309160e0180'),(0x829B29,'0a1601091a0020'),(0x829B31,'0a1601091a0920'),(0x829B39,'0a1601091a1220'),(0x829B52,'091601091a0001')]:
    # Remove old component edits covered by this complete native command.
    for old in list(existing):
        if a<=old<a+len(bytes.fromhex(data)):del existing[old]
    edit(a,data,'Nine-column HUD snapshot with native frame margins')
edit(0x82A0D3,'1b1a','Initialize three nine-column, 26-row HUD snapshots')
edit(0x82A0BD,'01011506080107150708010e15070801151507','Record header/rows use full FE text margins')
edit(0x82A0DC,'15','Header text allocation remains native')
edit(0x82A0DD,'03','Record header vertically centered')
for a,data in [(0x829AA9,'0908'),(0x829AAD,'090f'),(0x829AB1,'0916')]:edit(a,data,'Empty record labels follow shifted rows')
for a in [0x82A0A8,0x82A0AB,0x82A0AE]:edit(a,bytes([clean[a2o(a)]+2]),'Record cursor follows shifted row')
edit(0x829D62,'447cb4','Portrait centered in shifted record row')
edit(0x829D02,'5a','Party sprites follow shifted record row')
for a in [0x82973F,0x829746,0x82974E,0x829755,0x82975D,0x829764]:
    # Exact clear-rect commands are inspected separately; do not blindly move bytes.
    pass
edit(0x829798,'07','Erase prompt follows two-tile row shift')
edit(0x829EEF,'b0','Right window mask follows wider HUD origin')
edit(0x87961F,'220081fe','Start moves the cursor directly to END, including an empty name')
edit(0x87AEB4,'15','Manual outer frame includes bottom controls')
boxes=b''.join(bytes([8,2 if i%2==0 else 8,7+(i//2)*4,6,4]) for i in [0,2,4,6,1,3,5,7])
edit(0x87AEB5,boxes,'Eight equal native boxes with labels and centered values inside')
edit(0x87AEDE,'030308','Manual first label position')
coords=[(5 if i%2==0 else 11,8+(i//2)*4) for i in range(8)]+[(23,20),(23,22)]
edit(0x87B388,bytes(v for pair in coords[:8] for v in pair),'Roll results aligned to equal cells')
edit(0x87B398,bytes(v for pair in coords[8:] for v in pair),'Background/Money results on their label rows')
edit(0x87B39C,b''.join(struct.pack('<H',y*64+x*2) for x,y in coords),'Dice positions follow result cells')
existing.pop(0x87B3AC,None)
edit(0x87B31D,'0e18','Create cursor aligned to new controls')
edit(0x87B320,'1718','Help cursor aligned to new controls')
edit(0x87B587,'10','Skill result heading aligned after wider stat names')
edit(0x87C0B3,'11','Registration skills align with XP')
edit(0x87B631,'1016','Yes cursor under prompt')
edit(0x87B634,'1716','No cursor under prompt')
edit(0x87B384,'25','Skill XP cost uses measured FE right-aligned field')
edit(0x87B4B0,'1010','Background heading follows wider stats')
# Full-height arrows instead of the native single bottom-tile arrow.
edit(0x879B4D,'220094feeaeeee','Left skill adjustment arrow uses a centered native two-tile cursor')
edit(0x879B5F,'224094feeaeeee','Right skill adjustment arrow uses a centered native two-tile cursor')
edit(0x82F925,'220095feea ea','Measured FE field padding for explicit numeric format $20')
start=s.index('EDITS = [');end=s.index('\nfor i in range(7):',start)
s=s[:start]+'EDITS = [\n'+''.join(f'    (0x{a:06X}, {old!r}, {new!r}, {why!r}),\n' for a,old,new,why in sorted(existing.values()))+']\n'+s[end:]
# Native window builder copied verbatim; only its return changes RTS -> RTL.
needle='    nav=a2o(0x87A8B3)'
extra="""    native=bytearray(clean[a2o(0x829DAB):a2o(0x829E5E)])
    assert native[-1]==0x60
    native[-1]=0x6B
    native[native.index(bytes.fromhex('a01004')):] if False else None
    rom[a2o(0xFE9200):a2o(0xFE9200)+len(native)]=native
    # Native tables begin after the 56-pixel header; three 56-pixel rows.
    rom[a2o(0x829E5E)]=56
    rom[a2o(0x829E6A)]=0
    rom[a2o(0x829EDE)]=56
    rom[a2o(0x829EEA)]=0

"""
s=s.replace(needle,extra+needle)
s=s.replace('(a2o(a),a2o(a)+4) for a in (0x87A235,0x87A298,0x87A2E0)', '(a2o(a),a2o(a)+4) for a in (0x87A235,0x87A298,0x87A2E0,0x829E5E,0x829E6A,0x829EDE,0x829EEA)')
p.write_text(s,'utf8')
print('Prepared source changes and named audit; apply audit before building.')
