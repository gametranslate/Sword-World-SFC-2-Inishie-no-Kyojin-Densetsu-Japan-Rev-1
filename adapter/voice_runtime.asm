lorom
; Original inactive-voice scanner resumes at any control, so a translated
; long variant containing a newline would leak its remaining words. Extend
; skipping only for relocated English text (source bank $C4 or above).
org $82FA76
jml fe_voice_skip_control

org $C0D100
fe_voice_skip_control:
rep #$30
pha
lda $A3
and #$00FF
cmp #$00C4
bcc .native
pla
pha
and #$00FF
cmp #$0014
bcs .native
cmp #$000F
beq .native
cmp #$000C
beq .native
cmp #$0007
beq .native
phx
tax
lda.l voice_arg_lengths,x
and #$00FF
inc
clc
adc $A1
sta $A1
plx
pla
jml $82FA45
.native
pla
jml $82E058
voice_arg_lengths:
db 9,1,0,2,0,1,5,0,4,6,6,4,0,0,2,0
assert pc() < $C0D200
