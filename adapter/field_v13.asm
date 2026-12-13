; v13: retire old cursors, isolated dynamic text allocations, visible magic.
org $FED700
field_scroll_enter:
rep #$30
; The selection template clears x3 onward. Retire the old x2 header
; bitmap as well as its pointer (the pointer can already be zero here).
pha
lda #$2120
sta.l $7E4084
sta.l $7E40C4
sta.l $7E4104
sta.l $7E4144
pla
stz $0620
stz $0624
stz $0628
jsl $82F7BE
rtl

org $FED740
field_map_return:
php
rep #$20
stz $061A
jsl $8090BF
plp
rtl

org $FED780
equipment_numbers:
; Labels own 2200/2220; numbers own 2240/2260; items start at 2280.
lda #$2240
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
jsl $82DFF8
rtl

org $FED800
field_money:
php
rep #$30
pha
phx
phy
ldx #$0008
.save
lda $20,x
pha
dex #2
bpl .save
lda $22
dec
sta $22
lda #$0003
sta $20
lda #$0012
sta $24
lda #$0002
sta $26
lda #$2120
sta $28
jsl $82E9FB
lda $22
xba
ora #$0003
jsl $82E3B3
lda #$2240
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
lda.w #.text
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda #$C000
tsb $05C6
ldx #$0000
.restore
pla
sta $20,x
inx #2
cpx #$000A
bcc .restore
ply
plx
pla
plp
rtl
.text
db $13,$A7,$13,$80,$06,$E9,$1B,$00,$02,$40,$13,$80,$13,$8F,$13,$80,$06,$A1,$07,$00,$03,$40,$0F
assert pc() < $FED900

org $FED900
magic_setup:
; Keep the native spell-level computation, omit unbounded offscreen text.
php
rep #$30
lda #$FFFF
sta.l $702050
plp
jsl $83C3E7
rtl

org $FED940
magic_visible:
php
rep #$30
pha
phx
phy
lda $3A
cmp.l $702050
bne .render
jmp .done
.render
sta.l $702050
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
lda #$0000
sta.l $702000
sta.l $702052
lda #$0001
sta $05C6
.row
lda.l $702052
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
asl #2
tax
lda.l $7ED000,x
sta.l $702054
lda.l $7ED002,x
and #$00FF
sta.l $702056
lda #$0003
sta $20
lda.l $702052
asl
clc
adc $063C
sta $22
lda.l $702054
sta $24
jsl $838458
lda.l $702052
asl
clc
adc $063C
xba
ora #$0005
jsl $82E3B3
; Native name lookup, without native cost or tiny-font layout.
lda $1BFD
pha
stz $1BFD
lda.l $702054
jsl $83C5E5
pla
sta $1BFD
lda.l $702052
asl
clc
adc $063C
xba
ora #$0012
jsl $82E3B3
lda.w #.cost
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda.l $702052
inc
sta.l $702052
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
.cost
db $06,$56,$20,$70,$01,$22,$0F
assert pc() < $FEDB00

org $FEDB00
recruit_funds_open:
; Recruitment has already closed its portrait dialogue and cleared 061A.
; This new modal must opt into the field window before its first upload.
; The stock SEC/82DBA5 close still restores ordinary exploration visibility.
php
rep #$20
pha
lda #$0001
tsb $061A
lda #$00C0
trb $061A
stz $1BE5
pla
plp
jsl $82DFF8
rtl
assert pc() < $FEDB40

org $FEDB40
field_money_dispatch:
; The animation is shared with shops and unrelated event layouts. Only the
; inn payment and recruitment callers own the new x3/2240 FE layout.
; At entry: JSL return (3), animation's saved amount (2), caller return (3).
php
rep #$20
pha
lda $0B,s
and #$00FF
cmp #$0081
bne .inn
lda $09,s
cmp #$D12F
beq .fe
bra .native
.inn
cmp #$008D
beq .guild
cmp #$0084
bne .native
lda $09,s
cmp #$E2B0
beq .fe
cmp #$D57D
beq .fe
cmp #$DA65
beq .fe
bra .native
.guild
lda $09,s
cmp #$EE2C
bcc .guild_earlier
cmp #$F40E
bcc .fe
.guild_earlier
cmp #$ED77
beq .fe
cmp #$E6E6
beq .fe
cmp #$E884
beq .fe
.native
pla
plp
jml $84E305
.fe
pla
plp
jml field_money
assert pc() < $FEDBC0

org $FEDC00
magic_preview_setup:
; Category preview used to prerender all four lists into one glyph pool.
; Only the active category owns the visible pool now.
php
rep #$20
pha
lda #$FFFF
sta.l $702058
pla
plp
rtl

org $FEDC40
magic_preview:
php
rep #$30
pha
phx
phy
lda $42
cmp.l $702058
bne .render
jmp .done
.render
sta.l $702058
; Preserve category navigation state while native routines build spell records.
ldx #$0026
.save
lda $20,x
pha
dex #2
bpl .save
lda $063C
pha
jsl $83BF84
jsl magic_setup
; Clear the preceding category's extent with the native transparent tile.
; Native frame artwork; cap at y26 while short lists stay compact.
lda #$0001
sta $20
lda #$0007
sta $22
lda #$0015
sta $24
lda #$0014
sta $26
lda #$0100
sta $28
jsl $82E9FB
lda $3C
bne .nonempty
inc
.nonempty
cmp #$0009
bcc .count
lda #$0008
.count
dec
sta $3E
inc #3
asl
sta $26
jsl $808D28
stz $3A
lda #$0008
sta $063C
jsl magic_visible
pla
sta $063C
ldx #$0000
.restore
pla
sta $20,x
inx #2
cpx #$0028
bcc .restore
.done
ply
plx
pla
plp
rtl
assert pc() < $FEDD40
