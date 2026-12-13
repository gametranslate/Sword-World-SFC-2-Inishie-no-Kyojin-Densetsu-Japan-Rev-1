; Field UI: native frames, unchanged FE artwork and proportional advances.
org $FEA300
creation_dice_background:
pha
lda.l $7E70E9
sta.l $7E7111
pla
rtl

org $FEB000
field_fe_hud:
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
lda #$2340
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
; Four text rows per member plus the native top/bottom bevel: 48px for one.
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
ora #$0018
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
; No spaces around slash. Label/value spaces adapt within the 56px interior.
jsl field_hud_spacing
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda #$0000
sta.l $70201E
sta.l $70205E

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
sta.l $702022
jsl field_cache_hud
lda #$C000
tsb $05C6
; Caller publishes the complete panel with its HUD, never a HUD-only frame.
; Glyph cache remains dirty until the caller uploads its final tilemap.
stz $1BE5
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
assert pc() < $FEB300

; Both dialogue openers clear native cursor flags. Keep their visibility
; separate from cursor ownership; the common HUD rebuild retires this latch.
org $FEB300
field_text_dialogue:
rep #$20
pha
lda #$0001
sta.l $70205C
pla
jsl $82C773
jml $81F670
assert pc() < $FEB340

; Native frame wrapper. Left panels end beside the compact HUD.
; Short notifications match the 48px one-member HUD.
org $FEB400
field_native_frame:
php
rep #$20
pha
lda $20
and #$00FF
cmp #$0001
bne .native
lda $22
and #$00FF
cmp #$0001
beq .left_width
lda.l $702062
beq .native
.left_width
lda $24
and #$00FF
cmp #$0017
bne .native
lda #$0015
sta $24
lda $26
and #$00FF
cmp #$0004
bne .native
lda #$0006
sta $26
.native
pla
plp
sep #$20
phb
lda #$7E
jml $808D2D
assert pc() < $FEB500

org $FEB500
field_clear_rect:
php
rep #$20
pha
lda $20
and #$001F
cmp #$0001
bne .interior
lda $22
and #$007F
cmp #$0001
beq .left_width
; Guild/Discard clear the old body below the header too. Their original
; 23-tile width overlaps the compact HUD by two columns. Limit every
; legacy left-panel clear in field context, not only the top rectangle.
lda.l $702062
beq .native
.left_width
lda $24
and #$001F
cmp #$0017
bne .native
lda #$0015
sta $24
bra .native
.interior
cmp #$0002
bne .native
lda $22
and #$007F
cmp #$0002
beq .interior_width
lda.l $702062
beq .native
.interior_width
lda $24
and #$001F
cmp #$0015
bne .native
; x2+19 ends before the left panel's own right bevel, not in HUD x22.
lda #$0013
sta $24
.native
pla
plp
rep #$20
phx
phy
jml $82E9FF
assert pc() < $FEB600

; Portrait dialogue now spans to the HUD right edge. With four or more members,
; hide the HUD before opening it so the portrait box cannot slice through
; a member's name/stats. The stock return path rebuilds the complete HUD.
org $FEB600
field_portrait_dialogue:
php
rep #$30
pha
lda $0705
bpl .keep_hud
lda #$0016
sta $20
lda #$0001
sta $22
lda #$000A
sta $24
lda #$001A
sta $26
lda #$0100
sta $28
jsl $82E9FB
.keep_hud
lda #$0001
sta.l $70205C
pla
plp
rep #$20
jsl $82C773
jml $81F71D
assert pc() < $FEB700

; Called only by the field NMI, before enabling HDMA. The original updater
; hid/revealed the HUD after movement/idle timers, including diagonal wipes.
; Walking no longer changes the window phase. Explicit modal hiding remains
; in effect until field_fe_hud finishes uploading the replacement HUD.
; The independent record-screen HDMA commit remains unchanged.
org $FEB700
field_commit_window:
php
rep #$20
pha
; Only committed tilemaps decide visibility. Rendering can clear $061A
; temporarily without hiding the panel that is still displayed in VRAM.
lda $1CF4
bmi .shown
lda.l $702060
beq .hidden
.shown
lda #$0000
bra .phase
.hidden
lda #$017A
.phase
clc
adc #$B76D
sta $4372
lda $A0
and #$0080
bne .done
jsl field_static_window
.done
pla
plp
lda $A0
sta $420C
rtl
assert pc() < $FEB800

; Copy the completed full-height glyphs into the occupancy-managed cache.
; Large dialogue/status allocations can then reuse their temporary bitmap area.
; Cache tiles preserve both FE rows; no scaling or glyph change takes place.
org $C0DD00
field_cache_hud:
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
jsr small_build_usage
lda #$0001
sta.l $702044
lda #$0080
sta $20
.row
lda $20
clc
adc #$002E
sta $22
lda #$0007
sta $24
.col
ldx $22
lda.l $7E4000,x
and #$3C00
cmp #$3C00
bne .next
lda.l $7E4000,x
and #$03FF
cmp #$0200
bcc .next
pha
and #$001F
asl
sta $26
pla
and #$03E0
sec
sbc #$0200
asl #4
clc
adc $26
sta $26
jsr small_tile
sec
sbc #$012D
asl #4
tax
ldy $26
lda #$0008
sta $28
.copy
phx
tyx
lda.l $7EE000,x
plx
sta.l $702100,x
tya
clc
adc #$0040
tay
inx #2
dec $28
bne .copy
.next
inc $22
inc $22
dec $24
bne .col
lda $20
clc
adc #$0040
sta $20
cmp #$0680
bcc .row
lda #$0000
sta.l $702044
lda #$0001
sta.l $702004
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
rtl
assert pc() < $C0DF00
