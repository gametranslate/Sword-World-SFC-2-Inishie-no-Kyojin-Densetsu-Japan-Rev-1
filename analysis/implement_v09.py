from pathlib import Path
import sys,csv,hashlib
R=Path.cwd();sys.path[:0]=['adapter','tools']
from field_ui import EDITS
from dis65816 import a2o
from codec import encode
clean=next(Path('rom').glob('*.sfc')).read_bytes()
assert hashlib.sha1(clean).hexdigest()=='a90412a32828fdf02968bf7b1f2efd57453ef031'
def put(a,new,note):
 global EDITS
 new=bytes.fromhex(new) if isinstance(new,str) else new
 old=clean[a2o(a):a2o(a)+len(new)]
 prior=[e for e in EDITS if e[0]==a]
 if prior:
  assert len(bytes.fromhex(prior[0][1]))==len(new)
  EDITS=[e for e in EDITS if e[0]!=a]
 EDITS.append((a,old.hex(),new.hex(),note))
for a,new in [(0x82E6E4,'0c25'),(0x82E6EB,'0d25'),(0x82E7A2,'2021')]:put(a,new,'Actor selection uses the regular arrow and plain window background')
# HDMA window clipping is inclusive; retain the outermost bevel pixel at x176.
a=0x81B76D;e=next(e for e in EDITS if e[0]==a);b=bytearray.fromhex(e[2]);b[:24*9]=bytes(0xAF if v==0xB0 else v for v in b[:24*9]);put(a,b,'Visible HUD window starts before its outer bevel; reveal timing unchanged')
put(0x82C03F,'06','Status header ends at the same y as the compact HUD')
put(0x82C043,'0c','Status left panel reserves three FE digit columns')
put(0x82C046,'0c','Status right panel starts beside widened left panel')
put(0x82C048,'0a','Status right border matches header and HUD boundary')
put(0x82BF2B,'5c00bbfe','One centered status page indicator')
put(0x82C122,'5c00b8feea','Full FE status values; preserve alternate skill page')
put(0x82C31E,'5c00b9feea','Full FE scores and XP; preserve alternate skill page')
put(0x82C317,'0d','Status right-label copy destination')
put(0x82C31B,'0d','Status right-label copy source')
put(0x82C319,'08','Status right-label copy interior width')
# Each pointer retains its original entry point; only the numeric renderer changes.
for a in [0x83DFD6,0x83E028,0x83E19F]:put(a,'80bc','Equipment full FE number stream')
for a in [0x83DFDB,0x83E02D,0x83E1A4]:put(a,'fe00','Equipment number stream bank')
put(0x83E03A,'6b','Full FE stream owns signed Accuracy/Evasion; skip native tiny blitters')
# Save-only confirmation; shop/battle confirmations keep original semantics.
put(0x82C8B2,'0700','Save choices start below the 6-row prompt')
put(0x82C8B6,'2200bdfe','Save confirmation renders full FE Yes/No')
for a in [0x82A7FC,0x82A7FF,0x82A802,0x82A805,0x82A808]:put(a,'02','System cursor moves left with labels')
put(0x82A80C,'03','System body origin aligns with field menu labels')
# Start with shared clear protection; high-byte stream lookahead is masked by native code.
p=Path('adapter/field_runtime.asm');s=p.read_text();start=s.index('field_clear_rect:');end=s.index('assert pc() < $FEB600',start)
s=s[:start]+'''field_clear_rect:
php
rep #$20
pha
lda $20
and #$001F
cmp #$0001
bne .interior
lda $22
and #$007F
cmp #$0001
bne .native
lda $24
and #$001F
cmp #$0017
bne .native
lda #$0015
sta $24
bra .native
.interior
cmp #$0002
bne .native
lda $22
and #$007F
cmp #$0002
bne .native
lda $24
and #$001F
cmp #$0015
bne .native
; x2+19 ends before the left panel's own right bevel, not in HUD x22.
lda #$0013
sta $24
.native
pla
plp
rep #$20
phx
phy
jml $82E9FF
'''+s[end:];p.write_text(s,'utf8')
# Status labels in existing translated record, via named audit.
rows={r['id']:r for r in csv.DictReader(open('data/master.tsv',encoding='utf-8-sig'),delimiter='\t')}
old=rows['U01405E']['en'];new=old.replace('[c0E:0100]','').replace('[c0E:0180]','').replace('030C0808','030D0808').replace('020C2808','020D2808')
with open('audit/field_v09_status_fe.tsv','w',encoding='utf8',newline='') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['id','en_old','en_new','reason']);w.writerow(['U01405E',old,new,'Full FE G/HP/MP; move both status viewports with right frame. ok:tokens'])
# Save bytes in source-controlled generated table; no clean-ROM input mutation.
p=Path('adapter/field_ui.py');tail=p.read_text().split('def owned_ranges():',1)[1]
p.write_text('"""Guarded native field UI operands, Japan Rev 1."""\nfrom dis65816 import a2o\nEDITS = [\n'+''.join('    '+repr(e)+',\n' for e in EDITS)+']\n\ndef owned_ranges():'+tail,'utf8')
def db(t):return 'db '+','.join('$%02X'%v for v in encode(t))+'\n'
asm='''; Full FE field submenu renderers. Original mode/branch and numeric sources retained.
org $FEB800
status_left_fe:
rep #$30
lda $0A4F
beq .primary
jml $82C21B
.primary
lda #$C213
sta $A1
lda #$0082
sta $A3
jsl $82DFF8
lda #$2280
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
lda.w #.numbers
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda #$C000
tsb $05C6
jml $82C212
.numbers
'''
left=''.join(f'[c03:09{8+i*2:02X}][c06:{a.to_bytes(3,"little").hex().upper()}01{fmt:02X}]' for i,(a,fmt) in enumerate([(0x1EE0,0x23),(0x1EF0,0xA3),(0x1EF1,0x23),(0x1EF2,0x23),(0x1EF3,0x23),(0x1EF4,0xA3),(0x1EF5,0x23),(0x1EF6,0x23)]))
asm+=db(left+'[c03:0618][c06:E91B000326]')+'assert pc() < $FEB900\n'
asm+='''org $FEB900
status_right_fe:
rep #$30
lda $0A4F
beq .primary
jml $82C47B
.primary
lda #$C316
sta $A1
lda #$0082
sta $A3
jsl $82DFF8
lda #$0001
sta $05C6
ldy #$0017
jsl $82C806
sta $05E6
ldy #$0019
jsl $82C810
sta $05E8
lda.w #.numbers
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda #$C000
tsb $05C6
jml $82C47A
.numbers
'''
right=''.join(f'[c03:11{8+i*2:02X}][c06:{(0x1EE1+i).to_bytes(3,"little").hex().upper()}0122]/[c06:{(0x1EE7+i).to_bytes(3,"little").hex().upper()}0140]' for i in range(6))
right+='[c03:1314][c06:ED1E000122][c03:1316][c06:EE1E000122][c03:0F18][c06:E605000326]'
asm+=db(right)+'assert pc() < $FEBB00\n'
asm+='''org $FEBB00
status_page_arrow:
; Normal two-row native arrow, centered at y136 on the stats right edge.
lda $0A4F
beq .right
lda #$650C
sta.l $7E442A
lda #$650D
bra .bottom
.right
lda #$250C
sta.l $7E442A
lda #$250D
.bottom
sta.l $7E446A
rtl
assert pc() < $FEBC00
org $FEBC80
'''
eq='[c0E:0180][c0E:0200]'+''.join(f'[c03:{x:02X}{y:02X}][c06:{a.to_bytes(3,"little").hex().upper()}01{fmt:02X}]' for x,y,a,fmt in [(8,2,0x1EF0,0xA3),(18,2,0x1EF1,0x23),(8,4,0x1EF2,0x23),(18,4,0x1EF3,0x23),(8,6,0x1EF4,0xA3),(18,6,0x1EF5,0x23)])
asm+=db(eq)+'assert pc() < $FEBD00\n'
# Reuse exact input/return semantics but draw under current prompt at x3.
src=Path('adapter/creation_runtime.asm').read_text();conf=src[src.index('record_erase_confirm:'):src.index('assert pc() < $FE9A00')]
conf=conf.replace('record_erase_confirm:','field_save_confirm:').replace('#$0009\nsta $24','#$0007\nsta $24').replace('#$0018','#$0003').replace('#$220E','#$2280').replace('#$002E','#$0004').replace('#$0003\nsta $05C6','#$0001\nsta $05C6')
asm+='org $FEBD00\n'+conf+'assert pc() < $FEBF00\n'
Path('adapter/field_menus.asm').write_text(asm,'utf8')
p=Path('adapter/patch.asm');s=p.read_text();assert 'field_menus.asm' not in s;p.write_text(s+'\nincsrc "field_menus.asm"\n','utf8')
# Signed pixel fields must account for the sign emitted by native number formatting.
p=Path('adapter/creation_runtime.asm');s=p.read_text();old='sta $20\nstz $22\n; X is the count';new='''sta $20
stz $22
lda [$A1]
bit #$0080
beq .unsigned
lda.l fe_widths+$2B
and #$00FF
sta $22
.unsigned
; X is the count''';assert old in s;s=s.replace(old,new);p.write_text(s,'utf8')
print('v09 first implementation written')

