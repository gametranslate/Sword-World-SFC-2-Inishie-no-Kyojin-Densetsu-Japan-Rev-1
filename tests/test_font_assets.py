"""Check the font-source contract, including native numeric tile isolation."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
font=json.loads((ROOT/'assets/FE5_LilManster_DialogueFont/font.json').read_text('utf8'))
glyphs={g['char']:g for g in font['glyphs'] if g.get('char')}
large=(ROOT/'adapter/assets/fe_white_shadow.bin').read_bytes()
small=(ROOT/'adapter/assets/fe_small_white_shadow.bin').read_bytes()
fixed=(ROOT/'adapter/assets/fe_fixed_digits.bin').read_bytes()
widths=(ROOT/'adapter/assets/fe_widths.bin').read_bytes()
for code in range(32,127):
    g=glyphs[chr(code)]
    assert widths[code]==g['advance']
    for y,row in enumerate(g['rows']):
        for x,c in enumerate(row[:8]):
            white=(large[code*32+y*2]>>(7-x))&1
            shadow=(large[code*32+y*2+1]>>(7-x))&1
            assert white==(c=='2') and shadow==(c=='3'),(code,x,y)
for i,ch in enumerate('0123456789+-'):
    for y in range(8):
        white,shadow=small[ord(ch)*32+16+y*2:ord(ch)*32+18+y*2]
        p0,p1=fixed[i*16+y*2:i*16+y*2+2]
        for x in range(8):
            pixel=((p0>>x)&1)|(((p1>>x)&1)<<1)
            expected=3 if white&(1<<x) else 0 if shadow&(1<<x) else 1
            assert pixel==expected
ui=(ROOT/'adapter/assets/fe_fixed_ui.bin').read_bytes()
assert len(ui)==96
offset=0
for label,tiles in [('/',1),('G',1),('Yes',2),('No',2)]:
    for y in range(8):
        expected=[1]*(tiles*8);cursor=0
        for ch in label:
            w,s=small[ord(ch)*32+16+y*2:ord(ch)*32+18+y*2]
            for x in range(8):
                if cursor+x>=tiles*8:continue
                if w&(128>>x):expected[cursor+x]=3
                elif s&(128>>x) and expected[cursor+x]!=3:expected[cursor+x]=0
            cursor+=widths[ord(ch)]
        for x,pixel in enumerate(expected):
            tile=x//8;bit=7-x%8;p0,p1=ui[offset+tile*16+y*2:offset+tile*16+y*2+2]
            assert ((p0>>bit)&1)|(((p1>>bit)&1)<<1)==pixel,(label,x,y)
    offset+=tiles*16
print('PASS: all 95 ASCII FE glyphs retain white/shadow only and original advances; fixed digits and static UI match FE composition without gray pixels')
