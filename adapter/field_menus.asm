; Full FE field submenu renderers. Original mode/branch and numeric sources retained.
org $FEB800
status_left_fe:
rep #$30
jsl status_clear_panels
lda $0A4F
beq .primary
jml $82C21B
.primary
lda #$C213
sta $A1
lda #$0082
sta $A3
jsl $82DFF8
lda #$2200
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
lda.w #.numbers
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda #$C000
tsb $05C6
jml $82C212
.numbers
db $03,$07,$08,$13,$80,$06,$E0,$1E,$00,$01,$23,$03,$07,$0A,$13,$80,$06,$F0,$1E,$00,$01,$A3,$03,$07,$0C,$13,$80,$06,$F1,$1E,$00,$01,$23,$03,$07,$0E,$13,$80,$06,$F2,$1E,$00,$01,$23,$03,$08,$10,$13,$80,$06,$F3,$1E,$00,$01,$22,$03,$07,$12,$13,$80,$06,$F4,$1E,$00,$01,$A3,$03,$07,$14,$13,$80,$06,$F5,$1E,$00,$01,$23,$03,$08,$16,$13,$80,$06,$F6,$1E,$00,$01,$22,$03,$04,$18,$13,$80,$06,$E9,$1B,$00,$03,$26,$0F
assert pc() < $FEB900
org $FEB900
status_right_fe:
rep #$30
lda $0A4F
beq .primary
jml $82C47B
.primary
lda #$C316
sta $A1
lda #$0082
sta $A3
jsl $82DFF8
lda #$0001
sta $05C6
ldy #$0017
jsl $82C806
sta $05E6
ldy #$0019
jsl $82C810
sta $05E8
lda.w #.numbers
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda.w #.physical
jsr .draw_tail
lda.w #.mental
jsr .draw_tail
lda.w #.xp
jsr .draw_tail
lda #$C000
tsb $05C6
jml $82C47A
.draw_tail
; Slash advances five pixels. Tail fields need five pixels of inset to
; share the score/modifier right edge (x165), without changing FE widths.
sta $A1
lda #$00FE
sta $A3
lda #$0005
sta.l $70201E
jsl $82DFF8
lda #$0000
sta.l $70201E
rts
.numbers
db $03,$11,$08,$06,$E1,$1E,$00,$01,$22,$13,$8F,$06,$E7,$1E,$00,$01,$21,$03,$11,$0A,$06,$E2,$1E,$00,$01,$22,$13,$8F,$06,$E8,$1E,$00,$01,$21,$03,$11,$0C,$06,$E3,$1E,$00,$01,$22,$13,$8F,$06,$E9,$1E,$00,$01,$21,$03,$11,$0E,$06,$E4,$1E,$00,$01,$22,$13,$8F,$06,$EA,$1E,$00,$01,$21,$03,$11,$10,$06,$E5,$1E,$00,$01,$22,$13,$8F,$06,$EB,$1E,$00,$01,$21,$03,$11,$12,$06,$E6,$1E,$00,$01,$22,$13,$8F,$06,$EC,$1E,$00,$01,$21,$0F

.physical
db $03,$12,$14,$13,$80,$06,$ED,$1E,$00,$01,$22,$0F

.mental
db $03,$12,$16,$13,$80,$06,$EE,$1E,$00,$01,$22,$0F

.xp
db $03,$0E,$18,$13,$80,$06,$E6,$05,$00,$03,$26,$0F
assert pc() < $FEBB00
org $FEBB00
status_page_arrow:
; Normal two-row native arrow, centered at y136 on the stats right edge.
lda $0A4F
beq .right
lda #$650C
sta.l $7E442A
lda #$650D
bra .bottom
.right
lda #$250C
sta.l $7E442A
lda #$250D
.bottom
sta.l $7E446A
rtl
assert pc() < $FEBC00
org $FEBC80
db $0E,$01,$80,$0E,$02,$00,$03,$08,$02,$06,$F0,$1E,$00,$01,$A3,$03,$12,$02,$06,$F1,$1E,$00,$01,$23,$03,$08,$04,$06,$F2,$1E,$00,$01,$23,$03,$12,$04,$06,$F3,$1E,$00,$01,$23,$03,$08,$06,$06,$F4,$1E,$00,$01,$A3,$03,$12,$06,$06,$F5,$1E,$00,$01,$23,$0F
assert pc() < $FEBD00
org $FEBD00
field_save_confirm:
rep #$30
lda #$0081
sta $061A
lda #$0007
sta $24
lda #$0007
sta $26
jsl $808DC2
lda $22
inc
xba
ora #$0003
jsl $82E3B3
lda #$2280
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
lda.w #.yes
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda $22
inc #3
xba
ora #$0003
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
adc #$0004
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
assert pc() < $FEBF00

org $FEBF00
equipment_select_frames:
; Caller saved slot string A3/A1 before entering the native selector.
lda $04,s
sta.l $702032
lda $06,s
sta.l $702030
lda #$FFFF
sta.l $702036
sta.l $702034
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
lda #$0013
sta $24
lda $3C
cmp #$0001
bne .clear_rows
; A single None item shares its baseline with the slot label.
lda #$000A
sta $20
lda #$000B
sta $24
.clear_rows
lda $063C
sta $22
lda $3E
inc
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
bcc .valid_row
beq .valid_row
bra .finish
.valid_row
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
ldx $3C
cpx #$0001
bne .icon_column
lda #$000B
.icon_column
sta $20
lda.l $702028
asl
clc
adc $063C
sta $22
jsl $83843F
lda.l $702028
asl
clc
adc $063C
xba
ora #$0006
ldx $3C
cpx #$0001
bne .name_column
ora #$000E
.name_column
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
lda #$000B
sta $24
lda #$0014
sta $26
jsl $808D28
lda #$000B
sta $20
lda #$000B
sta $24
jsl $808D28
rtl
assert pc() < $FEC300

org $FEC300
equipment_description:
php
rep #$30
pha
phx
phy
cmp.l $702036
bne .redraw
jmp .done
.redraw
sta.l $702036
and #$00FF
beq .empty
lda #$0008
bra .height
.empty
lda #$0006
.height
cmp.l $702034
bne .layout_changed
; Same-size detail change: retain the published list and its FE tiles.
; Only the native bounded header viewport needs clearing and repainting.
jmp .restore_viewport
.layout_changed
sta.l $702034
lda #$0001
sta $20
sta $22
lda #$0015
sta $24
; Header height may shrink from item details to Unequip. Remove the old
; combined extent, including its lower bevel, before drawing the new pair.
lda #$001A
sta $26
lda #$0100
sta $28
jsl $82E9FB
lda.l $702034
sta $26
jsl $808D28
lda.l $702034
inc
sta $22
lda $0638
clc
adc #$0004
ldx $3C
cpx #$0001
bne .list_height
dec #2
.list_height
sta $26
jsl $808D28
lda #$0003
sta $063A
lda.l $702034
inc #4
ldx $3C
cpx #$0001
bne .list_origin
dec #2
pha
lda #$000B
sta $063A
pla
.list_origin
sta $063C
lda.l $702034
inc #2
xba
ora #$0002
jsl $82E3B3
lda #$2280
sta $05C4
lda #$0000
sta.l $702000
lda #$0001
sta $05C6
lda.l $702030
sta $A1
lda.l $702032
sta $A3
jsl $82DFF8
lda #$FFFF
sta.l $702026
; Clear only within this header, then restore its text viewport/allocation.
.restore_viewport
lda.l $702034
cmp #$0008
beq .large_header
lda.w #.viewport
bra .set_viewport
.large_header
lda.w #.viewport_large
.set_viewport
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
.native
ply
plx
pla
plp
; Native details are blink-gated. Render exactly once at selection change,
; preserving the cursor phase for the independent cursor upload.
php
rep #$20
pha
lda $40
pha
stz $40
lda $03,s
jsl $83EB64
pla
sta $40
pla
plp
rtl
.done
ply
plx
pla
plp
rtl
.viewport
db $00,$00,$02,$02,$13,$04,$01,$00,$00,$00,$01,$00,$02,$0F
.viewport_large
; Native feedback uses the active viewport's clear. Include the third FE
; line so skill-availability messages cannot retain old Critical/Armor text.
db $00,$00,$02,$02,$13,$06,$01,$00,$00,$00,$01,$00,$02,$0F
assert pc() < $FEC500

org $FEC500
equipment_overview_clear:
; Keep the native top statistics panel; remove the previous selector's
; complete lower extent, including its old bottom bevel.
php
rep #$30
; Native Carry distinguishes the seven selectable slots from the passive
; equipped-item overview. Only the selectable list needs a cursor gutter.
lda #$0000
rol
sta.l $70205A
lda #$0001
sta $20
lda #$0009
sta $22
lda #$0015
sta $24
lda #$0012
sta $26
lda #$0100
sta $28
jsl $82E9FB
lda #$E2FE
sta $A1
plp
rtl
assert pc() < $FEC580
org $FEC580
equipment_overview_label:
; Native labels used to switch to tiny text before appending the item.
; Both text groups now keep full FE. The item renderer sees bit0=1 and
; therefore omits the redundant overview icon; selection retains its icon.
php
rep #$30
lda.l $70205A
beq .origin_ready
lda $05C2
and #$FFC0
ora #$0006
sta $05C2
.origin_ready
lda #$0002
sta.l $70201E
jsl $82DFF8
lda #$0000
sta.l $70201E
lda #$0001
ora $05C6
sta $05C6
plp
rtl
assert pc() < $FEC5C0
org $FEC5C0
equipment_overview_item:
; The 19-tile interior cannot fit a slot, icon, full item name and strength
; suffix together. Keep complete names in a fixed column. The selector
; still shows the icon and strength suffix, as well as detailed statistics.
php
rep #$30
pha
phx
phy
and #$00FF
beq .done
asl
tax
lda.l $83DB09,x
pha
lda $05C2
and #$FFC0
ora #$0014
sta $05C2
pla
sta $A1
lda #$0083
sta $A3
jsl $82DFF8
.done
ply
plx
pla
plp
rtl
assert pc() < $FEC680

org $FEC680
equipment_selector_update:
; The native updater uploads the down-arrow, then erases its WRAM cell
; with plain fill. Here that cell is on the selector's bottom bevel.
; Restore the original border tile AFTER upload, so feedback dialogs
; which disable the arrow cannot upload a hole in the frame. The visible
; scrolling arrow and its native artwork are unchanged.
jsl $82E44D
php
rep #$30
pha
phx
ldx $0628
beq .done
lda #$2107
sta.l $7E4000,x
.done
plx
pla
plp
rtl
assert pc() < $FEC700

org $FEC700
status_prerender_labels:
; C036 renders the offscreen label bank once. C316 only copies those
; tiles, so changing spacing there cannot affect the glyphs. Compact word
; gaps retain a visible word separator while both resistance names fit
; before numeric x144 (the small icon owns nine pixels including shadow).
lda #$0002
sta.l $70201E
jsl $82DFF8
lda #$0000
sta.l $70201E
rtl
assert pc() < $FEC800
