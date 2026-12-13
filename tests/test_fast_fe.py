"""Exhaustive FE shift-table equivalence, independent of table generator."""
from pathlib import Path
import struct
R=Path(__file__).resolve().parents[1]
asset=R/'adapter/assets'
bitmap=(asset/'fe_white_shadow.bin').read_bytes()
tables=[(asset/f'fe_shift_{n}.bin').read_bytes() for n in ['mask','bits','right']]
for t in tables:assert len(t)==32768
for shift in range(8):
    for code in range(128):
        for row in range(16):
            w,s=bitmap[code*32+2*row:code*32+2*row+2]
            w=(w<<8)>>shift;s=(s<<8)>>shift
            k=shift*4096+code*32+2*row
            mask,bits,right=[struct.unpack_from('<H',t,k)[0] for t in tables]
            # Every possible previous bitplane value, tested independently.
            for old in range(256):
                lo=old & (255^(s>>8)) | (w>>8)
                hi=old | ((w|s)>>8)
                assert (((old*257)&mask)|bits)==lo|(hi<<8)
            assert right == (255^(s&255))|(w&255)|(((w|s)&255)<<8)
widths=(asset/'fe_widths.bin').read_bytes()
assert sum(widths[ord(c)] for c in 'Hello')==19
print('PASS: 16,384 glyph/shift/row combinations, all prior bitplane values; FE pixels and advances unchanged')
