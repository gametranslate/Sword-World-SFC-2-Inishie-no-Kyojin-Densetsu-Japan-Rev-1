# Sword World SFC 2 — current engineering notes

This document supersedes the prototype/B0003 progress notes. Current catalog: 5,873 rows, translation and one dialogue voice pass complete. Current v0.4 human-QA ROM CRC32 303FF91C, SHA-1 629831672b297b27b37444e20dd020ed944f9e34; exact build evidence is in `build/binary_validation.json`. Historical allocation details below describe the initial renderer; `build/allocation.json` and `build/creation_changes.json` describe the current build.

## Storage and engine

- Immutable clean dump: Japan Rev 1, headerless Fast LoROM, 2 MiB, SHA-1 a90412a32828fdf02968bf7b1f2efd57453ef031. Output is 4 MiB, header map mode 30, ROM-size byte 0C, SRAM-size byte 04, recalculated checksum/complement.
- LoROM conversion: file = ((cpu & 7F0000) >> 1) | (cpu & 7FFF). Resolver $81:D80E uses 1,024 group pointers at $90:8000; 442 groups, 22,327 aliases. Reader $82:E058 uses $A1/$A3. Glyph lookup at $82:ED3D; source encoding mixes glyph codes and SJIS controlled by $05C6.
- Terminator 0F, newline 04, wait 0D. Selectors 15/16/17/18 represent four voice masks; 14 resets selection. They are voice variants, not event branches. Controls 19 00 / 19 01 insert names. `[p]` is unsupported.
- Relocation directory: file 208000; tables start 208200; text pool 220000..2D7741 (exclusive). 5,462 mapped records including fixed name grid, 5,461 redirects. Every cataloged suffix/overlap retains its own mapping.
- Reader redirects preserve original control flow. `adapter/readback.py` traverses the built directory and decodes ROM bytes independently of allocation metadata/master encoding. Excluded records are reported as retained source, not translated executable text.

## FE renderer

- FE source palette 2 (white) and 3 (black shadow); source palette 1 (gray edging) discarded. Original advances retained; Hello advances 19 px. Large glyphs preserve artwork; compact UI area-reduces to eight pixels. Static tests inspect all 95 ASCII glyphs, fixed-digit palette bits and the fixed UI composites.
- Compact cache: $12D–$1E8 except $12E and $136, 186 tiles. Fixed FE numeric tiles: $121–$12C; $120 and $1ED–$1FF reserved. Fixed numeric blitters retain eight-pixel cells for columns. Do not apply Japanese 12-pixel stride to English text.
- Native tilemap literals bypass the reader: slash $12E and currency G $136 stay protected; $1E9–$1EC contain proportional FE Yes/No composites. Init at $C0:DA00 seeds these six cache slots, native font reload restores them, and the shared $88:BECA dialog draw/dim sites reference fixed composites without changing the branch/cursor logic.
- Cache ownership scans the visible and offscreen text pages at $7E:4000–4FFF. Shop rows are built at tilemap offset $0800 before being copied into the visible page; scanning only the first 28 rows allowed all offscreen characters to reuse one tile. External row positioning is also detected via expected cursor words $70:200A/$70:200C, preserving ordinary same-row proportional fragments.
- Scratch SRAM $70:2000, overflow flag $70:2008; original 8 KiB save region retained, header expands SRAM to 16 KiB. Font restore hook $82:DFBA → $C0:D200; fixed-digit upload at $C0:D300.
- Voice skip hook $82:FA76 → $C0:D100 handles newlines in inactive relocated voice branches. Four isolated voice probes used a historical test ROM; current candidate has static four-voice checks, not a full four-voice playthrough.
- Save writer hook $87:A02E → $C0:D400 stores at most ten FE bytes plus one-byte 0F inside $0664–$066E. Character data begins $066F. Native small kana hook $82:F6EE → $C0:D600 caches bitmap copies, preserving the reader/diacritic handling.
- HUD return $80:9140 → $C0:D800 explicitly uploads pending compact pixels. New-character field entry can draw the HUD without following the regular text-flush path; SRAM held correct pixels while VRAM still showed prior stats. The hook preserves return registers/status and the original save layout.

## Verification boundaries

Readback and catalog round-trip are clean. Changed bytes are inside declared owned ranges; this does not prove every runtime buffer/caller safe. Staging begins $7F:1F02; exhaustive ownership and capacity are unproven. Historical v0.4 had 19 same-hash runtime runs, including fresh-process SRAM reload, private-save Copy/Erase comparisons and synthetic HUD stress; all have zero compact-cache overflow. Probe RAM instrumentation/checkpoints are test aids, never shipped in the patch.

See `reports/REPORT_v0.4-charcreate-humanQA.md`, `reports/creation_v04_assertions.json`, `KNOWN_ISSUES.md` and `docs/REBUILD.md` for current coverage, limitations and repeatable commands. Initial catalog exporters and one-shot audit migrations must not be rerun over the approved master; use the safe `tools/extract.py` verification or named Lean audit/apply files.

## v0.4 character-creation corrections

- Native bevel tiles are retained, with no custom border overlay. Record header width21/height6; rows y7/14/21, height7. HUD x22/width9 uses height 4*members+2, snapshot origins 0/9/18, each 9x26 tiles; initialization covers27x26. The maximum tested allocation is $23DC, within $7EE000..$7EFFFF.
- $829DAB queues record-window work in $70201C. The normal VBlank return at $82E5F1 calls $FE9100, which commits the relocated native HDMA builder at $FE9200. This supersedes the v0.3 mid-frame HDMA-disable workaround. Passive probes check start/end scanlines; early commits finish during forced blank. Two120-frame comparisons permit only native cursor blinking.
- $82A05D calls $FE9A00 to clear stale record cursors before native frames redraw after Register. Both top-right $2103 and right-edge $2105 tiles are asserted after return.
- $8297A8 calls $FE9800 for a native Erase confirmation frame with full-height FE Yes/No and two-tile cursors. Native Yes/No/B behavior is preserved and tested against isolated SRAM copies.
- $87961F calls $FE8100: Start selects END index $75; A retains native empty-name validation. Name display/navigation use matching columns (2,5,8,11,14,16,19,22,25,27), with glyphs one tile to the right of the cursor.
- Manual uses eight6x4 native cells at x2/8, y7/11/15/19, with labels and values inside. Background/Money have separate rows; the Elf skip-Background alias remains valid. Native dice graphics retain their independent palette.
- $82F925 calls $FE9500 for measured FE numeric fields: format bit$20 right-aligns, bit$10 centers, low nibble gives eight-pixel field units. Digit4 advances8 pixels, the other digits7. Padding scratch $70201E resets after the field. Stat names are written in full; Skill text uses a separate allocation at $2340 so it cannot overwrite Background.
- Critical inline number control: source-byte count $87B384 remains2; only format $87B385 changes from$02 to$25. An earlier candidate incorrectly changed the count and overwrote mirrored cursor pointer $44 from$B6FA to$B600. `tests/test_numeric_controls.py` validates all99 inserted number controls and both inline creation fields; passive runtime observers check source bounds, measured alignment and cursor-table integrity. Skills indices0/1/2 and job Help entry/return were observed on the shipped SHA-1.
- Candidate6 (CRC2B45044A) is superseded. Only candidate7 (CRC303FF91C) evidence is listed in the current runtime manifest; historical probes are not promoted as current results.

## Header alignment v0.5

- Sixteen audited header/prompt strings: x3 for opening/name/gender/race/mode/Skills; x4 deity/song; x7 Register (name column); x9 record headings/prompts (names/Empty). Cursor positions are unchanged. Help/results retain x2.
- Manual diagram call $87A170 redirects to $FE9B00: select/reset header, position x3/y2, invoke source $87AE82. Manual results invoke the same source at x2/y2.
- Copy destination and occupied/empty-slot warnings clear native interior x2/y2, width19/height4, tile $0120 (palette-composed $2120) before positioning x9/y2. This prevents stale second-line pixels when the header allocation is reused. All four record titles also clear the full interior when returning from a prompt; a pixel comparison checks Copy before/after cancel. No custom frame artwork is added.
- Current v0.5 regression evidence and limits are listed in reports/REPORT_v0.5-header-humanQA.md. Earlier v0.4 runtime claims above remain historical.

## v0.6 creation geometry and cursor repair

- Record frames: x1 width22; header y1 height6; rows y7/13/19 height6. Last row ends at y200, leaving24px. HUD x23 width8, snapshot columns0/8/16, 8x26 each. HP and MP start at columns24 and27: explicit origins avoid writing the right bevel tile. Native artwork/palette and queued VBlank HDMA remain.
- HDMA row counts are56/48/48/48/24; portrait Y64/112/160; party stride48. Native full-header clearing now uses width20. Create/Erase/Copy titles x3/y3 align to the record cursor; Begin and slot prompts retain x9. Confirmation height6 places Yes/No at y+1/y+3.
- Manual cells x2/7, y7/11/15/19, width5 height4; letters x3/8 and values x4/9. Four rows are required: a three-row candidate let the two-row FE tilemap replace the bottom bevel. That candidate was rejected after user feedback. Full FE font is unchanged. Stats plus Background/Money occupy rows7/9/11/13/15/17/19/21; 16px horizontal separation.
- Dice artwork is copied from original$968B40 with three blank background rows, split into top/bottom tile groups at$1F0..$1FD; upload asset$FEA100. Creation-only write hooks$FE9D40/$FE9D80 update both rows at the result origin; RNG and native input flow remain. $FE9C40 restores Create cursor before the original post-roll wait.
- Skill decrement table$87BA22 moves from column10 to9, separated from the level at10. Arrows$1FE/$1FF and selected cursor$10C/$10D use original artwork shifted up one empty row, matching FE white rows3..11. $FE9F00 uploads before native cursor flush. Source count$87B384 remains2; only its format byte at$87B385 is$25.
- Current proofs and reviewed images are generated by `tools/finalize_creation_v06.py`; prior candidates are not current-build evidence.


## v0.6 final evidence (supersedes candidate geometry above)

Final ROM CRC 8EBA884F / SHA1 0cb0d82cd214d092fc87d384e7387d18ed305f46.
The user corrected LEFT height: header x1/y1/w21/h5, slots y6/13/20
with w21/h7. Both left and six-member HUD end at y216, leaving8px.
HUD x22/y1/w9; three 9x26 snapshots at offscreen x0/9/18. HDMA counts
48/56/56/56/8 retain VBlank commits. Portrait Y60/116/172; sprite base82,
stride56. Modal x22/w9/h7, Yes/No at y+1/y+3. Cursor column23.
Header native clear x2/y2/w19/h3; single-line slot prompts at x3/y3.
Do not restore the old two-line prompts in this shorter header.

HP/MP form one string with a scoped two-pixel group gap. All original glyph
advances/white/shadow are retained; 10,000 pairs0..99 fit within56px (max55).
Candidate5 placed MP at a tile column that overwrote the bevel; candidate6
accidentally retained a newline between fields. Neither was delivered.
The final test-only wide fixture uses name44444 and HP44/MP44; both wide and
99 fixtures retain all six HUD sides/bottom and left-slot native bevel tiles.
Three allocation endpoints remain8905/9041/9177, below0x23E0.

Manual remains5x4 native cells (x2/7,y7/11/15/19); label x3/8 and values x4/9.
All32 bevel strips match boot over196 rolling/ready images. Two90-frame
ready sequences differ only at Create cursor bbox(112,196,119,206).
Skills show nonzero levels intact through positive/negative adjustment.
Two120-frame record sequences differ only at native cursor bboxes.
Actual Copy/Erase mutations and fresh save/reload pass on isolated saves.
See reports/creation_v06_assertions.json and runtime_validation.json.

## v0.7 field HUD / menu revision

`adapter/field_ui.py` verifies every original byte/operand before applying changes.
`field_runtime.asm` is included by the normal build. Dice initialization at
$FEA300 copies $7E70E9 (native background) into $7E7111; CGRAM entries1/21
are equal during active rolling. No replacement dice artwork is used.

$8090C3 redirects to $FEB000: HUD x21/y1/w10, h=max(8,4*members+2),
name x23/y2 and HP/MP y4, two-pixel group gap, full original FE advances.
Actor cursor moves to x22. Temporary large glyphs start at$2340 and are
copied by $C0DD00 into the 186-tile occupancy-managed compact cache without
scaling. Correct tile decoding uses masks$001F/$03E0; otherwise bottom
halves read unrelated pixels. Temporary allocation is then reusable by Status.

$FEB400/$FEB500 wrap native frame/clear routines: top-left x1/y1/w23
panels become w20; h4 notifications become h8. No-magic h6→h8 is a verified
control operand at$83C3A8 (do not enlarge the unrelated h6 Status header).
Field reveal HDMA closed boundary192→168; open endpoint247 remains.
Record HDMA/VBlank queue and existing 21/9 geometry are unchanged.

Dialogue body origins$81F7C7/$81F7D6 x3→x2. Main-menu cursor columns2/11,
labels3/12; viewport origin$82DC19 also moves so clears cannot erase the HUD.
Status source/destination copy windows, numeric/slash offsets and page arrows
stay inside the narrower native panel. Options clears its offscreen mode strip.
Equipment moves only coordinate operands; numeric opcode/source/length/format
and JSL$83E086 remain intact, guarded by tests/test_field_ui.py.

$FEB600 hides the HUD before native portrait dialogue only for parties of
four or more. Native return rebuilds it; same-hash six-member stress and pixel
comparison verify restoration. Main-menu submenus retaining compact native
text are documented separately from this full-size HUD change.

Current exact-hash evidence: tools/finalize_field_v07.py,
reports/field_v07_assertions.json and reports/runtime_validation.json.
