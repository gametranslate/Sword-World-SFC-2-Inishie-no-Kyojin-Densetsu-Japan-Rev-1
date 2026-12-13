"""One-shot, guarded v0.10 status/help layout changes. Never rerun."""
from pathlib import Path
import csv,hashlib,json,shutil,sys,zipfile,re
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'tools'),str(R/'adapter')]
import lean
from dis65816 import a2o
from build import source
baseline=R/'analysis/v10_baseline'
assert not baseline.exists()
baseline.mkdir()
with zipfile.ZipFile(baseline/'source_v09.zip','w',zipfile.ZIP_DEFLATED) as z:
    for folder in ['adapter','data','tools','tests','reports','docs']:
        for p in (R/folder).rglob('*'):
            if p.is_file() and p.suffix in {'.py','.asm','.json','.tsv','.md','.bin'} and 'runtime' not in p.parts and '__pycache__' not in p.parts:
                z.write(p,p.relative_to(R))
protected={}
for p in [R/'rom/Sword World SFC 2 - Inishie no Kyojin Densetsu (Japan) (Rev 1).sfc',
          R/'SwordWorld2-English.sfc', R/'SwordWorld2-English-v0.9-menus-humanQA.bps',
          (Path.home()/'Documents/MesenCE/Saves/SwordWorld2-English.srm'),
          R/'analysis/creation_v03_user_report/user-save.srm']:
    b=p.read_bytes();protected[str(p)]=dict(size=len(b),sha1=hashlib.sha1(b).hexdigest())
(baseline/'protected_inputs.json').write_text(json.dumps(protected,indent=2),'utf8')
assert protected[str(R/'SwordWorld2-English.sfc')]['sha1']=='389b3650e2e2ade65ba526f7211d0341eac5deec'
shutil.copyfile(R/'SwordWorld2-English.sfc',baseline/'SwordWorld2-English-v0.9.sfc')
photos = [f'{i:02d}' for i in range(1, 6)]
photosdir=R/'analysis/field_v10_user_report';photosdir.mkdir()
for i,n in enumerate(photos,1):
    shutil.copyfile((R/'local-fixtures/v10')/f'{n}.png',photosdir/f'{i:02}.png')
def edit(rel,old,new):
    p=R/rel;s=p.read_text('utf8');assert old in s,(rel,old);p.write_text(s.replace(old,new),'utf8')
edit('adapter/font_runtime.asm','cmp #$DF13','cmp #$E313')
for rel in ['adapter/font_runtime.asm','adapter/font_small.asm']:
    edit(rel,'sbc #$0060\nsta $20', '''sbc #$0060
cmp #$007F
bcc .ascii_code
; Four reserved escapes select UI symbols stored in unused control slots.
sec
sbc #$0063
.ascii_code
sta $20''')
edit('tools/font_fe.py','out=ROOT/\'adapter/assets\';out.mkdir(exist_ok=True)',
     "sys.path.insert(0,str(ROOT/'adapter'))\n    from ui_icons import glyphs as icon_glyphs\n    icons=icon_glyphs()\n    out=ROOT/'adapter/assets';out.mkdir(exist_ok=True)")
edit('tools/font_fe.py',"g=glyphs.get(chr(code),glyphs[' ']);width.append(g['advance'])",
     "g=icons.get(code,glyphs.get(chr(code),glyphs[' ']));width.append(g['advance'])")
edit('adapter/codec.py','from extract_messages import ARGS,TABLE','from extract_messages import ARGS,TABLE\nfrom ui_icons import ICON_BYTES')
edit('adapter/codec.py',"if part=='[n]':result.append(4)","if part in ICON_BYTES:result.extend(ICON_BYTES[part])\n        elif part=='[n]':result.append(4)")
edit('adapter/codec.py','if op==0x13 and 0x80<=rom[p]<=0xde:',
     "icon=next((t for t,b in ICON_BYTES.items() if rom[p-1:p-1+len(b)]==b),None)\n        if icon:\n            out.append(icon);p+=len(ICON_BYTES[icon])-1\n        elif op==0x13 and 0x80<=rom[p]<=0xde:")
cfg=lean.load_cfg(R);cfg['token_widths'].update({'[icon:physical]':14,'[icon:mental]':14})
(R/'data/project.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2),'utf8')

rows={r['id']:r for r in lean.load_master(R)};audit=[]
def change(id,en,why):
    audit.append(dict(id=id,en_old=rows[id]['en'],en_new=en,reason=why+' ok:tokens'))
status=rows['U01405E']['en'].replace('Dmg Reduct','Dmg Red.').replace('030D0808','030C0809').replace('020D2808','020C2809')
status=status.replace('Phys. Res.','[icon:physical]').replace('Mental Res.','[icon:mental]')
change('U01405E',status,'Narrow left panel one tile; right labels and both viewports follow divider; shared resistance symbols')
tail='[c00:000302120601000000][c01:00][c02][c08:01011508]'
change('U01333B','Accuracy[n]Power[n]Critical[n]Bonus Dmg[n]Evasion[n]Armor[n]Dmg Reduct[n]XP[c03:0C0A]Dexterity[n]Agility[n]Intelligence[n]Strength[n]Vitality[n]Spirit[n][icon:physical] Phys. Res.[n][icon:mental] Mental Res.'+tail,'Help labels x3/x12; description x3 matches option text after its cursor')
change('U0138D3','Fighter[n]Thief[n]Ranger[n]Sage[n]Bard[c03:0C0A]Sorcerer[n]Shaman[n]Priest[c03:0C10]Falis[c03:1000]'+tail,'placeholder')
# Fixed positions keep all five divine patrons in full FE and clear of arrows.
audit[-1]['en_new']='Fighter[n]Thief[n]Ranger[n]Sage[n]Bard[c03:0C0A]Sorcerer[n]Shaman[n]Priest[c03:0C10]Falis[c03:1010]Cha Za[c03:0C12]Myrii[c03:1012]Marfa[c03:0C14]Rada'+tail
audit[-1]['reason']='Full FE gods with separate x11/x15 cursor columns; x3 header/body origin. ok:tokens'
change('U0136BD',rows['U0136BD']['en'].split('[c00:')[0]+tail,'Race Help body and description use matching margins')
change('G01360B','[icon:physical] Physical Resist[n]Resists poison and similar[n]effects. Higher is better.','Same physical resistance icon as Status; three-row description')
change('G013635','[icon:mental] Mental Resist[n]Higher values make magic[n]less likely to affect you.','Same mental resistance icon as Status; three-row description')
change('G013A7E','Music, song, and local lore.[n]Equip an instrument to sing[n]magical songs.','Retain skill meaning within three full FE lines')
change('G013B2F','Supreme god of order and[n]justice. Fought the dark god[n]in the age of myth.','Three-line full FE description')
change('G013B5B','God of war. Honors just battle;[n]condemns dishonor and[n]cowardice.','Three-line full FE description')
change('G013B90','God of knowledge. Rejects[n]barbarity; teaches an[n]intellectual way of life.','Three-line full FE description')
lean.write_tsv(R/'audit/field_v10_status_help.tsv',audit,['id','en_old','en_new','reason'])

from field_ui import EDITS
clean=source();extra=[]
def operand(a,new,why):
    b=bytes.fromhex(new);old=clean[a2o(a):a2o(a)+len(b)].hex()
    extra.append((a,old,new,why))
replacements={0x82C043:'0b',0x82C046:'0b',0x82C048:'0b',0x82C317:'0c',0x82C31B:'0c',0x82C319:'09'}
entries=[]
for a,old,new,why in EDITS:
    if a in replacements:new=replacements[a]
    entries.append((a,old,new,why))
for a in [0x82B32B,0x82B6AD,0x82B8C3]:operand(a,'03','Help labels start after cursor x2')
for a,h in [(0x82B337,18),(0x82B6B9,14),(0x82B8CF,14)]:operand(a,bytes([1,9,21,h]).hex(),'Help body is below description and matches its width')
for base,cols,n in [(0x82B2F7,2,16),(0x82B697,1,6),(0x82B889,3,18)]:
    old=clean[a2o(base):a2o(base)+2+n*3];new=bytearray(old)
    for i in range(n):
        k=2+i*3
        if new[k]&0x10:continue
        new[k+1]={3:2,12:11,17:15}[new[k+1]]
    operand(base,new.hex(),'Help cursor columns stay before full FE labels; native navigation flags preserved')
entries+=extra
p=R/'adapter/field_ui.py';s=p.read_text();start=s.index('EDITS = [');end=s.index('\n\ndef owned_ranges')
s=s[:start]+'EDITS = [\n'+''.join('    '+repr(t)+',\n' for t in entries)+']\n'+s[end:];p.write_text(s,'utf8')

p=R/'adapter/field_menus.asm';s=p.read_text()
# Move the numeric right edge from x96 to x84: native tile origin x7 +
# one ordinary FE space (4px), then the same measured 24px signed field.
start=s.index('.numbers\n');end=s.index('assert pc()',start)
numbers=[]
for i,(src,fmt) in enumerate([(0x1EE0,0x23),(0x1EF0,0xA3),(0x1EF1,0x23),(0x1EF2,0x23),(0x1EF3,0x23),(0x1EF4,0xA3),(0x1EF5,0x23),(0x1EF6,0x23),(0x1BE9,0x26)]):
    numbers += [3,7 if i<8 else 4,8+i*2,0x13,0x80,6,src&255,src>>8,0,1 if i<8 else 3,fmt]
numbers.append(15)
s=s[:start]+'.numbers\ndb '+','.join(f'${b:02X}' for b in numbers)+'\n'+s[end:]
start=s.index('.numbers\n',s.index('status_right_fe:'));end=s.index('assert pc()',start)
numbers=[]
for i in range(6):
    numbers += [3,16,8+i*2,6,0xE1+i,0x1E,0,1,0x22,0x13,0x8F,6,0xE7+i,0x1E,0,1,0x21]
for y,src in [(20,0x1EED),(22,0x1EEE)]:numbers +=[3,17,y,0x13,0x80,6,src&255,src>>8,0,1,0x22]
numbers +=[3,13,24,0x13,0x80,6,0xE6,5,0,3,0x26,15]
s=s[:start]+'.numbers\ndb '+','.join(f'${b:02X}' for b in numbers)+'\n'+s[end:]
start=s.index('status_clear_panels:');end=s.index('assert pc()',start)
part=s[start:end].replace('lda #$000C','lda #$000B').replace('lda #$000A','lda #$000B')
s=s[:start]+part+s[end:];p.write_text(s,'utf8')
edit('tests/test_field_ui.py','[c00:030D08081201002000]','[c00:030C08091201002000]')
edit('tests/test_field_ui.py','[c00:020D2808120300C000]','[c00:020C2809120300C000]')
edit('tools/release.py',"VERSION='v0.9-menus-humanQA'","VERSION='v0.10-status-help-humanQA'")
with (R/'DECISIONS.md').open('a',encoding='utf8') as f:
    f.write('\n2026-11-11: v0.10 Status left divider x11, values inset; resistance icons are original shield/head glyphs shared with Help. Help cursor x2, text/description x3, native frame width21; full FE patron names.\n')
bugs=lean.read_tsv(R/'bugs.tsv');cols=list(bugs[0])
for id,what in [('FIELD-015','Status panel width, numeric margins and resistance icons'),('FIELD-016','Stats Help frames, description alignment and shared icons'),('FIELD-017','Skill and race Help full FE, frames and cursor/text alignment')]:
    row={c:'' for c in cols};row.update(bug_id=id,build_crc32='411C285B',where=what,what=what,screenshot='analysis/field_v10_user_report/',status='open');bugs.append(row)
lean.write_tsv(R/'bugs.tsv',bugs,cols)
print('Prepared guarded v0.10 source and named audit; clean/live inputs preserved')
