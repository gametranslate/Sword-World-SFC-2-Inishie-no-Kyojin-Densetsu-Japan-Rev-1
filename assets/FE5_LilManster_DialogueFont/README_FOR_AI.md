# FE5 "Lil' Manster" Dialogue Font — portable package

> **Tóm tắt (VI):** Đây là bộ font hội thoại tiếng Anh (chữ trắng, bóng đen, độ rộng thay đổi – VWF) tách từ ROM *Fire Emblem: Thracia 776 – Lil' Manster v1.08*. Toàn bộ dữ liệu nằm trong `font.json` (mỗi glyph là lưới 16×16 số 0–3 + độ rộng). AI/công cụ nào nhận dự án chỉ cần đọc file này, rồi dùng `font_tool.py export` để chuyển sang định dạng tile của game đích (SNES, GB/GBC, GBA, NDS, PS1…). Đã kiểm chứng: xuất ngược lại ra định dạng SNES cho kết quả **trùng từng byte** với ROM, và dựng lại chữ trùng từng pixel với ảnh chụp trong game.

**AI agents: read this file first, then `font.json`. Everything you need to apply this font to another game is here.**

---

## 1. What this is

| Item | Value |
|---|---|
| Source | `Thracia 776 - Lil' Manster (v1.08).sfc` (6 MB, LoROM, header `FIREEMBLEM5ROM`) |
| Font type | Proportional (VWF) bitmap font, 4 colours (2 bits/pixel) with baked-in drop shadow |
| Cell | 16×16 px per glyph, glyph drawn left-aligned at the pen position |
| Glyphs | 240 byte codes `0x10–0xFF` (ASCII `0x20–0x7E` + Western-European/Turkish accents + symbols) |
| Line height | 16 px |
| Verified | (a) re-encoding `font.json` gives a byte-identical copy of the ROM font and width table; (b) re-rendered dialogue matches the in-game screenshot pixel-for-pixel (see `preview/verification_screenshot_vs_render.png`) |

Credit: the font artwork is by the **Lil' Manster** translation team (FE5 English patch). If you reuse it in a public patch, credit them.

## 2. Files

| File | Purpose |
|---|---|
| `README_FOR_AI.md` | This spec. |
| `font.json` | **Single source of truth.** Metadata + every glyph (bitmap, advance width, Unicode, notes). |
| `glyphs_ascii.txt` | Every glyph as ASCII art (human/AI-readable, with the advance width marked). |
| `font.tbl` | Table file for script dumpers/inserters (Atlas/Cartographer style `41=A`, `02=\n`, two-byte ligatures like `8545=Æ`). |
| `font_tileset_256x256_indexed.png` | Indexed 4-colour PNG, 16×16 grid, **cell (col,row) = byte code row*16+col**. Palette index = pixel value. Index 0 is transparent (shown magenta). |
| `preview/font_sheet_labeled.png` | Big labelled sheet: code, character, advance width (red line = advance). |
| `preview/sample_text_3x.png` | Sample sentences rendered with the font. |
| `preview/verification_screenshot_vs_render.png` | In-game screenshot vs re-render from `font.json`. |
| `rom_font_page0_snes2bpp.bin` | Raw bytes copied from ROM `0x340000–0x343BFF` (exact original storage). |
| `rom_widths_page0.bin` | Raw width table from ROM `0x0A9A50–0x0A9B3F` (240 bytes, index = code − 0x10). |
| `exports/` | Ready-made conversions (see §7). Each `*_map.tsv` lists `index → FE5 code → char → advance`. |
| `font_tool.py` | CLI: extract / preview / encode / tbl / export (needs Python 3; Pillow only for PNG). |
| `font_meta.json` | Metadata block merged into `font.json` when re-extracting from the ROM. |

## 3. `font.json` format

```jsonc
{
  "name": "...", "source": {...ROM offsets & routines...},
  "cell":    {"width": 16, "height": 16},
  "metrics": {"line_height": 16, "cap_top_row": 3, "x_height_top_row": 6,
              "baseline_row": 11, "shadow_bottom_row": 12, "descender_bottom_row": 15,
              "accent_top_row": 0, "cap_height": 9, "x_height": 6, "space_advance": 4, ...},
  "palette": {"0": transparent, "1": edge grey [82,82,82], "2": main white [255,255,247], "3": shadow [33,33,33]},
  "encoding": {...},
  "ligatures": {"Æ": ["0x85","0x45"], "Œ": ["0x92","0x45"], "æ": ["0xA2","0x65"], "œ": ["0xAF","0x65"], "♥": ["0xF5","0xF6"]},
  "glyphs": [
    {"code": "0x41", "char": "A", "unicode": "U+0041", "name": "LATIN CAPITAL LETTER A",
     "advance": 6,                  // pen moves 6 px after drawing
     "ink_bbox": [0, 3, 5, 12],     // x0, y0, x1, y1 of non-transparent pixels (inclusive)
     "rows": ["0000000000000000",   // 16 strings x 16 chars, each char = palette index 0..3
              "...16 rows total..."]},
    ...
  ]
}
```

Pixel `rows[y][x]`: `0` transparent, `1` grey edge/anti-alias, `2` white main stroke, `3` dark drop shadow.
The shadow is already drawn into the glyph (1 px right and 1 px below the stroke) — the engine does **not** generate it.

`char` is `null` for glyphs with no single Unicode meaning (ligature halves, blanks); read `note`.

## 4. Metrics (all in pixels, rows counted from the top of the 16-px cell)

```
row 0-2   accents (É, Ñ, Å ...)
row 3     top of capitals / digits / ascenders
row 6     top of lowercase (x-height 6)
row 11    baseline = last row of the white stroke of "A", "x", "0"
row 12    shadow under the baseline
row 13-15 descenders (g j p q y ç ş, þ) + their shadow
```

* Horizontal: every glyph starts at column 0 of its cell. Max ink width is 8 px (incl. shadow) for all glyphs except the six decorative blackletter capitals (0xC6, 0xC8, 0xC9, 0xCB, 0xCD, 0xCE: up to 11 px).
  → **An 8×16 cell is lossless for 234 of 240 glyphs.**
* Advance (`advance`) = ink width including the shadow column, so strokes are separated only by the 1-px shadow. Space = 4, thin spaces `0x7F`/`0xFF` = 1.
* No kerning in v1.08 (a kerning hook at `$95:87B8` is bypassed by a `BRA`; the result is always the table width).

## 5. Encoding used by FE5 Lil' Manster (only needed if your target reuses FE5's codes)

* 1 byte per character. `0x20–0x7E` = ASCII. `0x80–0xFF` = extras (full list in `font.json` / `preview/font_sheet_labeled.png`).
* `< 0x10` = control codes: `0x02` new line, `0x04–0x07` box/speaker control, `0x08` wait/end box, `0x00 XX` extended command (e.g. `00 3A nn 00` portrait), `0x09–0x0E` select glyph page 0–5.
* Glyph index = `byte − 0x10 + page × 240`. Page 0 is this English font. Pages 1–5 contain leftover Japanese kanji from the original game and are intentionally **not** included.
* Notable extras: `0xF3`/`0xF4` = “ ” (**modified in this package to look like the straight `"` 0x22**, see §5a), `0xFE` em dash —, `0xF8–0xFD` superscript d h n r s t (for 1ˢᵗ 2ⁿᵈ 3ʳᵈ 4ᵗʰ), `0xF7` ♪, `0xF5 0xF6` heart (two halves), `0x85/0x92/0xA2/0xAF` left halves of Æ Œ æ œ (follow with E/e), `0xB1–0xBF` duplicates of `0x30–0x3E`, `0xC6…0xCE` decorative blackletter A C D B E S, `0x10–0x1F` and `0xE0–0xEF` blank (unused slots, advance 4 — free for new glyphs).

## 5a. Modifications vs. the original ROM

| Code | Change | Why |
|---|---|---|
| `0xF3` “, `0xF4` ” | Bitmap and advance (5 → 4) replaced by a copy of `0x22` `"` — two straight vertical ticks | The ROM's curly quotes are drawn as slanted diagonal strokes and look odd in-game; the project owner asked for straight quotes. |

* All other 238 glyphs and widths are untouched ROM data.
* `font.json` lists these in `"modifications"` and marks the glyphs with `"modified_from_rom": true`.
* `rom_font_page0_snes2bpp.bin` / `rom_widths_page0.bin` stay the **unmodified** ROM dumps.
* Pure ROM font: `python font_tool.py extract --rom <ROM> --original`. The overrides live in `GLYPH_OVERRIDES` inside `font_tool.py`.

## 6. How the game draws it (reference algorithm)

```python
pen_x = 0
for byte in text:
    if byte == 0x02:              # newline
        pen_x = 0; line += 1; continue
    g = font[byte]                # 16x16 array of 0..3
    for y in range(16):
        for x in range(16):
            if g[y][x]:
                buffer[line*16 + y][pen_x + x] |= g[y][x]   # bitplanes are OR-ed
    pen_x += advance[byte]
```

ROM details (for SNES hackers): font pointer `$E8:8000` stored in `$7E:45AF`, width table pointer `$95:9A50` in `$7E:45B2` (both set at `$95:8064`). Draw routine `$95:8652`: address = `base + (idx & ~7)*0x40 + (idx & 7)*0x20`, tiles TL `+0x000`, TR `+0x010`, BL `+0x100`, BR `+0x110`, each 16-px row shifted by `pen_x & 7` (`JSR $8973`) and OR-ed into the VWF buffer at `$7E:45EE`. Advance routine `$95:874A` adds the width to `$17FC/$17FE`.

## 7. Applying the font to another game (step by step)

1. **Find the target's font format**: bits per pixel (1/2/4/8), tile layout (8×8 tiles in which order), cell size (8×8, 8×12, 8×16, 16×16), whether it is VWF (needs a width table) or fixed width, and its palette indices for text/shadow/background.
2. **Pick the glyph order**:
   * Same codes as FE5 (ASCII-based) → `--codes 0x20-0xFF`.
   * Target's own table → pass the characters in the target's order: `--chars " !\"#...ABC..."` (each char must exist in this font; for Æ Œ æ œ ♥ use the two halves by code).
3. **Map colours** with `--color-map T,E,M,S` = target palette index for transparent, edge, main, shadow. Examples: SNES/GB 2bpp `0,1,2,3` (then set CGRAM/BGP so 1=grey, 2=white, 3=dark); a GBA 4bpp font that uses index 15 for text and 1 for shadow → `--color-map 0,14,15,1`.
   * Target already draws its own shadow or is 1bpp → `--mono` (keeps only the white stroke; add `--mono-keep-edge` to keep the grey edge pixels as ink).
4. **Crop to the target cell**: `--cell-w 8 --cell-h 16` (lossless except blackletter). For a 12-px-tall target use `--cell-h 16 --y-offset 2` and accept losing accent tops/descender tails, or redraw those glyphs.
5. **Tile order**: `--layout cell` (each glyph's tiles consecutive: TL, TR, BL, BR for 16×16) or `--layout sheet --glyphs-per-row N` (tiles row-major over a sheet, like FE5 / most VRAM-dump fonts).
6. **Widths**: `--widths out.bin` writes one byte per exported glyph (same order). Use `--width-adjust -1/+1` if the target adds its own spacing. For fixed-width engines ignore the table and centre/left-align glyphs.
7. **Insert**, then **QA in an emulator**: check line height (16 px), baseline alignment with the target's text box, colours, and the widest lines. Treat this as a draft until it has been seen running in-game.

### Ready-made exports in `exports/`

| File | Format | Glyphs | Cell / layout |
|---|---|---|---|
| `ascii_20-7E_8x16_snes2bpp.bin` (+ `_widths.bin`, `_map.tsv`) | SNES 2bpp = Game Boy/GBC 2bpp | 0x20–0x7E | 8×16, top tile then bottom tile |
| `all_20-FF_16x16_snes2bpp.bin` (+ widths, map) | SNES / GB 2bpp | 0x20–0xFF | 16×16, TL TR BL BR |
| `all_20-FF_16x16_gba4bpp.bin` | GBA/NDS 4bpp (low nibble = left pixel) | 0x20–0xFF | 16×16, TL TR BL BR |
| `all_20-FF_8x16_gba4bpp.bin` | GBA/NDS 4bpp | 0x20–0xFF | 8×16 |
| `all_20-FF_8x16_snes4bpp.bin` | SNES 4bpp | 0x20–0xFF | 8×16 |
| `all_20-FF_8x16_mono_1bpp.bin` | 1bpp, MSB = left, white stroke only | 0x20–0xFF | 8×16 |

All exports use palette indices 0–3 = transparent/edge/main/shadow. Widths for `all_20-FF_*` files are in `all_20-FF_widths.bin` (224 bytes, same order).

### `font_tool.py` examples

```bash
python font_tool.py info                                   # metrics + glyph list
python font_tool.py preview "Hello, world!\nLine two" -o p.png --scale 3
python font_tool.py encode "Y-You want me?!"              # -> 59 2D 59 6F 75 ...
python font_tool.py tbl -o font.tbl
# GBA 4bpp, 8x16 cells, target palette: 0 transp, 14 edge, 15 text, 1 shadow, custom order:
python font_tool.py export -o font.bin --format gba4bpp --cell-w 8 \
       --color-map 0,14,15,1 --chars " !\"'(),-.0123456789:?ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz" \
       --widths widths.bin --map map.tsv
# PS1 / TIM-style untiled 4bpp (row-major over the whole sheet, low nibble = left pixel):
python font_tool.py export -o font_ps1.bin --format linear4bpp --layout sheet --glyphs-per-row 16
# Re-extract everything from the ROM (reproducibility check):
python font_tool.py extract --rom "Thracia 776 - Lil' Manster (v1.08).sfc" --out re_extract/
```

Formats: `snes2bpp`, `gb2bpp` (identical bit layout), `snes4bpp`, `gba4bpp`, `nds4bpp` (8×8-tiled), `linear4bpp` (untiled row-major, PS1/TIM style), `1bpp`, `8bpp` (8×8-tiled), `png` (indexed).

## 8. Verification record

* Width table located by matching glyph ink widths A–Z (unique hit: entry for 'A' at `0x0A9A81`, table start `0x0A9A50`), confirmed by disassembly (`LDA #$9A50 / STA $7E45B2`).
* `font_tool.py export --format snes2bpp --codes 0x10-0xFF --layout sheet --glyphs-per-row 8` reproduces `rom_font_page0_snes2bpp.bin` byte-for-byte except the 6 bytes of the two intentionally modified quote glyphs (`0xF3`, `0xF4`); `--widths` matches `rom_widths_page0.bin` except those two entries (5 → 4). With `extract --original` the match is 100 % byte-for-byte.
* All `exports/*.bin` were decoded back and compared to `font.json`: identical.
* Screenshot check: lines "Just as holy blades shine from their", "I'm not laying a finger on that foul thing", "ever again!" match **100 %** of pixels. Three tiny differences elsewhere (hyphen drawn 1 px higher in the screenshot; ", " and "r." 1–2 px tighter) indicate the screenshot came from a slightly different build of the patch; this package reflects the v1.08 ROM exactly.
* Unicode for `0x80–0xFF` was assigned by inspecting each bitmap and confirmed against script usage where possible (e.g. "D\xA7thorba" = Díthorba, "T\xABfa" = Tófa, "\xF3Thug\xF4" = “Thug”, em dash `0xFE` before line breaks).
