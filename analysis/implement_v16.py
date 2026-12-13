from pathlib import Path
import sys
sys.path[:0]=['tools','adapter']
from dis65816 import a2o
from codec import encode
r=next(Path('rom').glob('*.sfc')).read_bytes()
p=Path('adapter/field_ui.py');s=p.read_text();ed=[]
def edit(a,new,reason):
 old=r[a2o(a):a2o(a)+len(bytes.fromhex(new))].hex();ed.append(f'    (0x{a:06X}, {old!r}, {new!r}, {reason!r}),')
def jsl(a,d,reason):edit(a,'22'+d.to_bytes(3,'little').hex(),reason)
# Visibility after the native cursor teardown, with the normal caller close retained.
edit(0x82A744,'eaeaea','Do not hide the empty equipment message before acknowledgement')
jsl(0x82A740,0xFEDB00,'Empty equipment notification explicitly owns its visible modal')
# Shop initial and animated money share one FE renderer.
for a in [0x8DE65C,0x8DE69B,0x8DE804,0x8DE842,0x84D838,0x84D8B1]:jsl(a,0xFED800,'Guild money uses the isolated full FE currency row')
jsl(0x8DE684,0xFEDB00,'Guild crystal confirmation opens visible modal')
jsl(0x8DE82C,0xFEDB00,'Guild rune confirmation opens visible modal')
for a in [0x8DE629,0x8DE7C1]:jsl(a,0xFEC880,'Guild details update once per changed selection')
jsl(0x8DE64C,0xFEE500,'FE crystal name, MP quantity and aligned description')
jsl(0x8DE7DE,0xFEE680,'Rune description uses its own visible FE allocation')
jsl(0x8DE7EE,0xFEE700,'Rune title follows description without recycling its glyphs')
# Body boxes match the compact left header; preserve native bevel assets.
for a in [0x8DE98F,0x8DEACF]:
 b=r[a2o(a):a2o(a)+32];i=b.index(bytes.fromhex('08010a0e08'));edit(a+i,'08010b1506','Guild icon body starts below header and matches its width')
# Staff prerender is replaced by a bounded visible page.
edit(0x84D5E4,'1500','Staff body width matches header and avoids HUD')
edit(0x84D60A,'4c2ad6','Do not prerender the entire staff catalog offscreen')
jsl(0x84D5AE,0xFEE740,'Initialize Guild visible page and details cache')
jsl(0x84D666,0xFEE780,'Render staff details only on selection change')
jsl(0x84D66A,0xFEE800,'Full FE staff rows with separate native icon and range columns')
edit(0x84D63B,'0200','Staff cursor stays in left gutter')
edit(0x84D69C,'030a','Staff heading aligns with body labels')
edit(0x84D6A9,'1511','Staff old-region clear does not touch HUD')
# Discard visible rows retain native item identifiers and count.
jsl(0x82A5DB,0xFEE7C0,'Count inventory without allocating hidden tiny text')
jsl(0x82A63F,0xFEE840,'Full FE discard inventory rows')
edit(0x82A608,'1500','Discard body width matches header')
edit(0x82A61C,'0200','Discard cursor left of icon')
edit(0x82A6BE,'0302','Discard header aligns to label origin')
jsl(0x82A674,0xFEEA40,'Full FE discard confirmation item')
# Magic description follows spell text x5, clear remains bounded.
jsl(0x83CC7E,0xFEEA80,'Magic description aligns with spell names')
# FE staff strength and confirmation.
for a in [0x84D72E,0x84D895]:jsl(a,0xFEEA40,'Full FE staff name in strength and purchase confirmation')
jsl(0x84D827,0xFEEAC0,'Full FE strength values in dedicated glyph allocation')
# Keep native arrows away from FE two-digit strength at x16.
edit(0x84D7C6,'dc01','Strength arrows surround the value without covering it')
# Do not erase native bottom bevel on staff scroll.
jsl(0x84D672,0xFEC680,'Preserve staff bottom border after scrolling upload')
# Existing translated staff prompts align at x3, signed values native sources retained.
for a in [0x84D7B2,0x84D8C6]:edit(a,'0302','Staff prompt origin x3')
s=s.replace('EDITS = [','EDITS = [\n    # v16 Guild, bounded visible rows, modal ownership\n'+'\n'.join(ed),1);p.write_text(s)
# Extend dispatched animations by real callsites, not global replacement.
p=Path('adapter/field_v13.asm');s=p.read_text();s=s.replace('cmp #$0084\nbne .native\nlda $09,s\ncmp #$E2B0\nbeq .fe','cmp #$008D\nbeq .guild\ncmp #$0084\nbne .native\nlda $09,s\ncmp #$E2B0\nbeq .fe\ncmp #$D57D\nbeq .fe\nbra .native\n.guild\nlda $09,s\ncmp #$E6E6\nbeq .fe\ncmp #$E884\nbeq .fe');p.write_text(s)
asm='''
org $FEE500
guild_crystal:
php
rep #$30
pha
phx
phy
sta.l $702070
lda #$2200
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
lda #$0203
jsl $82E3B3
lda.l $702070
and #$00FF
asl
tax
lda.l $8397C6,x
sta $A1
lda #$0083
sta $A3
jsl $82DFF8
lda.l $702070
xba
and #$00FF
beq .description
sta $05E6
lda.w #.quantity
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
.description
lda #$0403
jsl $82E3B3
lda.l $702070
and #$00FF
asl
tax
lda.l $839E17,x
sta $A1
lda #$0083
sta $A3
jsl $82DFF8
ply
plx
pla
plp
rtl
.quantity
QTY
assert pc() < $FEE680
org $FEE680
guild_rune_description:
php
rep #$30
pha
phx
lda #$2200
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
lda #$0403
jsl $82E3B3
lda $03,s
and #$00FF
asl
tax
lda.l $83ED95,x
sta $A1
lda #$0083
sta $A3
jsl $82DFF8
plx
pla
plp
rtl
assert pc() < $FEE700
org $FEE700
guild_rune_title:
php
rep #$20
lda #$2260
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
jsl $82DFF8
plp
rtl
assert pc() < $FEE740
org $FEE740
guild_list_setup:
php
rep #$20
pha
lda #$FFFF
sta.l $702072
sta.l $702074
pla
plp
jsl $82DFF8
rtl
assert pc() < $FEE780
org $FEE780
guild_staff_details:
php
rep #$20
pha
cmp.l $702074
beq .done
sta.l $702074
lda $40
pha
stz $40
lda $03,s
jsl $83EB64
pla
sta $40
.done
pla
plp
rtl
assert pc() < $FEE7C0
org $FEE7C0
discard_count:
rep #$30
phx
lda #$FFFF
sta.l $702072
ldx #$0000
.loop
lda $1B95,x
beq .done
inx #2
cpx #$0050
bcc .loop
.done
txa
lsr
plx
rtl
assert pc() < $FEE800
org $FEE800
staff_page:
php
rep #$20
pha
lda #$0000
sta.l $702076
pla
plp
jml guild_inventory_page
org $FEE840
discard_page:
php
rep #$20
pha
lda #$0001
sta.l $702076
pla
plp
jml guild_inventory_page
org $FEE880
guild_inventory_page:
php
rep #$30
pha
phx
phy
lda $3A
cmp.l $702072
bne .render
jmp .done
.render
sta.l $702072
lda #$0002
sta $20
lda $063C
sta $22
lda #$0013
sta $24
lda $3E
inc
asl
sta $26
lda #$2120
sta $28
jsl $82E9FB
lda #$2280
sta $05C4
lda #$0001
sta $05C6
lda #$0000
sta.l $702000
sta.l $702078
.row
lda.l $702078
cmp $3E
bcc .valid
beq .valid
jmp .finish
.valid
clc
adc $3A
cmp $3C
bcc .entry
jmp .finish
.entry
asl
tax
lda.l $702076
beq .staff
lda $1B95,x
bra .item
.staff
lda.l $7ED000,x
.item
sta.l $70207A
and #$00FF
sta $24
lda #$0003
sta $20
lda.l $702078
asl
clc
adc $063C
sta $22
jsl $83843F
lda.l $702078
asl
clc
adc $063C
xba
ora #$0005
jsl $82E3B3
lda.l $702076
beq .range
lda.l $70207A
clc
jsl $83E36D
bra .next
.range
lda.l $70207A
and #$00FF
asl
tax
lda.l $83DB09,x
sta $A1
lda #$0083
sta $A3
jsl $82DFF8
lda.l $70207A
and #$00FF
asl #5
tax
lda.l $83D02A,x
sta $05E6
lda.l $702078
asl
clc
adc $063C
xba
ora #$0011
jsl $82E3B3
lda.w #.range_text
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
.next
lda.l $702078
inc
sta.l $702078
jmp .row
.finish
lda #$C000
tsb $05C6
.done
ply
plx
pla
plp
rtl
.range_text
RANGE
assert pc() < $FEEA40
org $FEEA40
full_fe_item:
php
rep #$20
pha
lda #$0001
tsb $05C6
pla
plp
clc
jml $83E36D
assert pc() < $FEEA80
org $FEEA80
magic_description_origin:
jsl $82DFF8
lda #$0205
jsl $82E3B3
rtl
assert pc() < $FEEAC0
org $FEEAC0
staff_strength_values:
lda #$2260
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
lda.w #.values
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
rtl
.values
VALUES
assert pc() < $FEEB40
'''
def db(t):return 'db '+','.join('$%02X'%b for b in encode(t))
asm=asm.replace('QTY',db(' ([c06:E605000140] MP)')).replace('RANGE',db('[c06:E605000122]-[c06:E705000122]')).replace('VALUES',db('[c03:1004][c06:E41E000122][c03:1006][c06:E81B000122]'))
with Path('adapter/field_v16.asm').open('a') as f:f.write(asm)
# Only named catalog rows are revised through audited apply.
import csv
rows={x['id']:x for x in csv.DictReader(open('data/master.tsv',encoding='utf-8-sig'),delimiter='\t')}
fix=[]
for k in ['U06E8B3','U06E8C6','U06E8D9']:
 fix.append((k,'[c03:0302][c0E:0180]'+rows[k]['en'],'Guild title x3, full FE after native tiny-font preamble'))
k='U0126D4';fix.append((k,rows[k]['en'].replace(' pieces of equipment.',' equipment item(s).'),'Preserve dynamic count and controls; singular/plural neutral equipment count'))
Path('audit/field_v16.tsv').write_text('id\ten\tnote\n'+''.join('\t'.join(x)+'\n' for x in fix),'utf8')
