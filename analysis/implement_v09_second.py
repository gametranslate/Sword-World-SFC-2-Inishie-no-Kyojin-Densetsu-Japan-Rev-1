from pathlib import Path
import sys,csv
sys.path[:0]=['adapter','tools']
from field_ui import EDITS
from dis65816 import a2o
c=next(Path('rom').glob('*.sfc')).read_bytes()
EDITS=[e for e in EDITS if e[0] not in [0x82BF2B,0x82BF2C,0x82BF34]]
def put(a,b,n):
 global EDITS
 b=bytes.fromhex(b);EDITS=[e for e in EDITS if e[0]!=a];EDITS.append((a,c[a2o(a):a2o(a)+len(b)].hex(),b.hex(),n))
put(0x82BF23,'5c00bbfeea','Single status indicator handles both pages')
put(0x82BFD0,'e000','Status header allocation 23C0 isolates it from numeric buffer 2200-227F')
put(0x83E91F,'0700','Selected equipment frame begins below compact description')
put(0x83E924,'1500','Selected equipment frame width matches Unequip')
put(0x83E92A,'e626e626','Selected list reserves a separate slot-label row')
# Above replacement is 4 bytes and covers start of JSL: use whole five-byte sequence instead.
EDITS=[e for e in EDITS if e[0]!=0x83E92A]
put(0x83E92A,'2200bffe eaea'.replace(' ',''),'Draw compact description and selected-item frame together')
# Six-byte hook replaces INC dp + JSL (2+4), helper retains height INC and adds one.
put(0x83E9CE,'0208','Selected slot label at x2/y8, clear of scrolling item rows')
put(0x83E9DC,'15','Selected list clear stops before HUD')
put(0x83E90A,'1200','Visible item viewport width18 leaves native side margins')
put(0x83E979,'0300','Item cursor has its own column before the icon')
put(0x83E97F,'0a00','Item rows start below the active slot label')
put(0x83E952,'2200c0fe','Skip unbounded offscreen glyph pre-render; render visible rows only')
put(0x83E9AA,'2220c0fe','Full FE visible equipment page with native icons')
put(0x83EBB4,'04','Equipment description clear height matches compact header')
put(0x83EBC2,'02','Equipment secondary description stays inside compact header')
p=Path('adapter/field_ui.py');tail=p.read_text().split('def owned_ranges():',1)[1];p.write_text('"""Guarded native field UI operands, Japan Rev 1."""\nfrom dis65816 import a2o\nEDITS = [\n'+''.join('    '+repr(e)+',\n' for e in EDITS)+']\n\ndef owned_ranges():'+tail,'utf8')
p=Path('adapter/field_menus.asm');s=p.read_text().replace('status_left_fe:\nrep #$30','status_left_fe:\nrep #$30\njsl status_clear_panels').replace('lda #$2280\nsta $05C4','lda #$2200\nsta $05C4',1)
s+='''
org $FEBF00
equipment_select_frames:
inc $26
inc $26
php
rep #$30
pha
pei ($20)
pei ($22)
pei ($24)
pei ($26)
lda #$0001
sta $20
sta $22
lda #$0015
sta $24
lda #$0006
sta $26
jsl $808D28
pla
sta $26
pla
sta $24
pla
sta $22
pla
sta $20
jsl $808D28
lda #$FFFF
sta.l $702026
pla
plp
rtl
assert pc() < $FEC000
org $FEC000
equipment_skip_offscreen:
rtl
org $FEC020
equipment_visible_page:
php
rep #$30
pha
phx
phy
lda $3A
cmp.l $702026
bne .render
jmp .done
.render
sta.l $702026
; Restore entire scrolling interior without touching its label or bevel.
lda #$0002
sta $20
lda #$000A
sta $22
lda #$0013
sta $24
lda $3E
asl
sta $26
lda #$0120
sta $28
jsl $82E9FB
lda #$22C0
sta $05C4
lda #$0001
sta $05C6
lda #$0000
sta.l $702000
sta.l $702028
.row
lda.l $702028
cmp $3E
bcs .finish
clc
adc $3A
cmp $3C
bcs .finish
asl
tax
lda.l $7ED000,x
sta.l $70202C
and #$00FF
sta $24
lda #$0003
sta $20
lda.l $702028
asl
clc
adc #$000A
sta $22
jsl $83843F
lda.l $702028
asl
clc
adc #$000A
xba
ora #$0006
jsl $82E3B3
lda.l $70202C
clc
jsl $83E36D
lda.l $702028
inc
sta.l $702028
bra .row
.finish
lda #$C000
tsb $05C6
.done
ply
plx
pla
plp
rtl
assert pc() < $FEC200
org $FEC200
status_clear_panels:
rep #$30
lda #$0001
sta $20
lda #$0007
sta $22
lda #$000C
sta $24
lda #$0014
sta $26
jsl $808D28
lda #$000C
sta $20
lda #$000A
sta $24
jsl $808D28
rtl
assert pc() < $FEC300
''';p.write_text(s,'utf8')
rows={r['id']:r for r in csv.DictReader(open('data/master.tsv',encoding='utf-8-sig'),delimiter='\t')}
old=rows['U01405E']['en'];new=old.replace('030D08081200000000','030D08081201002000')
with open('audit/field_v09_status_page2.tsv','w',encoding='utf8',newline='') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['id','en_old','en_new','reason']);w.writerow(['U01405E',old,new,'Alternate skill page uses full FE and an isolated allocation. ok:tokens'])
print('second implementation written')

