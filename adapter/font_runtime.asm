lorom

; Expanded SRAM holds render scratch, text staging and History; original 8 KiB
; gameplay-save allocation remains untouched.
org $80FFD8
db $06

; Initialize only the added render-state words on every reset. Original save
; bytes $700000..$701FFF remain untouched.
org $80804E
jsl init_fe_state

org $828A15
dw $0000,$24E5,$0000,$7FFF

org $82EA9C
jml detect_fe
nop #2

org $82E058
jml read_char
nop #2

org $C08000
init_fe_state:
rep #$20
lda #$0000
sta.l $702000
sta.l $702002
sta.l $702004
sta.l $702006
sta.l $702008
sta.l $70200A
sta.l $70200C
sta.l $70201C
sta.l $70201E
sta.l $702044
sta.l $70205C
sta.l $70205E
sta.l $702060
sta.l $702062
sta.l $702064
sta.l $702066
sta.l $702068
sta.l $70206A
sta.l $70206C
jsl init_fixed_ui
jsl history_clear
jsl $85D5DD
rtl

detect_fe:
rep #$30
jsr sync_fe_cursor
pha
and #$00FF
cmp #$0013
bne .original
pla
pha
cmp #$8013
bcc .original
cmp #$E413
bcs .original
pla
jml draw_fe
.original
pla
jsr native_to_fe
bcc .native
jml draw_fe
.native
pha
jsr flush_partial
pla
pha
lda $05C6
jml $82EAA2

read_char:
rep #$20
lda [$A1]
inc $A1
pha
and #$00FF
cmp #$0005
bcs .keep
lda.l $702000
and #$0007
beq .clear
jsr flush_partial
.clear
lda #$0000
sta.l $702000
.keep
pla
jml $82E05E

draw_fe:
; A = encoded pair xx13, where xx = ASCII + $60.
pha
lda $05C6
and #$0001
bne .large
pla
jml draw_fe_small
.large
lda.l $702002
bne .same_mode
jsr flush_partial
.same_mode
lda #$0001
sta.l $702002
pla
php
phb
phx
phy
rep #$30
; The callers keep window geometry in $24..$36 across character draws.
pha
ldx #$0016
.save_scratch
lda $20,x
pha
dex
dex
bpl .save_scratch
lda $19,s
inc $A1
sta [$A5]
inc $A5
inc $A5
xba
and #$00FF
sec
sbc #$0060
cmp #$007F
bcc .ascii_code
; Four escapes select UI symbols, and the fifth a one-pixel blank.
cmp #$0083
bne .symbol
lda #$001B
bra .ascii_code
.symbol
sec
sbc #$0063
.ascii_code
sta $20
tax
lda.l fe_widths,x
and #$00FF
sta $22
; Compact HUD numbers may consume their trailing blank column. Keep every
; white/shadow pixel intact; all other FE text retains its natural advance.
lda.l $70205E
beq .hud_digit_done
lda $20
cmp #$0030
bcc .hud_digit_done
cmp #$003A
bcs .hud_digit_done
dec $22
.hud_digit_done
lda $20
cmp #$0020
bne .ordinary_advance
lda.l $70201E
beq .ordinary_advance
sta $22
.ordinary_advance
lda $20
asl #5
tax
lda $05C6
and #$0001
bne .large_bitmap
txa
clc
adc #$4000
tax
.large_bitmap
stx $24
; Sync a preceding native half-tile (12-pixel Japanese glyph).
lda $05C4
bpl .no_half
and #$7FFF
sta $05C4
lda #$0004
sta.l $702000
.no_half
lda.l $702000
and #$0007
sta $26

; Set both top/bottom tilemap cells to the white/black FE palette.
lda $05C4
and #$03FF
ora #$3C00
ldx $05C2
pha
lda $05C6
and #$0001
beq .small_map
pla
sta.l $7E4000,x
bra .bottom_map
.small_map
pla
.bottom_map
clc
adc #$0020
sta.l $7E4040,x
lda $05C4
inc
and #$003F
cmp #$0020
bcc .normal_next
lda $05C4
clc
adc #$0021
bra .next_id
.normal_next
lda $05C4
inc
.next_id
and #$03FF
ora #$3C00
sta $28
lda $26
clc
adc $22
cmp #$0009
bcc .one_tile
lda $28
pha
lda $05C6
and #$0001
beq .small_map_right
pla
sta.l $7E4002,x
bra .bottom_map_right
.small_map_right
pla
.bottom_map_right
clc
adc #$0020
sta.l $7E4042,x
.one_tile
; Planar row buffer for current and right-hand tile, 64 bytes/scanline.
lda $05C4
and #$003F
asl
sta $2A
lda $05C4
and #$03C0
sec
sbc #$0200
asl #4
clc
adc $2A
sta $2A
lda $28
and #$003F
asl
sta $2C
lda $28
and #$03C0
sec
sbc #$0200
asl #4
clc
adc $2C
sta $2C
 ; Pre-shifted words preserve every original FE white/shadow pixel.
; X = glyph row table, Y = native planar buffer. DB is restored on return.
pea $7E7E
plb
plb
lda $26
xba
asl #4
clc
adc $24
tax
ldy $2A
lda $26
bne .blend_left
lda #$00FF
!row = 0
while !row < 16
 sta.w $E000+(!row*64),y
 !row #= !row+1
endif
.blend_left
!row = 0
while !row < 16
 lda.w $E000+(!row*64),y
 and.l fe_shift_mask+(!row*2),x
 ora.l fe_shift_bits+(!row*2),x
 sta.w $E000+(!row*64),y
 !row #= !row+1
endif
lda $26
clc
adc $22
cmp #$0009
bcc .rows_done
ldy $2C
!row = 0
while !row < 16
 lda.l fe_shift_right+(!row*2),x
 sta.w $E000+(!row*64),y
 !row #= !row+1
endif
.rows_done

lda $26
clc
adc $22
pha
and #$0007
sta.l $702000
pla
lsr #3
pha
asl
clc
adc $05C2
sta $05C2
pla
clc
adc $05C4
sta $05C4
and #$003F
cmp #$0020
bcc .advance_done
lda $05C4
clc
adc #$0020
sta $05C4
.advance_done
jsr remember_fe_cursor
lda #$C000
tsb $05C6
lda.l $7E70E9
sta.l $7E7121
ldx #$0000
.restore_scratch
pla
sta $20,x
inx
inx
cpx #$0018
bcc .restore_scratch
pla
ply
plx
plb
plp
rtl

; Some native list callers reposition $05C2 directly between independent
; strings, without a control byte. A pending VWF tile must not be reused by
; the next row. Keep normal same-position fragments (including names) joined.
sync_fe_cursor:
pha
lda.l $702000
and #$0007
beq .done
lda $05C2
cmp.l $70200A
bne .moved
lda $05C4
cmp.l $70200C
beq .done
.moved
lda.l $702002
beq .reset
lda $05C4
cmp.l $70200C
bne .reset
inc $05C4
lda $05C4
and #$003F
cmp #$0020
bcc .reset
lda $05C4
clc
adc #$0020
sta $05C4
.reset
lda #$0000
sta.l $702000
.done
pla
rts

remember_fe_cursor:
pha
lda $05C2
sta.l $70200A
lda $05C4
sta.l $70200C
pla
rts

flush_partial:
pha
lda.l $702000
and #$0007
beq .done
inc $05C4
lda.l $702002
bne .large_advance
dec $05C4
.large_advance
inc $05C2
inc $05C2
lda $05C4
and #$003F
cmp #$0020
bcc .reset
lda $05C4
clc
adc #$0020
sta $05C4
.reset
lda #$0000
sta.l $702000
.done
pla
rts

native_to_fe:
; Convert original Latin letters/digits (including generated fullwidth numbers)
; to the same FE advances. Keep source pointer consumption unchanged.
pha
phx
phy
lda $05C6
and #$0002
bne .sjis
lda $05,s
and #$00FF
cmp #$0020
bcs .single
sec
sbc #$000F
xba
tay
lda $05,s
xba
and #$00FF
pha
tya
clc
adc $01,s
tax
pla
lda.l fe_native_ascii,x
and #$00FF
beq .no
bra .yes
.single
tax
lda.l fe_native_ascii,x
and #$00FF
beq .no
dec $A1
bra .yes
.sjis
ldx #$0000
.scan
lda.l fe_sjis_ascii,x
beq .no
cmp $05,s
beq .found
inx #4
bra .scan
.found
lda.l fe_sjis_ascii+2,x
.yes
clc
adc #$0060
xba
ora #$0013
sta $05,s
ply
plx
pla
sec
rts
.no
ply
plx
pla
clc
rts

blend:
; shadow A, white $34. Native background=1, white=3, shadow=2.
sta $36
eor #$00FF
and.l $7EE000,x
ora $34
sep #$20
sta.l $7EE000,x
rep #$20
lda $34
ora $36
sep #$20
ora.l $7EE001,x
sta.l $7EE001,x
rep #$20
rts

warnpc $C08F00
org $C09000
fe_widths:
incbin "assets/fe_widths.bin"
org $C0A000
fe_bitmap:
incbin "assets/fe_white_shadow.bin"
org $C0C000
fe_native_ascii:
incbin "assets/fe_native_ascii.bin"
org $C0C600
fe_sjis_ascii:
incbin "assets/fe_sjis_ascii.bin"
fe_sjis_ascii_end:
org $C0E000
fe_small_bitmap:
incbin "assets/fe_small_white_shadow.bin"
incsrc "font_small.asm"

org $FB8000
fe_shift_mask:
incbin "assets/fe_shift_mask.bin"
org $FC8000
fe_shift_bits:
incbin "assets/fe_shift_bits.bin"
org $FD8000
fe_shift_right:
incbin "assets/fe_shift_right.bin"
