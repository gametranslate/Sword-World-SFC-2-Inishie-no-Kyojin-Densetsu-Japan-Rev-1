; Native horizontal arrows shifted up four pixels to the FE digit baseline.
; Keep the native silhouette; translate its light/shade pixels to FE white/black.
; X is the lower tilemap cell. Dynamic cache allocation protects both halves.
org $C0F180
field_numeric_arrow:
php
rep #$30
pha
phx
phy
txa
sta.l $70208A
lda.l $7E4000,x
pha
; Fourteen arrow cells: two Strength plus twelve enhancement/crystal cells.
txa
cmp #$01DE
beq .strength_left
cmp #$01E4
beq .strength_right
sec
sbc #$01E0
lsr #6
pha
txa
and #$0004
lsr #2
clc
adc $01,s
inc #2
ply
bra .slot
.strength_left
lda #$0000
bra .slot
.strength_right
lda #$0001
.slot
pha
asl
clc
adc $01,s
asl
tax
pla
txa
sta.l $70208E
pla
cmp.l $702098,x
bne .changed
lda.l $70209A,x
phx
jsr .map_x
sta.l $7E3FC0,x
plx
lda.l $70209C,x
jsr .map_x
sta.l $7E4000,x
jmp .done
.changed
sta.l $702098,x
jsr .map_x
pha
and #$BFFF
cmp #$250E
beq .arrow
pla
lda #$2120
sta.l $7E3FC0,x
sta.l $7E4000,x
jmp .remember
.arrow
pla
and #$4000
beq .right
lda #$0020
.right
sta.l $702088
lda #$2120
sta.l $7E3FC0,x
sta.l $7E4000,x
jsr small_build_usage
; Native arrow writers temporarily replace lower cache references. Pin both
; halves of every live arrow so a changed neighbor cannot recycle them.
ldx #$0000
.pin
lda.l $702098,x
and #$BFFF
cmp #$250E
bne .pin_next
lda.l $70209A,x
jsr .pin_tile
lda.l $70209C,x
jsr .pin_tile
.pin_next
inx #6
cpx #$0054
bcc .pin
lda #$0001
sta.l $702044
lda.l $70208A
sec
sbc #$0040
tax
jsr small_tile
sec
sbc #$012D
asl #4
tax
lda.l $702088
tay
jsr .copy_half
lda.l $70208A
tax
jsr small_tile
sec
sbc #$012D
asl #4
tax
jsr .copy_half
lda #$0000
sta.l $702044
lda #$0001
sta.l $702004
.remember
jsr .map_x
lda.l $7E3FC0,x
pha
lda.l $7E4000,x
pha
lda.l $70208E
tax
pla
sta.l $70209C,x
pla
sta.l $70209A,x
.done
ply
plx
pla
plp
rtl
.map_x
pha
lda.l $70208A
tax
pla
rts
.pin_tile
phx
and #$03FF
sec
sbc #$012D
cmp #$00BC
bcs .pin_done
tax
sep #$20
lda #$01
sta.l $703F00,x
rep #$20
.pin_done
plx
rts
.copy_half
lda #$0008
sta.l $70208C
.copy
phy
tya
phx
tax
lda.l .pixels,x
plx
sta.l $702100,x
ply
inx #2
iny #2
lda.l $70208C
dec
sta.l $70208C
bne .copy
rts
.pixels
; Four empty rows, native eight-pixel arrow, four empty rows.
dw $00FF,$00FF,$00FF,$00FF,$50FF,$58FF,$5CFF,$5EFF
dw $5CFD,$58FB,$50F7,$00AF,$00FF,$00FF,$00FF,$00FF
; Horizontal mirror, including the native trailing shade.
dw $00FF,$00FF,$00FF,$00FF,$0AFF,$1AFF,$3AFF,$7AFF
dw $3ABF,$1ADF,$0AEF,$00F5,$00FF,$00FF,$00FF,$00FF
assert pc() < $C0F400

org $C0F400
numeric_arrow_cache_reset:
php
rep #$30
pha
phx
ldx #$0000
lda #$FFFF
.clear
sta.l $702098,x
inx #2
cpx #$0054
bcc .clear
plx
pla
plp
rtl

org $FEF140
enhancement_arrows_upload:
php
rep #$30
pha
phx
lda $3C
sta.l $702090
ldx #$01E0
.row
jsl field_numeric_arrow
inx #6
jsl field_numeric_arrow
txa
clc
adc #$007A
tax
lda.l $702090
dec
sta.l $702090
bne .row
plx
pla
plp
jml $82E44D
assert pc() < $FEF1C0

org $FEF1C0
strength_arrows_upload:
php
rep #$30
phx
ldx #$01DE
jsl field_numeric_arrow
ldx #$01E4
jsl field_numeric_arrow
plx
plp
jml $82E44D
assert pc() < $FEF200

org $FEF200
crystal_arrows_upload:
php
rep #$30
phx
ldx #$01E0
jsl field_numeric_arrow
ldx #$01E6
jsl field_numeric_arrow
plx
plp
jml $82E44D
assert pc() < $FEF240

org $FEF240
crystal_arrows_enter:
jsl numeric_arrow_cache_reset
jml $82F7BE
assert pc() < $FEF280

org $FEF280
sell_quantity_enter:
jsl numeric_arrow_cache_reset
php
rep #$20
lda #$FFFF
sta.l $7020EC
lda #$2200
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
jsl $82DFF8
plp
rtl
assert pc() < $FEF2C0

org $FEF2C0
sell_quantity_changed:
lda.l $7F6002
cmp.l $7020EC
bne .changed
jml $8DF2A2
.changed
sta.l $7020EC
lda #$F7E2
sta $A1
jml $8DF265
assert pc() < $FEF300

org $FEF300
sell_quantity_value:
; Position first, then reserve both full-height tile halves at $22C0/$22E0.
; Neither may alias the title at $2280/$22A0 or the price at $2240/$2260.
lda #$0611
jsl $82E3B3
lda #$F7E8
sta $A1
lda #$22C0
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
jml $82DFF8
assert pc() < $FEF340

org $FEF340
sell_equipment_money:
php
rep #$20
pha
lda $1BE9
cmp.l $7020EC
beq .done
sta.l $7020EC
jsl field_money
.done
pla
plp
rtl
assert pc() < $FEF400

org $FEF400
sell_owned_count:
lda #$2260
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
jml $82DFF8
assert pc() < $FEF440
