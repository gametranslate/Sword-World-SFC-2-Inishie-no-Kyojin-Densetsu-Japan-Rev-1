; Modal boundaries invalidate the old arrows before the HUD-only upload.
org $FEC800
field_clear_cursors:
php
rep #$20
pha
lda #$0000
sta.l $70205C
stz $0620
stz $0624
stz $0628
stz $062C
lda #$FFFF
sta.l $702040
sta.l $702042
pla
plp
jsl $809152
rtl
assert pc() < $FEC880

; Z set only on a new selection; blink remains owned by native E666.
org $FEC880
help_selection_changed:
lda $44
cmp.l $702040
bne .changed
lda $42
cmp.l $702042
bne .changed
lda #$0001
rtl
.changed
lda $44
sta.l $702040
lda $42
sta.l $702042
lda #$0000
rtl
assert pc() < $FEC900

; Display/Sound markers use the same columns/rows as their rails and labels.
org $FEC900
options_display_markers:
bcc .erase
lda #$A50F
sta $20
lda #$250C
sta $22
lda #$250D
sta $24
bra .draw
.erase
lda #$2120
sta $20
sta $22
sta $24
.draw
lda $1C11
and #$7000
xba
lsr #3
tax
lda $20
sta.l $7E4114,x
lda $1C13
and #$001F
asl
tax
lda $20
sta.l $7E4254,x
lda $1C13
and #$03E0
lsr #4
tax
lda $20
sta.l $7E4314,x
lda $1C13
and #$7C00
xba
lsr
tax
lda $20
sta.l $7E43D4,x
lda $1C11
and #$8000
beq .mono
lda #$0010
.mono
tax
lda $22
sta.l $7E4504,x
lda $24
sta.l $7E4544,x
rtl
assert pc() < $FECA00

; Native Window Color previously updated only palettes 0..5. FE uses palette
; 7, so update its background in the same native palette transaction.
org $FECA00
options_window_palette:
sta.l $7E7111
sta.l $7E7121
rtl
assert pc() < $FECA40

; The native updater publishes the tilemap with the first 4 KiB of glyphs,
; then uploads the second bank on the next VBlank. Full FE menus can use
; that second bank, exposing stale glyphs for one frame. Upload the pending
; cache and second bank first; the native first-bank + tilemap DMA remains
; the final transaction. No extra DMA or wait is added.
org $FECA40
field_prepare_glyphs:
jsl battle_hud_refresh
jsl field_detect_context
jsl upload_small_only
rep #$20
lda $05C6
bpl .ready
sep #$20
lda #$84
sta.l $002115
rep #$20
lda #$7800
sta.l $002116
lda #$1801
sta.l $004300
lda #$F000
sta.l $004302
sep #$20
lda #$7E
sta.l $004304
rep #$20
lda #$1000
sta.l $004305
lda #$0001
tsb $9F
jsl $82E578
rep #$20
lda #$8000
trb $05C6
.ready
; Reproduce PHB/PHK/PLB from bank82, followed by SEP #$20.
phb
sep #$20
lda #$82
pha
plb
jml $82E45C
assert pc() < $FECB00
