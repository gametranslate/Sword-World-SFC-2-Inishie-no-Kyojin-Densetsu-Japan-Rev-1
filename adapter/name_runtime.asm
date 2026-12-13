; The stock writer discards the high byte of glyph indices above $FF.
; Names have eleven bytes ($0664..$066E): five two-byte FE characters + $0F.
; Preserve the save layout; write the terminator as ONE byte.
org $87A02E
jml save_latin_name
nop
org $C0D400
save_latin_name:
rep #$30
ldx #$0000
ldy #$0000
.loop
lda $1E00,y
cmp #$000F
beq .end
cmp #$4081
beq .space
phx
ldx #$0000
.find
cmp.l fe_sjis_ascii,x
beq .found
inx #4
cpx #fe_sjis_ascii_end-fe_sjis_ascii-4
bcc .find
; Defensive fallback: unknown input becomes '?' without overrunning the field.
lda #$003F
bra .ascii
.found
lda.l fe_sjis_ascii+2,x
.ascii
plx
bra .encode
.space
lda #$0020
.encode
clc
adc #$0060
xba
ora #$0013
sta $0664,x
inx #2
iny #2
cpx #$000A
bcc .loop
.end
sep #$20
lda #$0F
sta $0664,x
rep #$30
jml $87A05D
assert pc() < $C0D500
