; Intro's native mask discards the low plane, losing FE white strokes.
; Convert bg=1 to transparent=0, preserving white=3 and shadow=2.
; This is idempotent: scrolling calls the mask again on older text pages.
org $FE8000
intro_fe_planes:
phx
phy
pei ($20)
pei ($22)
ldx #$0000
.loop
lda.l $7EE000,x
xba
and #$00FF
sta $20
lda.l $7EE000,x
and #$00FF
and $20
sta $22
lda $20
xba
ora $22
sta.l $7EE000,x
inx #2
cpx #$2000
bcc .loop
lda #$7FFF
sta.l $7E7125
lda #$0000
sta.l $7E7123
pla
sta $22
pla
sta $20
jml $8A9923
assert pc() < $FE8100

org $FE8100
name_start_confirm:
rep #$20
lda $4A
bit #$1000
beq .native
lda #$0075
sta $42
jsl $82DB69
jsl $85D70F
rep #$02
rtl
.native
jml $8292D8
assert pc() < $FE8200

; The save selector snapshots three HUDs in offscreen tilemap rows. Do not
; share bitmap allocations between records, or subsequent records alter names.
org $FE8200
record_fe_hud:
php
phb
rep #$30
pha
phx
phy
pei ($CC)
pei ($00)
pei ($02)
pei ($04)
pei ($06)
lda $05C2
pha
lda $05C4
pha
lda $05C6
pha
lda $05C9
pha
lda $05CB
pha
lda $1C15
and #$00FF
beq .first_record
lda.l $702016
bra .allocation_ready
.first_record
lda #$2241
.allocation_ready
sta $05C4
; Count party members and draw one native frame around the whole HUD.
ldx #$066F
lda #$0002
sta $26
.count
lda $00,x
bpl .frame
inc $26
inc $26
inc $26
inc $26
txa
clc
adc #$0032
tax
cpx #$079B
bcc .count
.frame
lda #$0016
sta $20
lda #$0001
sta $22
lda #$0009
sta $24
jsl $808D28
lda #$0001
sta $05C6
lda #$0000
sta.l $702000
lda #$0001
sta.l $702002
lda #$0002
sta.l $702010
ldx #$066F
.party
lda $00,x
bmi .active
jmp .done
.active
stx $CC
lda.l $702010
xba
ora #$0017
jsl $82E3B3
; Text stays inside native frame margins.
lda $02,x
jsl $82E867
lda $10,x
and #$00FF
sta $05E6
lda $11,x
and #$00FF
sta $05E8
lda.l $702010
inc #2
xba
ora #$0017
jsl $82E3B3
; Text stays inside native frame margins.
 ; Two-pixel group gap, full natural FE glyph advances. All HP/MP pairs
; 0..99 occupy at most 55 of the 56 interior pixels, including shadow.
lda #$0002
sta.l $70201E
lda.w #.stats
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda #$0000
sta.l $70201E

lda.l $702010
clc
adc #$0004
sta.l $702010
txa
clc
adc #$0032
tax
cpx #$079B
bcs .done
jmp .party
.done
lda $05C4
sta.l $702016
lda #$C000
tsb $05C6
jsl $82E44D
pla
sta $05CB
pla
sta $05C9
pla
ora #$C000
sta $05C6
pla
sta $05C4
pla
sta $05C2
pla
sta $06
pla
sta $04
pla
sta $02
pla
sta $00
pla
sta $CC
lda #$0000
sta.l $702000
ply
plx
pla
plb
plp
rtl
.stats
db $13,$A8,$13,$B0,$06,$E6,$05,$00,$02,$40
db $13,$80,$13,$AD,$13,$B0,$06,$E8,$05,$00,$02,$40,$04,$0F
assert pc() < $FE8500

org $FE8500
record_fe_name:
jsr record_name_allocation
jml $82E867
org $FE8520
record_fe_label:
jsr record_name_allocation
jml $82DFF8
record_name_allocation:
pha
lda $1C15
and #$00FF
sta.l $702018
asl #2
clc
adc.l $702018
clc
; Header/modal text occupies up to 18 tiles. The three five-tile names
; occupy logical top tiles 18..32 (slot three wraps past bottom tiles).
; HUDs start at logical top tile 33, so no alert can overwrite a name.
adc #$2212
sta $05C4
lda #$0000
sta.l $702000
sta.l $702002
pla
rts
assert pc() < $FE8600

org $FE8580
record_reset_allocation:
rep #$20
stz $00
pha
lda #$2241
sta.l $702016
pla
jml $829903

; Creation-only dice upload. Reserve $1F0..$1F6 for the seven dice
; tiles and retain the native controller/RNG/timing path after the upload.
org $FE8600
creation_dice_input:
php
rep #$30
jsl $82802B
lda #$6F80
sta $2116
lda #$1801
sta $4300
lda #$A100
sta $4302
lda #$00FE
sta $4304
lda #$00E0
sta $4305
sep #$20
lda #$80
sta $2115
lda #$01
sta $9F
rep #$20
jsl $82802B
jml $86998C
assert pc() < $FE8700

org $FE8700
creation_draw_result:
; Each result has its own two top/bottom tiles, away from static labels.
; Clear both dice tiles even when the result is only one digit wide.
phx
lda $1E6C
clc
adc #$2340
sta $05C4
sta.l $702012
lda #$0000
sta.l $702000
ldx $05C2
lda #$2120
sta.l $7E4000,x
sta.l $7E4002,x
sta.l $7E4040,x
sta.l $7E4042,x
.print
plx
jsl $82DFF8

; Native number formatting restores its pre-render mode word, dropping
; the large-font dirty flags. Each standalone roll needs a bitmap upload.
pha
lda #$C000
tsb $05C6
pla
rtl
assert pc() < $FE8800

org $FE9000
record_queue_hdma:
rep #$20
lda #$C04D
sta.l $70201C
jml $829E5D

org $FE9100
record_commit_hdma:
php
rep #$30
pha
phx
phy
lda.l $70201C
cmp #$C04D
bne .done
lda #$0000
sta.l $70201C
jsl $FE9200
.done
ply
plx
pla
plp
lda $A0
sta $420C
rtl
assert pc() < $FE9200

org $FE9400
skill_arrow_left:
lda #$65FE
sta.l $7E3FC0,x
lda #$65FF
sta.l $7E4000,x
rtl
org $FE9440
skill_arrow_right:
lda #$25FE
sta.l $7E3FC0,x
lda #$25FF
sta.l $7E4000,x
rtl

org $FE9500
fe_number_prepare:
lda [$A1]
bit #$0040
beq .check_pixel
jmp .native
.check_pixel
bit #$0020
bne .pixel
jmp .native
.pixel
pha
phx
phy
pei ($20)
pei ($22)
pei ($24)
pei ($A1)
pei ($A3)
and #$000F
; Field size is in eight-pixel cells. FE '4' advances eight pixels;
; using six pixels made two-digit values wider than their centered field.
asl #3
sta $20
stz $22
lda [$A1]
bit #$0080
beq .unsigned
; Native formatter saved the negative flag before its decimal conversion.
; The hook is JML, so no return address sits above the saved PHP byte.
; Eight 16-bit saves above put that byte at stack offset $11.
lda $11,s
bit #$0001
bne .minus_width
lda.l fe_widths+$2B
bra .sign_width
.minus_width
lda.l fe_widths+$2D
.sign_width
and #$00FF
sta $22
.unsigned
; X is the count of leading zero digits skipped by the native formatter.
.scan
lda $05D7,x
and #$00FF
cmp #$000F
beq .pad
clc
adc #$000F
phx
tax
lda.l fe_widths,x
plx
and #$00FF
clc
adc $22
sta $22
inx
bra .scan
.pad
lda $20
sec
sbc $22
beq .restore
bcc .restore
pha
lda [$A1]
and #$0010
beq .right_aligned
pla
lsr
bra .padding_ready
.right_aligned
pla
.padding_ready
beq .restore
sta $24
.loop
lda $24
cmp #$0008
bcc .chunk
lda #$0007
.chunk
sta.l $70201E
lda #$8013
; Numeric padding can follow an absolute cursor move. Synchronize the
; pending VWF tile just as a normal glyph does before drawing any spaces.
jsl detect_fe
lda $24
sec
sbc.l $70201E
sta $24
bne .loop
lda #$0000
sta.l $70201E
.restore
pla
sta $A3
pla
sta $A1
pla
sta $24
pla
sta $22
pla
sta $20
ply
plx
pla
and #$0080
ora #$0040
bra .format
.native
lda [$A1]
.format
pha
bit #$0040
jml $82F92B
assert pc() < $FE9700

org $FE9800
record_erase_confirm:
rep #$30
lda #$0081
sta $061A
lda #$0009
sta $24
lda #$0007
sta $26
jsl $808DC2
lda $22
inc
xba
ora #$0018
jsl $82E3B3
lda #$220E
sta $05C4
lda #$0000
sta.l $702000
lda #$0003
sta $05C6
lda.w #.yes
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda $22
inc #3
xba
ora #$0018
jsl $82E3B3
lda.w #.no
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda $22
inc
asl #6
clc
adc #$002E
sta $0620
jsl $82DB69
stz $20
.loop
jsl $82E44D
lda $4A
bit #$0800
beq .down
lda $20
beq .down
stz $20
lda $0620
sec
sbc #$0080
sta $0620
jsl $85D72D
.down
lda $4A
bit #$0400
beq .buttons
lda $20
bne .buttons
inc $20
lda $0620
clc
adc #$0080
sta $0620
jsl $85D72D
.buttons
lda $4A
bit #$8000
bne .cancel
bit #$0080
beq .loop
jsl $85D70F
stz $0620
lda $20
bne .no_result
stz $4C
sec
sep #$02
rtl
.cancel
jsl $85D6F1
stz $0620
.no_result
stz $4C
clc
sep #$02
rtl
.yes
db $13,$B9,$13,$C5,$13,$D3,$0F
.no
db $13,$AE,$13,$CF,$0F
assert pc() < $FE9A00

org $FE9A00
record_reset_cursors:
; Register's cursor was at (21,7), precisely the new right frame edge.
; The renderer erases cursor tiles after each upload; stale positions must
; be discarded BEFORE native frames are drawn, not repaired afterward.
rep #$20
stz $0620
stz $0624
stz $0628
stz $062C
jml $809152
assert pc() < $FE9B00

org $FE9B00
manual_diagram_header:
; The diagram starts with labels at x3; the results start at x2.
; Select/reset the original header, then reposition before its translated text.
lda #.position
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda #$AE82
sta $A1
lda #$0087
sta $A3
jml $82DFF8
.position
db $01,$00,$02,$03,$03,$02,$0F
assert pc() < $FE9C00

org $FE9C40
manual_ready:
rep #$30
stz $42
lda #$B31A
sta $44
lda #$0087
sta $46
lda #$0001
sta $061A
jsl $82F7AF
jsl $82DB69
jml $8292C4
assert pc() < $FE9D00

; Keep the original dice artwork, write both rows, and do not touch the label.
org $FE9D40
manual_die_left:
jsr manual_die_write
rtl
org $FE9D80
manual_die_right:
inx #2
jsr manual_die_write
dex #2
rtl
manual_die_write:
sta.l $7E4000,x
cmp #$2120
beq .blank
clc
adc #$0007
.blank
sta.l $7E4040,x
rts
assert pc() < $FE9E00

org $FE9F00
skill_upload_arrows:
php
rep #$30
pha
phx
phy
jsl $82802B
lda #$6FF0
sta $2116
lda #$1801
sta $4300
lda #$A200
sta $4302
lda #$00FE
sta $4304
lda #$0020
sta $4305
sep #$20
lda #$80
sta $2115
lda #$01
sta $9F
rep #$20
jsl $82802B
; Selected-row arrow uses the same original artwork and FE baseline.
lda #$6860
sta $2116
lda #$A200
sta $4302
lda #$00FE
sta $4304
lda #$0020
sta $4305
sep #$20
lda #$01
sta $9F
rep #$20
jsl $82802B
ply
plx
pla
plp
jml $80D350
assert pc() < $FEA000
