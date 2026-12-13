; v16: measured field layout and explicit modal ownership.
org $FEE480
world_destination_frame:
php
rep #$30
pha
phx
lda #$0002
ldx #$066F
.member
pha
lda $00,x
bpl .counted
pla
clc
adc #$0004
pha
txa
clc
adc #$0032
tax
pla
cpx #$0737
bcc .member
pha
.counted
pla
cmp $26
bcc .draw
sta $26
.draw
plx
pla
plp
jsl $808D28
rtl
assert pc() < $FEE500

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
db $13,$80,$13,$88,$06,$E6,$05,$00,$01,$40,$13,$80,$13,$AD,$13,$B0,$13,$89,$0F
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
jsl numeric_arrow_cache_reset
php
rep #$20
pha
lda #$FFFF
sta.l $702072
sta.l $702074
sta.l $70207C
sta.l $7020EC
sta.l $702040
sta.l $702042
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
; Two fixed two-digit fields plus dash occupy 36px. Start at 128px so
; the final glyph ends at 164px, before the right bevel at 168px.
ora #$0010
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
db $06,$E6,$05,$00,$01,$22,$13,$8D,$06,$E7,$05,$00,$01,$40,$0F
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
lda #$0203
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
db $03,$10,$04,$06,$E4,$1E,$00,$01,$22,$03,$10,$06,$06,$E8,$1B,$00,$01,$22,$0F
assert pc() < $FEEB40

org $FEEB40
guild_header_clear:
jsl $82DFF8
php
rep #$30
pha
phx
phy
lda #$0002
sta $20
sta $22
lda #$0013
sta $24
lda #$0008
sta $26
lda #$2120
sta $28
jsl $82E9FB
ply
plx
pla
plp
rtl
assert pc() < $FEEC00

; Strength arrows still update every iteration. Rebuild the FE values and
; cost only when strength changes, so input edges survive until polling.
org $FEEC00
guild_strength_changed:
lda $1BE8
and #$00FF
cmp.l $70207C
bne .changed
jml $84D83C
.changed
sta.l $70207C
lda #$D83D
sta $A1
lda #$0084
sta $A3
jml $84D827
assert pc() < $FEEC80

org $FEEC80
shop_category_heading:
; Header also avoids native signed-number scratch at 2300. The HUD has
; already been copied to the compact cache before this allocation is used.
php
rep #$20
lda #$23C0
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
jsl $82DFF8
plp
rtl
assert pc() < $FEED00

org $FEED00
magic_enhancement_values:
php
rep #$20
lda #$2260
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
lda.w #.main
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
plp
rtl
.main
db $03,$11,$04,$06,$FD,$1B,$00,$02,$22,$03,$11,$06,$0F
assert pc() < $FEEDC0

org $FEEDC0
items_description:
jsl guild_crystal
php
rep #$30
pha
and #$00FF
asl
tax
pla
plp
rtl
assert pc() < $FEEE00

org $FEEE00
shop_scroll_positions:
jsl $81E0EF
php
rep #$20
pha
lda $0624
beq .done
; Native glyph-height heuristic fails after glyphs enter the compact cache.
; Always put the upper arrow in the blank row immediately above full FE text.
lda $063C
dec
asl #6
clc
adc #$0024
sta $0624
.done
pla
plp
rtl
assert pc() < $FEEE80

org $FEEE80
shop_scroll_upload:
jsl $82E44D
php
rep #$30
pha
phx
lda #$2120
ldx $0624
beq .down
sta.l $7E4000,x
.down
ldx $0628
beq .done
sta.l $7E4000,x
.done
plx
pla
plp
rtl
assert pc() < $FEEF00

org $FEEF00
instrument_heading:
lda #$2280
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
lda #$0203
jsl $82E3B3
jml $82DFF8
assert pc() < $FEEF40

org $FEEF40
magic_crystal_values:
php
rep #$20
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
plp
rtl
.values
db $03,$11,$04,$06,$FF,$1B,$00,$02,$22,$03,$11,$06,$06,$03,$1C,$00,$02,$22,$0F
assert pc() < $FEF000

org $FEF000
items_quantity:
php
rep #$20
pha
lda #$2240
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
pla
jsl $839753
; Native 9753 restores its entry flags, discarding the renderer dirty bits.
lda #$C000
tsb $05C6
plp
rtl
assert pc() < $FEF080

org $FEF080
enhancement_enter:
jsl numeric_arrow_cache_reset
jsl $82F7BE
php
rep #$20
lda #$FFFF
sta.l $702080
sta.l $702082
sta.l $702084
plp
rtl
assert pc() < $FEF0C0

org $FEF0C0
enhancement_changed:
rep #$20
lda $1C0A
cmp.l $702080
bne .changed
lda $1C0C
cmp.l $702082
bne .changed
lda $1C0E
cmp.l $702084
bne .changed
jml $83C8EF
.changed
lda $1C0A
sta.l $702080
lda $1C0C
sta.l $702082
lda $1C0E
sta.l $702084
jml $83C8AB
assert pc() < $FEF140
