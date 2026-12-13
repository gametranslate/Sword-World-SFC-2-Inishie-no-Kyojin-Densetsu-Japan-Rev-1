; Eight-pixel VWF uses 186 tiles: $12D..$1E8 excluding $12E and $136.
; Static slash/G and four shared Yes/No tiles are protected from allocation.
; Native numeric blitters use $121..$12C without calling the text renderer.
; Those twelve tiles are fixed FE digits/signs; $120 and $1ED..$1FF stay reserved.
; It cannot use the large renderer's allocator: small native windows reuse its
; allocation base, which overwrites already visible large titles. This cache
; allocates only tiles not referenced by the visible text tilemap or its
; offscreen list rows ($7E4000..$7E4FFF). Shops build rows at offset $0800
; before copying them into the visible page; these tiles must stay reserved.
; $120 is the engine's blank-space/fill tile and must remain unchanged.
; SRAM extension: $2100..$2EEF tile pixels, $3F00..$3FDE occupancy bitmap.
org $C09080
draw_fe_small:
php
phb
phx
phy
rep #$30
pha
ldx #$0016
.save
lda $20,x
pha
dex #2
bpl .save
lda.l $702002
beq .same_mode
jsl small_flush_large
.same_mode
lda #$0000
sta.l $702002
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
lda $20
asl #5
clc
adc #$0010
sta $24
lda.l $702000
and #$0007
sta $26
lda $05C2
clc
adc #$0040
tax
jsr small_tile
sec
sbc #$012D
asl #4
sta $2A
lda $26
bne .keep_left
ldx $2A
jsr clear_small_tile
.keep_left
lda $26
clc
adc $22
cmp #$0009
bcc .no_right_tile
lda $05C2
clc
adc #$0042
tax
jsr small_tile
sec
sbc #$012D
asl #4
sta $2C
tax
jsr clear_small_tile
.no_right_tile
lda #$0008
sta $2E
.row
ldx $24
lda.l fe_small_bitmap,x
and #$00FF
xba
sta $30
lda.l fe_small_bitmap+1,x
and #$00FF
xba
sta $32
ldx $26
beq .shifted
.shift
lsr $30
lsr $32
dex
bne .shift
.shifted
lda $30
xba
and #$00FF
sta $34
lda $32
xba
and #$00FF
ldx $2A
jsr blend_small
lda $26
clc
adc $22
cmp #$0009
bcc .row_done
lda $30
and #$00FF
sta $34
lda $32
and #$00FF
ldx $2C
jsr blend_small
.row_done
inc $24
inc $24
inc $2A
inc $2A
inc $2C
inc $2C
dec $2E
bne .row
lda $26
clc
adc $22
pha
and #$0007
sta.l $702000
pla
lsr #3
asl
clc
adc $05C2
sta $05C2
jsr remember_fe_cursor
lda #$0001
sta.l $702004
lda.l $7E70E9
sta.l $7E7121
ldx #$0000
.restore
pla
sta $20,x
inx #2
cpx #$0018
bcc .restore
pla
ply
plx
plb
plp
rtl

small_flush_large:
jsr flush_partial
rtl

clear_small_tile:
phy
ldy #$0008
lda #$00FF
.loop
sta.l $702100,x
inx #2
dey
bne .loop
ply
rts

blend_small:
sta $36
eor #$00FF
and.l $702100,x
ora $34
sep #$20
sta.l $702100,x
rep #$20
lda $34
ora $36
sep #$20
ora.l $702101,x
sta.l $702101,x
rep #$20
rts

small_tile:
; X=tilemap byte position. Return tile id, preserving all scratch up to $2E.
phx
phy
lda.l $7E4000,x
and #$3C00
cmp #$3C00
bne .allocate
lda.l $7E4000,x
and #$03FF
cmp #$012D
bcc .allocate
cmp #$01E9
bcs .allocate
cmp #$012E
beq .allocate
cmp #$0136
bne .return
.allocate
lda.l $702044
bne .usage_ready
jsr small_build_usage
.usage_ready
lda.l $702064
tax
.find
cpx #$00BC
bcs .exhausted
cpx #$0001
beq .skip_fixed
cpx #$0009
beq .skip_fixed
lda.l $703F00,x
and #$00FF
beq .free
.skip_fixed
inx
cpx #$00BC
bcc .find
; This flag must stay zero in validation. Do not corrupt another memory area.
.exhausted
lda #$0001
sta.l $702008
ldx #$0000
.free
sep #$20
lda #$01
sta.l $703F00,x
rep #$20
txa
inc
sta.l $702064
dec
clc
adc #$012D
pha
lda $05,s
tax
lda $01,s
ora #$3C00
sta.l $7E4000,x
pla
.return
ply
plx
rts
small_build_usage:
ldx #$0000
lda #$0000
sta.l $702064
.clear_usage
sta.l $703F00,x
inx #2
cpx #$00E0
bcc .clear_usage
ldy #$0000
.scan
tyx
lda.l $7E4000,x
and #$3C00
cmp #$3C00
bne .next
lda.l $7E4000,x
and #$03FF
sec
sbc #$012D
cmp #$00C0
bcs .next
tax
sep #$20
lda #$01
sta.l $703F00,x
rep #$20
.next
iny #2
cpy #$1000
bcc .scan
rts
assert pc() < $C0A000

; Upload after the stock large-font DMA, on a separately synchronized vblank.
org $82E568
jml upload_small
nop
org $C0D000
upload_small:
jsl upload_small_only
rep #$20
lda #$C000
jml $82E56D
upload_small_only:
rep #$20
lda.l $702004
beq .done
lda #$0000
sta.l $702004
sep #$20
lda #$80
sta.l $002115
rep #$20
lda #$6968
sta.l $002116
lda #$1801
sta.l $004300
lda #$2100
sta.l $004302
sep #$20
lda #$70
sta.l $004304
rep #$20
lda #$0C00
sta.l $004305
lda #$0001
tsb $9F
jsl $82E578
.done
rep #$20
rtl

; Map/menu transitions reload the native font after the compact HUD is drawn.
; Restore the compact cache after that completed DMA, before returning.
org $82DFBA
jsl restore_small_after_native_font
org $C0D200
restore_small_after_native_font:
jsl $82802B
php
rep #$30
pha
phx
phy
jsl upload_fe_digits
; Includes protected static UI tiles even when no dynamic FE text is visible.
lda #$0001
sta.l $702004
jsl upload_small_only
ply
plx
pla
plp
rtl
assert pc() < $C0D300

org $C0D300
upload_fe_digits:
; Fixed-cell FE digits and signs for the original right-aligned numeric blitters.
sep #$20
lda #$80
sta.l $002115
rep #$20
lda #$6908
sta.l $002116
lda #$1801
sta.l $004300
lda #$F000
sta.l $004302
sep #$20
lda #$C0
sta.l $004304
rep #$20
lda #$00C0
sta.l $004305
lda #$0001
tsb $9F
jsl $82E578
rtl
assert pc() < $C0D380

; Native kana from existing Japanese saves must not refer to cache-owned tiles.
; Keep the native reader/diacritic logic; copy its final eight-pixel glyph into
; an allocated cache tile. Blank, digits and native UI symbols stay fixed.
org $82F6EE
jml cache_native_small
org $C0D600
cache_native_small:
cmp #$002D
bcc .fixed
cmp #$00ED
bcc .dynamic
.fixed
clc
adc #$0100
jml $82F6F2
.dynamic
php
rep #$30
pha
phx
phy
ldx #$0016
.save
lda $20,x
pha
dex #2
bpl .save
lda $1D,s
sec
sbc #$0020
asl #3
sta $24
lda $1B,s
clc
adc #$0040
tax
jsr small_tile
sec
sbc #$012D
asl #4
sta $2A
stz $32
lda #$0008
sta $2E
.row
ldx $24
lda.l $968200,x
and #$00FF
sta $34
eor #$00FF
sta $36
lda $32
lsr
and $36
sta $36
eor #$00FF
ora $34
ldx $2A
sep #$20
sta.l $702100,x
rep #$20
lda $34
ora $36
sep #$20
sta.l $702101,x
rep #$20
lda $34
sta $32
inc $24
inc $2A
inc $2A
dec $2E
bne .row
lda #$0001
sta.l $702004
lda.l $7E70E9
sta.l $7E7121
ldx #$0000
.restore
pla
sta $20,x
inx #2
cpx #$0018
bcc .restore
ply
plx
pla
plp
clc
adc #$0100
jml $82F700
assert pc() < $C0D800

; The HUD builder also runs on field entry paths that do not call the normal
; text flush afterward. Publish its pending compact pixels before returning;
; otherwise the tilemap can point at old character-creation bitmaps in VRAM.
org $809140
jml finish_compact_hud
org $C0D800
finish_compact_hud:
ply
plx
plb
php
rep #$30
pha
phx
phy
jsl upload_small_only
ply
plx
pla
plp
rtl
assert pc() < $C0D900

org $C0F000
incbin "assets/fe_fixed_digits.bin"

; Native tilemap writers use palette index 0 for shadow, 3 for strokes.
; The six reserved tiles are initialized in the cache and uploaded along
; with it. No allocator can reuse them.
org $C0DA00
init_fixed_ui:
php
rep #$30
pha
phx
ldx #$0000
.symbols
lda.l fixed_ui,x
sta.l $702110,x
lda.l fixed_ui+$10,x
sta.l $702190,x
inx #2
cpx #$0010
bcc .symbols
ldx #$0000
.choices
lda.l fixed_ui+$20,x
sta.l $702CC0,x
inx #2
cpx #$0040
bcc .choices
lda #$0001
sta.l $702004
plx
pla
plp
rtl

draw_fixed_choices:
lda #$21E9
sta.l $7E4042,x
lda #$21EA
sta.l $7E4044,x
lda #$21EB
sta.l $7E40C2,x
lda #$21EC
sta.l $7E40C4,x
lda #$2120
sta.l $7E40C6,x
rtl
dim_fixed_no:
lda #$35EB
sta.l $7E40C2,x
lda #$35EC
sta.l $7E40C4,x
lda #$2120
sta.l $7E40C6,x
rtl
dim_fixed_yes:
lda #$35E9
sta.l $7E4042,x
lda #$35EA
sta.l $7E4044,x
rtl
assert pc() < $C0DC00

org $88BEF6
jsl draw_fixed_choices
nop #28
org $88BF79
jsl dim_fixed_no
nop #14
org $88BF94
jsl dim_fixed_yes
nop #10
org $88BFAF
jsl dim_fixed_yes
nop #10

org $C0F100
fixed_ui:
incbin "assets/fe_fixed_ui.bin"
