# Rebuild v0.24-glossary-humanQA

Use Windows and Python 3.11+ (tested with Python 3.13). Clone the repository or extract the source archive into a writable directory. Create a `rom` directory and place your own verified, headerless 2 MiB Japanese Rev 1 dump at the following path.

`rom/Sword World SFC 2 - Inishie no Kyojin Densetsu (Japan) (Rev 1).sfc`

CRC32: `CB148365`; SHA-1: `a90412a32828fdf02968bf7b1f2efd57453ef031`.

From the project folder:

```powershell
python -X utf8 tools/release.py
```

On the first run, the script downloads pinned Asar 1.91 and Floating IPS v198 archives from their official GitHub releases, verifies SHA-256, and unpacks them under `tools/runtime/`. See `tools/setup_runtime.py` for the archive URLs and hashes. The repository includes generated font assets, so the normal build needs only the Python standard library.

The command checks translation BLOCKs, reconstructs all catalog source bytes, assembles the English ROM, independently decodes its text, verifies owned write ranges and SNES checksum, replays BPS with two implementations, rejects a modified input ROM, and repeats the build/patch creation to compare bytes. Output basename stays `SwordWorld2-English.sfc`; version is in the patch filename.

After updating runtime evidence and the report for the exact rebuilt SHA-1, run `python -X utf8 tools/package_handoff.py` to package. It invokes Lean handoff, adds the generated font binaries and complete rebuild dependencies, extracts that ZIP into a new local folder, supplies only the clean ROM, downloads the pinned tools from scratch and repeats the release command. The final ZIP includes the independent extracted-package result and SHA-256 for every member. The local extraction test folder can contain ROMs; it is never included in the ZIP.

Safe source extraction without overwriting translations:

```powershell
python -X utf8 tools/extract.py
```

This verifies/re-extracts the retained catalog. It does not claim discovery of all uncataloged computed callers or graphics. Initial catalog exporters and one-shot audit scripts are historical tools: do not run them over the delivered master. Use `tools/lean.py apply` for subsequent edits.

To regenerate FE assets from the supplied `font.json`, install Pillow and run `python -X utf8 tools/font_fe.py`, then run the release command. `tests/test_font_assets.py` checks the two retained FE layers and advances against the supplied font source.

For emulator probes, install Mesen 2.2.1 beside tools/runtime/Mesen.exe with its DLLs. Run probes sequentially; settings and save paths are shared. Every checkpoint must match the ROM SHA-1. Use a fresh prefix for each run; never overwrite a completed route.

Historical v19 runtime uses private copies of the session save for the main prefix and the v17 save for native Enchant/Holy Weapon navigation. Fresh boot on the exact release hash is required. No ROM, SRAM, state or memory dump is included in the ZIP. Binary rebuilding needs no runtime fixtures.

Run sequentially with unused prefixes: `analysis/run_v19_boot.py <main> field`, `analysis/run_v19_controls.py <main> temple holywater petrify command target`, `analysis/run_v19_battle.py <main>`, `analysis/run_v19_nativecombat.py <main>`, `analysis/run_v19_nativewalk.py <main>`, `analysis/run_v19_hudpersistence.py <main>`, `analysis/run_v19_details.py <main>`, `analysis/run_v19_enhance.py <spell>`, `analysis/run_v18_history_stress.py <main> historystress`, `analysis/run_v18_save_compat.py <main> savefixture reload64`. Paths to private save copies in the drivers must be supplied separately. Do not use historical savestates on a different ROM.

The v19 report differentiates native controller navigation from CPU-entry fixtures. Inspect screenshots and verify that each requested screen was actually reached before recording a visual review. Metrics alone do not establish success.

The v22 menu regression can start with blank SRAM. Run `python -X utf8 analysis/run_v22_menus.py local_new build/SwordWorld2-English.sfc new` with Mesen installed and an unused tag. The solo and party routes use the documented private SRAM fixtures. The package includes the release report, screen captures and visibility measurements. Binary rebuilding does not require Mesen or saved games.
