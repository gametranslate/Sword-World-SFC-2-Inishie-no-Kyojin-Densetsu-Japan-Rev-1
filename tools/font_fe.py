"""Exact FE white/shadow export. Grey is transparent; advances are retained."""
from pathlib import Path
import json,sys,unicodedata,struct
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
def main():
    font=json.loads((ROOT/'assets/FE5_LilManster_DialogueFont/font.json').read_text('utf8'))
    glyphs={g['char']:g for g in font['glyphs'] if g.get('char')}
    sys.path.insert(0,str(ROOT/'adapter'))
    from ui_icons import glyphs as icon_glyphs
    icons=icon_glyphs()
    out=ROOT/'adapter/assets';out.mkdir(exist_ok=True)
    data=bytearray();small=bytearray();width=[];grey=0
    for code in range(128):
        g=icons.get(code,glyphs.get(chr(code),glyphs[' ']));width.append(g['advance'])
        for row in g['rows']:
            grey+=row[:8].count('1')
            data.append(sum((v=='2')<<(7-x) for x,v in enumerate(row[:8])))
            data.append(sum((v=='3')<<(7-x) for x,v in enumerate(row[:8])))
        # Dense eight-pixel UI mode: area-reduce only the source white/shadow
        # layers. White wins when source pixels share a destination pixel.
        # Original 16px artwork remains untouched for dialogue/large UI.
        small.extend(bytes(16))
        for y in range(8):
            ys=[yy for yy in range(3,16) if (yy-3)*8//13==y]
            white=shadow=0
            for x in range(8):
                colors={g['rows'][yy][x] for yy in ys}
                if '2' in colors:white|=1<<(7-x)
                elif '3' in colors:shadow|=1<<(7-x)
            small.extend((white,shadow))
    masks=bytearray();bits=bytearray();right=bytearray()
    for shift in range(8):
        for code in range(128):
            for y in range(16):
                w,s=data[code*32+y*2:code*32+y*2+2]
                w=(w<<8)>>shift;s=(s<<8)>>shift
                wl,sl=w>>8,s>>8;wr,sr=w&255,s&255
                masks.extend(struct.pack('<H',0xff00|(255^sl)))
                bits.extend(struct.pack('<H',wl|((wl|sl)<<8)))
                right.extend(struct.pack('<H',((255^sr)|wr)|((wr|sr)<<8)))
    for name,blob in [('mask',masks),('bits',bits),('right',right)]:
        assert len(blob)==32768
        (out/f'fe_shift_{name}.bin').write_bytes(blob)
    (out/'fe_white_shadow.bin').write_bytes(data)
    (out/'fe_small_white_shadow.bin').write_bytes(small)
    fixed=bytearray()
    for ch in '0123456789+-':
        for y in range(8):
            white,shadow=small[ord(ch)*32+16+y*2:ord(ch)*32+18+y*2]
            # Numeric blitters retain native palette 0: index 0 is black,
            # index 3 is the native light stroke. Never use its gray index 2.
            fixed.extend(((255^shadow)|white,white))
    (out/'fe_fixed_digits.bin').write_bytes(fixed)
    # Hardcoded tilemap UI bypasses the character reader: slash, currency G,
    # and the shared Yes/No dialog. Compose with the same FE advances.
    ui=bytearray()
    for label,tiles in [('/',1),('G',1),('Yes',2),('No',2)]:
        white=[0]*8;shadow=[0]*8;cursor=0
        for ch in label:
            for y in range(8):
                w,s=small[ord(ch)*32+16+y*2:ord(ch)*32+18+y*2]
                for x in range(8):
                    if cursor+x>=tiles*8:continue
                    bit=1<<(tiles*8-1-cursor-x)
                    if w&(128>>x):white[y]|=bit
                    if s&(128>>x):shadow[y]|=bit
            cursor+=width[ord(ch)]
        assert cursor<=tiles*8
        for tile in range(tiles):
            shift=(tiles-tile-1)*8
            for y in range(8):
                w=(white[y]>>shift)&255;s=(shadow[y]>>shift)&255
                ui.extend(((255^s)|w,w))
    (out/'fe_fixed_ui.bin').write_bytes(ui)
    (out/'fe_widths.bin').write_bytes(bytes(width))
    sys.path.insert(0,str(ROOT/'adapter'))
    from name_entry import extended_table,normalize_char
    TABLE,extra=extended_table()
    native=bytearray(1280);sjis=[]
    for i,ch in enumerate(TABLE):
        normal=normalize_char(ch)
        # Native fullwidth spaces are structural padding in unconverted grids.
        # English spaces are explicit FE escapes and use the FE four-pixel width.
        if len(normal)==1 and 33<=ord(normal)<=126:
            native[i+32]=ord(normal)
            key=int.from_bytes(ch.encode('shift_jis'),'little')
            if key not in [p[0] for p in sjis]:sjis.append((key,ord(normal)))
    (out/'fe_native_ascii.bin').write_bytes(native)
    (out/'fe_sjis_ascii.bin').write_bytes(b''.join(struct.pack('<HH',*p) for p in sjis)+bytes(4))
    (out/'fe_extra_sjis.json').write_text(json.dumps([{'index':i,'bytes':b.hex()} for i,b in extra],indent=2),'utf8')
    (ROOT/'data/font_widths.json').write_text(json.dumps({chr(c):width[c] for c in range(32,127)},indent=2),'utf8')
    lines=['Hello, world!','Ill will: minimum spacing.','A quick brown fox jumps over the lazy dog.','0123456789 - Gamel - Agility - Strength']
    im=Image.new('RGB',(280,90),(41,58,74))
    for l,line in enumerate(lines):
        x=4
        for c in line:
            g=glyphs[c]
            for yy,row in enumerate(g['rows']):
                for xx,v in enumerate(row[:8]):
                    if v in '23':im.putpixel((x+xx,3+l*21+yy),(255,255,255) if v=='2' else (0,0,0))
            x+=g['advance']
    im.resize((840,270),Image.Resampling.NEAREST).save(ROOT/'analysis/fe_white_shadow_preview.png')
    hello=sum(width[ord(c)] for c in 'Hello')
    report={'glyphs':95,'discarded_grey_pixels':grey,'Hello_advance_px':hello,'width_source':'Original FE per-glyph advance, no Japanese 12px stride','white':'FE palette 2','shadow':'FE palette 3','removed':'FE palette 1 -> transparent'}
    (ROOT/'analysis/font_fe.json').write_text(json.dumps(report,indent=2),'utf8');print(report)
if __name__=='__main__':main()
