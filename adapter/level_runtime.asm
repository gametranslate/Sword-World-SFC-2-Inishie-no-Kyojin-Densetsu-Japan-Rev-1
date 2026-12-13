; Full FE Level Up presentation. Native eligibility, costs and XP writes stay
; in bank84. Only selected-page rendering and text coordinates change.
org $FECC00
level_invalidate:
lda #$FFFF
sta.l $702048
rtl

org $FECC20
level_page:
rep #$30
lda $0A51
and #$00FF
cmp.l $702048
beq .done
sta.l $702048
cmp #$0000
beq .skills
jsl $84C1B6
bra .xp
.skills
jsl $84C1B2
.xp
jsl $84C1BA
.done
jml $84C1A2
assert pc() < $FECD00

org $FECD00
level_skill_setup:
jsl level_panel
lda #$0008
sta.l $70204A
lda #$0803
jsl $82E3B3
; Rebuilds after purchasing must refresh XP even when the page is unchanged.
lda #$FFFF
sta.l $702048
rtl

level_panel:
php
rep #$30
pha
phx
phy
lda #$0001
sta $20
lda #$0007
sta $22
lda #$0015
sta $24
lda #$0014
sta $26
jsl $808D28
lda #$2240
sta $05C4
lda #$0001
sta $05C6
lda #$0000
sta.l $702000
ply
plx
pla
plp
rtl
assert pc() < $FECD80

org $FECD80
level_skill_numbers:
lda.l $70204A
xba
ora #$000A
jsl $82E3B3
lda.w #.level
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda.l $70204A
xba
ora #$000E
jsl $82E3B3
lda.w #.cost
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda.l $70204A
inc #2
sta.l $70204A
xba
ora #$0003
jsl $82E3B3
rtl
.level
db $06,$E6,$05,$00,$01,$22,$0F
.cost
db $06,$E8,$05,$00,$02,$25,$0F
assert pc() < $FECE00

org $FECE00
level_ability_draw:
jsl level_panel
lda #$0803
jsl $82E3B3
lda.w #level_abilities
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda #$FFFF
sta.l $702048
rtl
assert pc() < $FECE80

org $FECE80
level_xp:
; Skill/ability prerenders write their own native values. XP comes from the
; original 24-bit read at C155; the visible row is shared by both pages.
lda.w #level_xp_text
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda $0A51
and #$00FF
sta.l $702048
lda #$C000
tsb $05C6
rtl
assert pc() < $FECF00

org $FECF00
field_generic_confirm:
rep #$30
; Both Level Up callers redraw the whole table on return. Hide that table
; while this compact modal is active, so no clipped labels remain beside it.
; The JML hook preserves the original JSL return address on the stack.
lda $03,s
and #$00FF
cmp #$0084
bne .keep_body
lda $01,s
cmp #$C99C
beq .clear_level
cmp #$CB81
bne .keep_body
.clear_level
lda #$0007
sta $22
lda #$0015
sta $24
lda #$0014
sta $26
lda #$0100
sta $28
jsl $82E9FB
.keep_body
lda #$0001
tsb $061A
lda #$00C0
trb $061A
; Native field prompts grew to six rows. Put the choices below that bevel.
lda $20
cmp #$0001
bne .positioned
lda $22
cmp #$0007
bcs .positioned
lda #$0007
sta $22
.positioned
lda #$0007
sta $24
sta $26
; The conditional renderer skips opaque cells and leaves previous text.
jsl $808D28
lda $20
inc #2
sta.l $70204C
lda $22
inc
sta.l $70204E
xba
ora.l $70204C
jsl $82E3B3
; Separate from Level Up labels/numbers (2240 onward) and header (2200).
; The HUD has already copied its glyphs into the occupancy-managed cache.
lda #$23C0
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
lda.l $70204E
inc #2
xba
ora.l $70204C
jsl $82E3B3
lda.w #.no
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda.l $70204E
asl #6
pha
lda.l $70204C
dec
asl
ora $01,s
sta $0620
pla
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
stz $40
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
stz $40
jsl $85D72D
.buttons
lda $4A
bit #$0080
bne .confirm
bit #$8000
beq .loop
jsl $85D6F1
stz $0620
stz $4C
clc
rep #$02
rtl
.confirm
jsl $85D70F
stz $0620
stz $4C
lda $20
bne .negative
sec
sep #$02
rtl
.negative
clc
sep #$02
rtl
.yes
db $13,$B9,$13,$C5,$13,$D3,$0F
.no
db $13,$AE,$13,$CF,$0F
assert pc() < $FED100

org $FED100
inn_price:
php
rep #$30
pha
phx
phy
pei ($20)
pei ($22)
lda #$2240
sta $05C4
lda #$0001
sta $05C6
lda #$0000
sta.l $702000
lda.w #inn_price_text
sta $A1
lda #$00FE
sta $A3
jsl $82DFF8
lda #$C000
tsb $05C6
pla
sta $22
pla
sta $20
ply
plx
pla
plp
rtl
assert pc() < $FED200

org $FED200
field_hud_spacing:
; Measure the actual pair against seven interior tiles. Preserve spaces
; after HP/MP, none around slash. Only dense pairs remove the unused final
; blank column of each digit; white and black artwork is never scaled.
phx
phy
pei ($20)
pei ($22)
pei ($24)
lda #$0000
sta.l $70205E
; The regular template fits two digits per value. For the byte-wide
; boundary use compact full-height H/M labels and a two-pixel separator.
lda $05E6
cmp #$0064
bcs .three_digits
lda $05E8
cmp #$0064
bcc .regular
.three_digits
lda #$0001
sta.l $70205E
inc
sta.l $70201E
lda.w #hud_three_digits
bra .restore
.regular
stz $24
lda #$001A
sta $22
lda $05E6
jsr .measure
lda $05E8
jsr .measure
lda $22
cmp #$0037
bcc .natural
lda #$0001
sta.l $70205E
lda $22
sec
sbc $24
sta $22
.natural
lda #$0038
sec
sbc $22
lsr
cmp #$0005
bcc .bounded
lda #$0004
.bounded
sta.l $70201E
lda.w #hud_spaced
.restore
tay
pla
sta $24
pla
sta $22
pla
sta $20
tya
ply
plx
rtl
.measure
ldx #$0000
.tens
cmp #$000A
bcc .ones
sec
sbc #$000A
inx
bra .tens
.ones
pha
txa
beq .one_digit
jsr .digit
.one_digit
pla
jsr .digit
rts
.digit
inc $24
clc
adc #$0030
tax
lda.l fe_widths,x
and #$00FF
clc
adc $22
sta $22
rts
assert pc() < $FED300

; Text streams are encoded by the same FE codec as the catalog.
incsrc "level_text.asm"
