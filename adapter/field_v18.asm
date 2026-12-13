; History retains the original 30-message depth. Each record holds 1024 bytes
; at $71:0000..77FF, separate from original save data and FE render scratch.
; All supplied translated dialogue records fit, even before voice filtering.
org $FEF480
history_clear:
php
rep #$30
pha
phx
ldx #$0000
lda #$0000
.clear
sta.l $710000,x
sta.l $710002,x
txa
clc
adc #$0400
tax
lda #$0000
cpx #$7800
bcc .clear
plx
pla
plp
rtl
assert pc() < $FEF500

org $FEF500
history_commit:
php
rep #$30
pha
phx
phy
phb
; Shift the previous 29 entries, then copy the complete staging record.
ldx #$0400
ldy #$0000
lda #$73FF
mvn $71,$71
rep #$30
ldx #$4000
ldy #$7400
lda #$03FF
mvn $71,$70
rep #$30
plb
ply
plx
pla
plp
rtl
assert pc() < $FEF580

org $FEF580
history_header:
; Retire System's selector before the portrait/header tiles are repainted.
stz $0620
stz $0624
stz $0628
stz $062C
jml recruit_funds_open
assert pc() < $FEF600
