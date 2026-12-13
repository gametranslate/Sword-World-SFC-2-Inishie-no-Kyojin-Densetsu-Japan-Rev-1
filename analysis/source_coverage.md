# Source coverage — v0.17 human QA

Catalog: 5,881 retained rows; 5,864 active sources and 17 quarantined scan false positives. All cataloged source bytes reconstruct the clean ROM exactly. Independent built-ROM readback compares 5,881 rows with zero mismatches/missing. These are reconstruction and catalog proofs, not exhaustive source discovery.

| Source | Evidence | Remaining scope |
|---|---|---|
| Main dialogue/choices | 1,024 group pointers, 442 groups, 4,285 unique entrypoints, 22,327 aliases; all known aliases resolve | Event paths and all runtime voice combinations |
| Glyph data | 1,129 known table pointers resolve; explicit bounded extraction | Every dynamic caller and insertion buffer |
| Inline SJIS/direct glyph UI | Initial scan, traces, 55 direct records in `data/direct_sources.json` | Unobserved/computed callers |
| Immediate pointers | 695 exact opcode-pattern matches inventoried; 44 overlaps retained | Patterns are not exhaustive code disassembly |
| Mid-record entries | U03AF84 independently mapped; Chest/Mirror Imitator remain separate targets | Battle display of overlapping names |
| Name grid/save | Original five-character field; FE codes saved; fresh-process lowercase name reload and one Japanese save observed | All characters and all old saves |
| Extended glyph slots | 1023–1052 have no cataloged source glyph references | Uncataloged dynamic uses |
| Graphics | Observed Latin title/publisher logo; Japanese copyright marks retained | Ending, credits, map tile text and asset offsets incomplete |

`audit/source_inventory.json` preserves table/pointer findings. `audit/runtime_unmapped.json` records six unowned printable positions from the earlier numericfix trace, each a blank byte 20; it does not cover unexecuted paths. `analysis/source_graphics_inventory.json` is an observed-assets inventory only. Placeholder reachability remains SOURCE-003 in `bugs.tsv`.
