; Presentation state is separate from the native cursor/selection state.
; $702060: published visibility, $702062: field mode, $702068: sleep.
org $FEE100
field_upload_window:
php
rep #$20
pha
lda.l $702062
beq .native
; Only the explicitly scheduled final tilemap publishes the new visibility.
lda.l $702066
beq .restore
lda #$0000
sta.l $702066
jsl field_publish_visibility
.restore
jsl field_static_window
bra .done
.native
lda #$0000
sta.l $702066
stz $2128
.done
pla
plp
jsl $81A89D
rtl

field_publish_visibility:
lda $1CF4
bmi .battle
lda $061A
ora.l $70205C
beq .hide
lda.l $702068
bne .hide
.battle
lda #$0001
bra .store
.hide
lda #$0000
.store
sta.l $702060
rtl

field_static_window:
php
sep #$20
stz $2128
lda $1CF5
bmi .show
lda.l $702060
bne .show
lda #$FF
bra .write
.show
lda #$00
.write
sta $2129
plp
rtl
assert pc() < $FEE180

org $FEE180
field_tilemap_only:
rep #$20
jsl field_detect_context
lda.l $702062
beq .native
; Field close/map callers need the pending FE cache and all 0800 tilemap bytes.
lda #$0001
sta.l $70206A
; DCFC is a plain tilemap transfer: it must not repaint the previous
; selector/scroll arrows into the caller's already-cleared map. Preserve
; pointers for callers that resume selection after this transfer.
lda $0620
pha
lda $0624
pha
lda $0628
pha
lda $062C
pha
stz $0620
stz $0624
stz $0628
stz $062C
jsl $82E44D
pla
sta $062C
pla
sta $0628
pla
sta $0624
pla
sta $0620
rtl
.native
; Preserve the original DMA channel, flags and wait for every other context.
sep #$20
lda $9F
jml $82DD00
assert pc() < $FEE200

org $FEE200
field_sleep_begin:
rep #$20
lda #$0001
sta.l $702068
jsl $8090BF
rtl
org $FEE240
field_sleep_end:
rep #$20
lda #$0000
sta.l $702068
jsl $84DFCE
rtl
assert pc() < $FEE280

org $FEE280
field_window_setup:
jsl field_detect_context
lda.l $702062
beq .native
lda.l $702060
beq .hidden
lda #$0000
bra .resume
.hidden
lda #$017A
bra .resume
.native
lda $1BE5
and #$7FFF
.resume
jml $81B72E
assert pc() < $FEE300

org $FEE300
field_detect_context:
; The upload NMI temporarily replaces this vector. Sample the ordinary
; vector BEFORE uploading. Field and battle share this vector; records do not.
php
rep #$20
pha
lda $1FF8
cmp #$831D
bne .other
lda $1FFA
and #$00FF
cmp #$0080
bne .other
lda #$0001
bra .store
.other
lda #$0000
.store
sta.l $702062
pla
plp
rtl
assert pc() < $FEE340

org $FEE340
field_tilemap_length:
lda.l $70206A
beq .normal
lda #$0000
sta.l $70206A
lda #$0800
bra .store
.normal
lda #$0700
.store
sta $4305
rtl
assert pc() < $FEE380

org $FEE3C0
field_schedule_tilemap:
lda #$0001
sta.l $702066
tsb $9F
rtl
assert pc() < $FEE400

org $FEE400
field_close_dialogue:
rep #$20
stz $061A
jsl field_detect_context
lda.l $702062
beq .resume
; This is the actual dialogue retirement, not a temporary selection reset.
lda #$0000
sta.l $70205C
sta.l $702060
.resume
jml $81F632
assert pc() <= $FEE440

org $FEE440
field_menu_exit:
; Only the top-level field menu is returning to exploration here. Hide the
; currently published menu before DBA5 enables HDMA and starts its upload.
; Both window writers then see the same hidden state throughout the transfer.
php
rep #$20
pha
lda #$0000
sta.l $702060
pla
plp
jml $82DBA5
assert pc() < $FEE480
