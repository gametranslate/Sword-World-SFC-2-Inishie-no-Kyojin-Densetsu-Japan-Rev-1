lorom
; The original group/inline pointers stay intact. Redirect only documented
; entrypoints, using a sorted table per source bank. Expanded strings never
; enter this lookup. A table cannot straddle a LoROM bank.
org $82E058
jml mapped_read
nop #2

org $C0B000
mapped_read:
rep #$30
pha
phx
phy
lda $A3
and #$007F
cmp #$0040
bcs .no_map
lda $A1
cmp #$8000
bcc .no_map
ldx #$0010
.save
lda $20,x
pha
dex #2
bpl .save
lda $A3
and #$007F
asl #3
tax
lda.l map_directory,x
sta $2A
lda.l map_directory+2,x
sta $2C
lda.l map_directory+4,x
sta $22
stz $20
.search
lda $20
cmp $22
bcs .done
clc
adc $22
lsr
sta $24
asl #3
tay
lda [$2A],y
cmp $A1
bcc .lower
bne .upper
iny #2
lda [$2A],y
sta $A1
iny #2
lda [$2A],y
sta $A3
bra .done
.lower
lda $24
inc
sta $20
bra .search
.upper
lda $24
sta $22
bra .search
.done
ldx #$0000
.restore
pla
sta $20,x
inx #2
cpx #$0012
bcc .restore
.no_map
ply
plx
pla
jml read_char
assert pc() < $C0C000

org $C18000
map_directory:
incbin "assets/pointer_map.bin"
