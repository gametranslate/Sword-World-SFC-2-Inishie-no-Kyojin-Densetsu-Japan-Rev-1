#!/usr/bin/env python3
"""
font_tool.py - FE5 (Thracia 776) "Lil' Manster v1.08" dialogue font toolkit.

Everything this tool needs is in font.json (same folder). Pillow is only
required for PNG output/preview (pip install pillow).

Commands
  extract  --rom ROM.sfc [--out DIR]       re-extract font.json etc. straight from the ROM
  preview  "text" -o out.png [--scale 3]   render text exactly like the game (VWF, shadow)
  encode   "text"                          Unicode text -> FE5 byte string (hex)
  tbl      -o font.tbl                     Atlas/Cartographer-style table file
  export   -o out.bin --format FMT [...]   convert glyphs to another game's tile format
  info                                     print metrics and glyph list

Export formats: snes2bpp, gb2bpp, snes4bpp, gba4bpp, nds4bpp, linear4bpp,
                1bpp, 8bpp, png
Run `python font_tool.py export -h` for the full option list.
"""
import argparse, json, os, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_JSON = os.path.join(HERE, "font.json")

# --------------------------------------------------------------------------
# ROM facts (verified by disassembly of $95:8064-$95:80B9 and $95:8652-$95:87B7)
# --------------------------------------------------------------------------
ROM_FONT_OFFSET   = 0x340000   # SNES $E8:8000 (LoROM), stored in $7E45AF/$7E45B0
ROM_WIDTH_OFFSET  = 0x0A9A50   # SNES $95:9A50, stored in $7E45B2/$7E45B3
GLYPHS_PER_PAGE   = 240        # byte codes 0x10..0xFF
GLYPHS_PER_ROW    = 8          # sheet is 8 glyphs (16 tiles) wide
GLYPH_ROW_BYTES   = 0x200      # one row of 8 glyphs = 2 tile rows x 16 tiles x 16 bytes

# Unicode meaning of every page-0 code that is not plain ASCII.
# None  = glyph exists but has no single Unicode meaning (see "special").
SPECIAL = {
    0x80:"Á",0x81:"À",0x82:"Â",0x83:"Ä",0x84:"Å",0x85:None,0x86:"É",0x87:"È",
    0x88:"Ê",0x89:"Ë",0x8A:"Í",0x8B:"Ì",0x8C:"Î",0x8D:"Ï",0x8E:"Ó",0x8F:"Ò",
    0x90:"Ô",0x91:"Ö",0x92:None,0x93:"Ø",0x94:"Ǿ",0x95:"Ú",0x96:"Ù",0x97:"Û",
    0x98:"Ü",0x99:"Ý",0x9A:"Ỳ",0x9B:"Ŷ",0x9C:"Ÿ",0x9D:"á",0x9E:"à",0x9F:"â",
    0xA0:"ä",0xA1:"å",0xA2:None,0xA3:"é",0xA4:"è",0xA5:"ê",0xA6:"ë",0xA7:"í",
    0xA8:"ì",0xA9:"î",0xAA:"ï",0xAB:"ó",0xAC:"ò",0xAD:"ô",0xAE:"ö",0xAF:None,
    0xB0:None,
    0xB1:"0",0xB2:"1",0xB3:"2",0xB4:"3",0xB5:"4",0xB6:"5",0xB7:"6",0xB8:"7",
    0xB9:"8",0xBA:"9",0xBB:":",0xBC:";",0xBD:"<",0xBE:"=",0xBF:">",
    0xC0:"ø",0xC1:"ǿ",0xC2:"ú",0xC3:"ù",0xC4:"û",0xC5:"ü",0xC6:"𝔄",0xC7:"ý",
    0xC8:"ℭ",0xC9:"𝔇",0xCA:"ỳ",0xCB:"𝔅",0xCC:"ŷ",0xCD:"𝔈",0xCE:"𝔖",0xCF:"ÿ",
    0xD0:"ß",0xD1:"Ç",0xD2:"ç",0xD3:"Ð",0xD4:"ð",0xD5:"€",0xD6:"Þ",0xD7:"þ",
    0xD8:"Ğ",0xD9:"ğ",0xDA:"İ",0xDB:"ı",0xDC:"Ñ",0xDD:"ñ",0xDE:"Ş",0xDF:"ş",
    0xF0:"¡",0xF1:"¿",0xF2:"°",0xF3:"“",0xF4:"”",0xF5:None,0xF6:None,0xF7:"♪",
    0xF8:"ᵈ",0xF9:"ʰ",0xFA:"ⁿ",0xFB:"ʳ",0xFC:"ˢ",0xFD:"ᵗ",0xFE:"—",0xFF:None,
}
NOTES = {
    0x85:"left half of Æ (draw 0x85 then 'E' 0x45)",
    0x92:"left half of Œ (draw 0x92 then 'E' 0x45)",
    0xA2:"left half of æ (draw 0xA2 then 'e' 0x65)",
    0xAF:"left half of œ (draw 0xAF then 'e' 0x65)",
    0xB0:"blank, width 4",
    0xF5:"left lobe of a heart (draw 0xF5 then 0xF6)",
    0xF6:"right lobe of a heart (draw 0xF5 then 0xF6)",
    0xFF:"blank, width 1 (thin space)",
    0x7F:"blank, width 1 (thin space)",
    0xC6:"decorative blackletter capital A", 0xC8:"decorative blackletter capital C",
    0xC9:"decorative blackletter capital D", 0xCB:"decorative blackletter capital B",
    0xCD:"decorative blackletter capital E", 0xCE:"decorative blackletter capital S",
    0xF3:"opening curly double quote (game script uses it: “Thug”)",
    0xF4:"closing curly double quote",
    0xFE:"em dash (script uses it before line breaks)",
    0xF8:"superscript d (ordinals: 2ⁿᵈ)", 0xF9:"superscript h (4ᵗʰ)",
    0xFA:"superscript n", 0xFB:"superscript r (3ʳᵈ)", 0xFC:"superscript s (1ˢᵗ)",
    0xFD:"superscript t",
}
for _c in range(0xB1, 0xC0):
    NOTES[_c] = "duplicate of 0x%02X (identical bitmap)" % (_c - 0x81)
for _c in list(range(0x10, 0x20)) + list(range(0xE0, 0xF0)):
    NOTES[_c] = "blank/unused, width 4"
# Edits made on purpose for this package (applied by `extract` unless --original):
# the ROM's curly quotes 0xF3/0xF4 look slanted, so they are redrawn as the straight
# double quote 0x22 (two vertical ticks) with the same advance width.
GLYPH_OVERRIDES = {0xF3: 0x22, 0xF4: 0x22}
for _c in GLYPH_OVERRIDES:
    NOTES[_c] = ("MODIFIED: redrawn as straight double quote (copy of 0x%02X); "
                 "original ROM glyph was a slanted curly quote. Use `extract --original` to get it back."
                 % GLYPH_OVERRIDES[_c])
# multi-glyph sequences for characters drawn with two codes
LIGATURES = {"Æ":[0x85,0x45], "Œ":[0x92,0x45], "æ":[0xA2,0x65], "œ":[0xAF,0x65], "♥":[0xF5,0xF6]}

# --------------------------------------------------------------------------
def load_font(path=FONT_JSON):
    with open(path, encoding="utf-8") as f:
        F = json.load(f)
    F["_by_code"] = {int(g["code"], 16): g for g in F["glyphs"]}
    cmap = {}
    for g in F["glyphs"]:
        ch = g.get("char")
        if ch and ch not in cmap:          # first (canonical) code wins over duplicates
            cmap[ch] = [int(g["code"], 16)]
    for ch, seq in F.get("ligatures", {}).items():
        cmap.setdefault(ch, [int(x, 16) for x in seq])
    F["_cmap"] = cmap
    return F

def glyph_pixels(g):
    return [[int(c) for c in row] for row in g["rows"]]

# --------------------------------------------------------------------------
# extract
# --------------------------------------------------------------------------
def _tile2bpp(d, o):
    return [[((d[o+2*r] >> (7-c)) & 1) | (((d[o+2*r+1] >> (7-c)) & 1) << 1) for c in range(8)] for r in range(8)]

def rom_glyph(d, idx, base=ROM_FONT_OFFSET):
    o = base + (idx // GLYPHS_PER_ROW) * GLYPH_ROW_BYTES + (idx % GLYPHS_PER_ROW) * 0x20
    g = [[0]*16 for _ in range(16)]
    for dx, dy, off in ((0,0,0x000), (8,0,0x010), (0,8,0x100), (8,8,0x110)):
        t = _tile2bpp(d, o + off)
        for y in range(8):
            for x in range(8):
                g[dy+y][dx+x] = t[y][x]
    return g

def cmd_extract(a):
    d = open(a.rom, "rb").read()
    if len(d) % 0x8000 == 512:
        d = d[512:]                          # strip copier header
    if d[0x7FC0:0x7FD5] != b"FIREEMBLEM5ROM       ":
        print("warning: internal header is not FIREEMBLEM5ROM", file=sys.stderr)
    glyphs = []
    for code in range(0x10, 0x100):
        idx = code - 0x10
        px = rom_glyph(d, idx)
        ink = [(x, y) for y in range(16) for x in range(16) if px[y][x]]
        ch = SPECIAL.get(code, chr(code) if 0x20 <= code <= 0x7E else None)
        if code == 0x7F: ch = None
        e = {"code": "0x%02X" % code, "char": ch,
             "unicode": ("U+%04X" % ord(ch)) if ch else None,
             "name": (unicodedata.name(ch, "") if ch else "") or None,
             "advance": d[ROM_WIDTH_OFFSET + idx],
             "ink_bbox": [min(p[0] for p in ink), min(p[1] for p in ink),
                          max(p[0] for p in ink), max(p[1] for p in ink)] if ink else None,
             "rows": ["".join(str(v) for v in r) for r in px]}
        if code in NOTES and not (a.original and code in GLYPH_OVERRIDES):
            e["note"] = NOTES[code]
        glyphs.append(e)
    if not a.original:
        by = {int(g["code"], 16): g for g in glyphs}
        for dst, src in GLYPH_OVERRIDES.items():
            for k in ("rows", "advance", "ink_bbox"):
                by[dst][k] = by[src][k]
            by[dst]["modified_from_rom"] = True
    out = a.out or HERE
    os.makedirs(out, exist_ok=True)
    meta = json.load(open(os.path.join(HERE, "font_meta.json"), encoding="utf-8")) \
        if os.path.exists(os.path.join(HERE, "font_meta.json")) else {}
    F = dict(meta)
    F["ligatures"] = {k: ["0x%02X" % c for c in v] for k, v in LIGATURES.items()}
    F["modifications"] = [] if a.original else [
        {"code": "0x%02X" % k, "change": "bitmap and advance copied from 0x%02X (straight double quote)" % v}
        for k, v in GLYPH_OVERRIDES.items()]
    F["glyphs"] = glyphs
    with open(os.path.join(out, "font.json"), "w", encoding="utf-8") as f:
        json.dump(F, f, ensure_ascii=False, indent=1)
    # raw dumps exactly as stored in the ROM
    open(os.path.join(out, "rom_font_page0_snes2bpp.bin"), "wb").write(
        d[ROM_FONT_OFFSET:ROM_FONT_OFFSET + 30 * GLYPH_ROW_BYTES])
    open(os.path.join(out, "rom_widths_page0.bin"), "wb").write(
        d[ROM_WIDTH_OFFSET:ROM_WIDTH_OFFSET + GLYPHS_PER_PAGE])
    print("extracted %d glyphs to %s" % (len(glyphs), out))

# --------------------------------------------------------------------------
# text -> codes, preview
# --------------------------------------------------------------------------
def text_to_codes(F, text, fallback="?"):
    out = []
    for ch in text:
        if ch == "\n":
            out.append(0x02); continue          # FE5 newline control code
        seq = F["_cmap"].get(ch)
        if seq is None:
            seq = F["_cmap"].get(unicodedata.normalize("NFC", ch)) or F["_cmap"][fallback]
        out.extend(seq)
    return out

def render_codes(F, codes, scale=1, bg=(40, 48, 90), pad=4, palette=None):
    from PIL import Image
    pal = palette or {int(k): tuple(v["rgb"]) for k, v in F["palette"].items() if v.get("rgb")}
    lines, cur = [], []
    for c in codes:
        if c == 0x02: lines.append(cur); cur = []
        else: cur.append(c)
    lines.append(cur)
    lh = F["metrics"]["line_height"]
    W = max([sum(F["_by_code"][c]["advance"] for c in l) for l in lines] + [1]) + 16
    im = Image.new("RGB", (W + 2*pad, lh*len(lines) + 2*pad), bg)
    buf = [[0]*W for _ in range(lh*len(lines))]
    for li, l in enumerate(lines):
        x = 0
        for c in l:
            g = F["_by_code"][c]; px = glyph_pixels(g)
            for y in range(16):
                for xx in range(16):
                    if px[y][xx]:
                        buf[li*lh + y][x + xx] |= px[y][xx]   # the game ORs bitplanes
            x += g["advance"]
    for y, row in enumerate(buf):
        for x, v in enumerate(row):
            if v: im.putpixel((x + pad, y + pad), pal[v])
    if scale > 1:
        im = im.resize((im.width*scale, im.height*scale), Image.NEAREST)
    return im

def cmd_preview(a):
    F = load_font()
    text = a.text.replace("\\n", "\n")
    render_codes(F, text_to_codes(F, text), scale=a.scale).save(a.o)
    print("wrote", a.o)

def cmd_encode(a):
    F = load_font()
    print(" ".join("%02X" % c for c in text_to_codes(F, a.text.replace("\\n", "\n"))))

def cmd_tbl(a):
    F = load_font()
    lines = ["02=\\n"]
    seen = set()
    for g in F["glyphs"]:
        if g["char"] and g["char"] not in seen:     # skip duplicate bitmaps (0xB1-0xBF)
            seen.add(g["char"])
            lines.append("%s=%s" % (g["code"][2:], g["char"]))
    for ch, seq in F["ligatures"].items():
        lines.append("%s=%s" % ("".join(s[2:] for s in seq), ch))
    open(a.o, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("wrote", a.o)

def cmd_info(a):
    F = load_font()
    print(json.dumps(F["metrics"], indent=1))
    for g in F["glyphs"]:
        print(g["code"], repr(g["char"]), "adv=%d" % g["advance"], g.get("note", ""))

# --------------------------------------------------------------------------
# export
# --------------------------------------------------------------------------
def parse_codes(F, spec_codes, spec_chars):
    if spec_chars is not None:
        seq = []
        for ch in spec_chars:
            if ch in F["_cmap"] and len(F["_cmap"][ch]) == 1:
                seq.append(F["_cmap"][ch][0])
            else:
                raise SystemExit("character %r has no single glyph in this font" % ch)
        return seq
    out = []
    for part in (spec_codes or "0x20-0xFF").split(","):
        if "-" in part:
            lo, hi = part.split("-"); out.extend(range(int(lo, 0), int(hi, 0) + 1))
        else:
            out.append(int(part, 0))
    return out

def build_canvas(F, codes, a):
    """Lay glyphs out on an indexed canvas (list of rows of palette indices)."""
    cw, ch = a.cell_w, a.cell_h
    per_row = a.glyphs_per_row if a.layout == "sheet" else 1
    nrows = (len(codes) + per_row - 1) // per_row
    cmap = [int(x, 0) for x in a.color_map.split(",")]          # src value 0..3 -> dst index
    canvas = [[cmap[0]] * (cw * per_row) for _ in range(ch * nrows)]
    for i, c in enumerate(codes):
        px = glyph_pixels(F["_by_code"][c])
        gx, gy = (i % per_row) * cw, (i // per_row) * ch
        for y in range(ch):
            sy = y + a.y_offset
            for x in range(cw):
                v = px[sy][x] if 0 <= sy < 16 and x < 16 else 0
                if a.mono: v = 2 if v == 2 or (v == 1 and a.mono_keep_edge) else 0
                canvas[gy + y][gx + x] = cmap[v]
    return canvas

def tiles_from_canvas(canvas, a):
    """Yield 8x8 tiles. layout=sheet -> row-major over the whole sheet (FE5 style);
       layout=cell -> each glyph's tiles consecutive (row-major inside the glyph)."""
    H, W = len(canvas), len(canvas[0])
    if a.layout == "sheet":
        for ty in range(0, H, 8):
            for tx in range(0, W, 8):
                yield [canvas[ty+y][tx:tx+8] for y in range(8)]
    else:
        for gy in range(0, H, a.cell_h):
            for ty in range(gy, gy + a.cell_h, 8):
                for tx in range(0, W, 8):
                    yield [canvas[ty+y][tx:tx+8] for y in range(8)]

def enc_tile(t, fmt):
    b = bytearray()
    if fmt in ("snes2bpp", "gb2bpp"):
        for r in t:
            b.append(sum(((v & 1) << (7-x)) for x, v in enumerate(r)))
            b.append(sum((((v >> 1) & 1) << (7-x)) for x, v in enumerate(r)))
    elif fmt == "snes4bpp":
        for r in t:
            b.append(sum(((v & 1) << (7-x)) for x, v in enumerate(r)))
            b.append(sum((((v >> 1) & 1) << (7-x)) for x, v in enumerate(r)))
        for r in t:
            b.append(sum((((v >> 2) & 1) << (7-x)) for x, v in enumerate(r)))
            b.append(sum((((v >> 3) & 1) << (7-x)) for x, v in enumerate(r)))
    elif fmt in ("gba4bpp", "nds4bpp"):
        for r in t:
            for x in range(0, 8, 2):
                b.append((r[x] & 15) | ((r[x+1] & 15) << 4))     # low nibble = left pixel
    elif fmt == "1bpp":
        for r in t:
            b.append(sum(((1 if v else 0) << (7-x)) for x, v in enumerate(r)))
    elif fmt == "8bpp":
        for r in t: b.extend(v & 255 for v in r)
    else:
        raise SystemExit("unknown format " + fmt)
    return bytes(b)

def cmd_export(a):
    F = load_font()
    codes = parse_codes(F, a.codes, a.chars)
    canvas = build_canvas(F, codes, a)
    if a.format == "png":
        from PIL import Image
        im = Image.new("P", (len(canvas[0]), len(canvas)))
        pal = [0]*768
        for k, v in F["palette"].items():
            rgb = v.get("rgb") or [255, 0, 255]
            idx = [int(x, 0) for x in a.color_map.split(",")][int(k)]
            pal[idx*3:idx*3+3] = rgb
        im.putpalette(pal)
        im.putdata([v for row in canvas for v in row])
        im.save(a.o, transparency=[int(x, 0) for x in a.color_map.split(",")][0])
    elif a.format == "linear4bpp":
        # untiled, row-major over the whole canvas (PS1 VRAM/TIM style), low nibble = left pixel
        if len(canvas[0]) % 2: raise SystemExit("linear4bpp needs an even canvas width")
        with open(a.o, "wb") as f:
            for row in canvas:
                f.write(bytes((row[x] & 15) | ((row[x+1] & 15) << 4) for x in range(0, len(row), 2)))
        print("canvas %dx%d px (width x height)" % (len(canvas[0]), len(canvas)))
    else:
        if a.cell_w % 8 or a.cell_h % 8:
            raise SystemExit("tile formats need cell sizes that are multiples of 8")
        with open(a.o, "wb") as f:
            for t in tiles_from_canvas(canvas, a):
                f.write(enc_tile(t, a.format))
    if a.widths:
        with open(a.widths, "wb") as f:
            f.write(bytes(max(0, min(255, F["_by_code"][c]["advance"] + a.width_adjust)) for c in codes))
    if a.map:
        with open(a.map, "w", encoding="utf-8") as f:
            for i, c in enumerate(codes):
                g = F["_by_code"][c]
                f.write("%d\t%s\t%s\t%d\n" % (i, g["code"], g["char"] or "", g["advance"]))
    print("exported %d glyphs -> %s" % (len(codes), a.o))

# --------------------------------------------------------------------------
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    e = s.add_parser("extract"); e.add_argument("--rom", required=True); e.add_argument("--out")
    e.add_argument("--original", action="store_true", help="do not apply GLYPH_OVERRIDES (pure ROM font)")
    e.set_defaults(fn=cmd_extract)
    v = s.add_parser("preview"); v.add_argument("text"); v.add_argument("-o", default="preview.png")
    v.add_argument("--scale", type=int, default=3); v.set_defaults(fn=cmd_preview)
    n = s.add_parser("encode"); n.add_argument("text"); n.set_defaults(fn=cmd_encode)
    t = s.add_parser("tbl"); t.add_argument("-o", default="font.tbl"); t.set_defaults(fn=cmd_tbl)
    i = s.add_parser("info"); i.set_defaults(fn=cmd_info)
    x = s.add_parser("export", help="convert glyphs to another tile format")
    x.add_argument("-o", required=True, help="output file")
    x.add_argument("--format", required=True,
                   choices=["snes2bpp","gb2bpp","snes4bpp","gba4bpp","nds4bpp","linear4bpp","1bpp","8bpp","png"])
    x.add_argument("--codes", help="FE5 codes, e.g. 0x20-0x7E,0x80-0xDF (default 0x20-0xFF)")
    x.add_argument("--chars", help="export in the order of these Unicode characters instead (target game's order)")
    x.add_argument("--layout", choices=["cell", "sheet"], default="cell",
                   help="cell = each glyph's tiles consecutive; sheet = tiles row-major over a sheet")
    x.add_argument("--glyphs-per-row", type=int, default=8, help="sheet width in glyphs (FE5 uses 8)")
    x.add_argument("--cell-w", type=int, default=16); x.add_argument("--cell-h", type=int, default=16)
    x.add_argument("--y-offset", type=int, default=0, help="first source row to copy (crop top)")
    x.add_argument("--color-map", default="0,1,2,3",
                   help="target palette index for source values 0(transp),1(edge),2(main),3(shadow)")
    x.add_argument("--mono", action="store_true", help="keep only the main stroke (drop shadow)")
    x.add_argument("--mono-keep-edge", action="store_true", help="with --mono, keep edge pixels too")
    x.add_argument("--widths", help="also write a 1-byte-per-glyph advance-width table")
    x.add_argument("--width-adjust", type=int, default=0, help="add N to every advance width")
    x.add_argument("--map", help="also write a TSV index->code->char->advance map")
    x.set_defaults(fn=cmd_export)
    a = p.parse_args(); a.fn(a)

if __name__ == "__main__":
    main()
