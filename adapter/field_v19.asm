; Shared target HUD and complete battle sentences retain native gameplay.
org $FEF600
record_whole_wipe:
php
rep #$30
pha
phx
phy
; Both window edges use the same 224-line direct HDMA table. There is no
; special case for the selected save slot, header, or party HUD.
lda #$2700
sta $4350
lda #$2900
sta $4360
lda #$7800
sta $4352
sta $4362
sep #$20
lda #$71
sta $4354
sta $4364
lda #$FF
sta.l $717800
lda #$E1
sta.l $717880
lda #$00
sta.l $7178E2
rep #$20
lda #$0000
pha
.frame
ldx #$0000
ldy #$0001
.line
txa
lsr #2
sta $20
lda $01,s
sec
sbc $20
bpl .positive
lda #$0000
.positive
cmp #$0100
bcc .bounded
lda #$00FF
.bounded
sep #$20
phx
tyx
sta.l $717800,x
plx
rep #$20
iny
cpy #$0080
bne .next
iny
.next
inx
cpx #$00E0
bcc .line
jsl $82E44D
lda $01,s
clc
adc #$0007
sta $01,s
cmp #$0150
bcc .frame
pla
; The following native transition expects indirect HDMA. Restore its
; configuration with completely black windows until the map is ready.
lda #$2740
sta $4350
lda #$2940
sta $4360
lda #$0000
sta $4352
lda #$0400
sta $4362
sep #$20
lda #$7F
sta $4354
sta $4364
lda #$FF
sta.l $7F0410
sta.l $7F0411
ldx #$006F
.black
sta.l $7F0010,x
dex
bpl .black
rep #$20
ply
plx
pla
plp
jml $829F31
assert pc() < $FEF800

org $FEF800
target_hud_setup:
lda.w #.viewport
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
rtl
.viewport
db $00,$00,$17,$02,$07,$04,$01,$00,$00,$00,$01,$00,$02,$0F
assert pc() < $FEF840

org $FEF840
target_hud_frame:
lda $00
sta $20
lda $02
sta $22
lda $04
sta $24
lda $06
sta $26
jml $808D28
assert pc() < $FEF880

org $FEF880
target_hud_text:
rep #$30
stx $CC
lda #$2200
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
lda #$0218
jsl $82E3B3
lda $02,x
jsl $82E867
lda $10,x
and #$00FF
sta $05E6
lda $11,x
and #$00FF
sta $05E8
lda #$0417
jsl $82E3B3
jsl field_hud_spacing
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda #$0000
sta.l $70201E
sta.l $70205E
jml $8091E1
assert pc() < $FEF940

org $FEF940
battle_attack_sentence:
phy
ldy $D0
lda $0002,y
jsl $82E867
lda #$CD27
sta $A1
lda #$008F
sta $A3
jsl battle_draw_verb
ldy $D2
lda $0002,y
jsl $82E867
lda.w #.period
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
ply
rtl
.period
db $13,$8E,$0F

battle_draw_verb:
jsl $82DFF8
; The narrow log has three 16px lines. Keep the target and its period
; together on line two, even when either participant uses the widest name.
lda $0737
bpl .done
lda #$0403
jsl $82E3B3
.done
rtl
assert pc() < $FEF9C0

org $FEF9C0
battle_portrait_name:
pha
lda #$23C0
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
lda #$0703
jsl $82E3B3
pla
jml $82E867
assert pc() < $FEFA00

; Battle flag $1CF4 bit15 is set by native encounter setup and cleared by
; every battle exit. Restore the HUD before a tilemap is published; keep a
; snapshot to avoid rebuilding unchanged glyphs on each cursor blink.
; $71:7900..7AD3 holds 26 packed rows of nine tilemap words (468 bytes).
; Metadata $71:7B00..7B23 and validity $70:206C never overlap History/wipe.
org $FEFA00
battle_hud_refresh:
php
rep #$30
pha
lda $1CF4
bmi .active
lda #$0000
sta.l $70206C
pla
plp
rtl
.active
phx
phy
ldx #$0000
.save_dp
lda $20,x
pha
inx #2
cpx #$0018
bcc .save_dp
pei ($A1)
pei ($A3)
lda $05E6
pha
lda $05E8
pha
lda.l $702000
pha
lda.l $702002
pha
lda.l $702010
pha
lda.l $70200A
pha
lda.l $70200C
pha
lda.l $70201E
pha
lda.l $70205E
pha
lda.l $70206C
beq .redraw
lda #$7B00
sta $24
lda #$0071
sta $26
ldx #$066F
ldy #$0000
.check_member
lda $00,x
cmp [$24],y
bne .redraw
iny #2
lda $02,x
cmp [$24],y
bne .redraw
iny #2
lda $10,x
cmp [$24],y
bne .redraw
iny #2
txa
clc
adc #$0032
tax
cpx #$079B
bcc .check_member
lda #$7900
sta $24
lda #$006C
sta $20
ldy #$0000
.check_row
ldx $20
lda #$0009
sta $22
.check_tile
lda.l $7E4000,x
cmp [$24],y
bne .redraw
inx #2
iny #2
dec $22
bne .check_tile
lda $20
clc
adc #$0040
sta $20
cmp #$06EC
bcc .check_row
brl .restore
.redraw
; The native frame fills only the actual party height. Clearing all six
; slots here would erase the lower log for a party of four or fewer.
jsl field_fe_hud
lda #$7B00
sta $24
lda #$0071
sta $26
ldx #$066F
ldy #$0000
.store_member
lda $00,x
sta [$24],y
iny #2
lda $02,x
sta [$24],y
iny #2
lda $10,x
sta [$24],y
iny #2
txa
clc
adc #$0032
tax
cpx #$079B
bcc .store_member
lda #$7900
sta $24
lda #$006C
sta $20
ldy #$0000
.store_row
ldx $20
lda #$0009
sta $22
.store_tile
lda.l $7E4000,x
sta [$24],y
inx #2
iny #2
dec $22
bne .store_tile
lda $20
clc
adc #$0040
sta $20
cmp #$06EC
bcc .store_row
lda #$0001
sta.l $70206C
.restore
pla
sta.l $70205E
pla
sta.l $70201E
pla
sta.l $70200C
pla
sta.l $70200A
pla
sta.l $702010
pla
sta.l $702002
pla
sta.l $702000
pla
sta $05E8
pla
sta $05E6
pla
sta $A3
pla
sta $A1
ldx #$0016
.restore_dp
pla
sta $20,x
dex #2
bpl .restore_dp
ply
plx
pla
plp
rtl
assert pc() < $FEFC00

org $FEFC00
battle_log_frame:
lda $0737
bmi .tall
lda.w #.wide
bra .draw
.tall
lda.w #.tall_party
.draw
sta $A1
lda #$00FE
sta $A3
jml $82DFF8
.wide
db $00,$00,$03,$14,$1B,$06,$03,$00,$00,$00,$01,$00,$02,$08,$01,$13,$1E,$08,$0F
.tall_party
db $00,$00,$03,$02,$11,$06,$03,$00,$00,$00,$01,$00,$02,$08,$01,$01,$15,$08,$0F
assert pc() < $FEFD00

org $FEFD00
battle_log_clear:
lda $0737
bmi .tall
lda.w #.wide
bra .draw
.tall
lda.w #.tall_party
.draw
sta $A1
lda #$00FE
sta $A3
jml $82DFF8
.wide
db $08,$01,$13,$1E,$08,$09,$01,$13,$1E,$08,$00,$01,$0F
.tall_party
db $08,$01,$01,$15,$08,$09,$01,$01,$15,$08,$00,$01,$0F
assert pc() < $FEFE00
