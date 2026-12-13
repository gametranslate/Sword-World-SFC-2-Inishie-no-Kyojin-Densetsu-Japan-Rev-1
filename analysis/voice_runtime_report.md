# Four-voice isolated runtime probe — 2026-11-09

Test-only ROM: `voice_probe_fixed/SwordWorld2-English.sfc`, SHA-1
`f3fba7289e279dacba434f3238cef3a1664a2aff`, CRC32 `0766D3DA`.

Mesen was run sequentially for 2,200 frames per voice. The injected menu
record U01159F contains four selectable headings, each followed by an
internal newline and `Hello, world!`. Forced voice values 1, 2, 4 and 8
produced ONE, TWO, THREE and FOUR respectively, with only one heading and
one greeting visible. All four frame-2200 screenshots were inspected.

- PASS: isolated selection, skipping inactive branch newlines, FE spacing.
- Evidence: `voice_{1,2,4,8}_verified/02200.png`, reader/FE traces and RAM dumps.
- NOT_RUN in this probe: dynamic name insertion, long scrolling dialogue,
  save/load, battle, shop and full playthrough.
- Emulator logs include uninitialized-memory diagnostics; process exit 0
  alone is not treated as correctness evidence.

The subsequent spacing-fixed build readback has zero missing/mismatching
rows (5,825 records). Lean's readback comparator was corrected to resolve
the documented `=` keep marker to source text, including empty entries.
