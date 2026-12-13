# Sword World SFC 2 – Inishie no Kyojin Densetsu

English fan translation **v0.24** for the Japanese Rev 1 Super Famicom game. The working English subtitle is *Legend of the Ancient Giant*. This repository contains the BPS patch, Japanese and English text, terminology, font assets, 65816 assembly, build tools and tests.

[Apply the patch](#apply-the-patch) · [Build from source](#build-from-source) · [Translate into another language](#translate-into-another-language) · [Hướng dẫn tiếng Việt](README_VI.md)

## Apply the patch

Use your own **headerless Japanese Rev 1** dump. Start from the Japanese original each time you update. Back up your in-game save (`.srm`) first.

| File | Bytes | CRC32 | SHA-1 |
| --- | ---: | --- | --- |
| Japanese Rev 1 | 2,097,152 | `CB148365` | `a90412a32828fdf02968bf7b1f2efd57453ef031` |
| English v0.24 | 4,194,304 | `492785BD` | `ff2c46f4d33d758890e8a43a387ab476b08de5b3` |

1. Open the [v0.24 BPS file](patches/SwordWorld2-English-v0.24-glossary-humanQA.bps) and select **Download raw file**.
2. Open the [Game Translate patcher](https://gametranslate.us/tools/rom-patcher/) or Floating IPS. Select the original Japanese `.sfc` as the source and the downloaded `.bps` as the patch.
3. Apply the patch and save the result as `SwordWorld2-English.sfc` in a separate location. Open it in your SNES emulator.
4. When updating, keep the filename your emulator associates with your save. Restart the emulator and load from the in-game menu. Save states can depend on the exact build.

If the patcher rejects the file, check the source size and SHA-1 above. A file of 2,097,664 bytes may have a 512-byte copier header. Verify the format before removing a header from a working copy.

### Offline patching with Python

Download the repository using **Code → Download ZIP** and extract it, or clone it with Git. In PowerShell, open the repository root. Replace the example input path with the path to your Japanese dump.

```powershell
python -X utf8 tools/apply_bps.py patches/SwordWorld2-English-v0.24-glossary-humanQA.bps "C:\Games\SwordWorld2-JP.sfc" SwordWorld2-English.sfc
```

The patcher checks the source, patch and output CRCs. A successful run prints `492785BD`. You can play this file immediately.

## Build from source

Use Windows, Python 3.11 or newer and a writable checkout. The first build downloads Asar 1.91 and Floating IPS v198 and checks the archive hashes in [setup_runtime.py](tools/setup_runtime.py). The generated font data is included.

Run these commands from the repository root. Adjust `C:\Games\SwordWorld2-JP.sfc` to your own file.

```powershell
$sourceRom = "C:\Games\SwordWorld2-JP.sfc"
Get-FileHash -Algorithm SHA1 -LiteralPath $sourceRom
New-Item -ItemType Directory -Force -Path rom | Out-Null
Copy-Item -LiteralPath $sourceRom -Destination "rom\Sword World SFC 2 - Inishie no Kyojin Densetsu (Japan) (Rev 1).sfc"
python -X utf8 tools/release.py
```

The build verifies the Japanese source, checks the catalog and layout, assembles the game, reads the text back and tests patch application with two independent implementations. It repeats the build to check reproducibility.

| Output | Purpose |
| --- | --- |
| `build/SwordWorld2-English.sfc` | Local emulator image |
| `build/SwordWorld2-English-v0.24-glossary-humanQA.bps` | New patch against the original Japanese dump |
| `build/readback.tsv` and `build/readback_issues.tsv` | Decoded output and discrepancies |
| `build/binary_validation.json` | Hashes and validation results |

For a clean English checkout, compare the built ROM with the table above. The BPS SHA-1 is `12808f5b391b0aa63babdfe142ad73adb60fff2b`. See [build notes](docs/REBUILD.md) for extraction and emulator probes.

## Translate into another language

Fork the repository, clone your fork and reproduce the English build first. The existing English text serves as a fallback while you translate a scene at a time. Keep the Japanese column as your source of meaning. The catalog and glossary contain story spoilers.

| Resource | How to use it |
| --- | --- |
| [Bilingual script](data/master.tsv) | Use `id` to identify a string, `scene` and `speaker` for context, `jp` for the original and `en` for the current translation. The tools use `en` as the target field for every language. |
| [Working glossary](data/glossary.tsv) | Adapt the `en` column for your language. Keep `jp` as the lookup key. Use `note` to document short forms and naming decisions. |
| [Reference workbook](glossary/Sword-World-SFC2-Glossary-v0.24.xlsx) | Compare the v0.24 name changes, contributor terms and additional game terms by record ID. The build reads the TSV files. |
| [Translation brief](GAME_BRIEF.md) and [decisions](DECISIONS.md) | Check character voices, relationships, spelling choices and interface conventions. |
| [Project settings](data/project.json) and [layout logic](adapter/layout.py) | Check pixel widths, line limits and the four player voices. |

### Try one translated line

The English catalog is complete, so `lean.py next` has no pending rows. Use `lean.py apply` for changes. The [Spanish example](examples/es.tsv) changes one menu description, `G01309E`, from `Shown by the "!" icon.` to `Se indica con el icono "!".`

```powershell
git switch -c translation-es
python -X utf8 tools/lean.py apply examples/es.tsv --tag es
python -X utf8 tools/lean.py check --all
git diff -- data/master.tsv
python -X utf8 tools/release.py
Select-String -Path build/readback.tsv -Pattern "^G01309E\s"
```

The last command should show the Spanish line decoded from your build. The ROM and patch hashes will change. The tools still use the English output filenames. Give your localized patch a distinct language and version when you share it.

### Continue with a scene

1. Copy `examples/es.tsv` to a new UTF-8 TSV file, such as `audit/chapter01.tsv`. Use literal tabs between columns and one physical line per record. Preserve spaces, quotation marks and leading zeros.
2. For each entry, copy `id` and the exact current `en` value into `id` and `en_old`. Put your translation in `en_new` and a short explanation in `reason`. Use the same file for multiple IDs. Preserve the rationale for any reviewed token or duplicate-text exceptions in the original notes.
3. Apply your file, inspect the counts, then check the whole catalog. A stale `en_old` skips that ID while other rows can apply. Review the current text and update your change file before retrying. Check `audit/issues_all.tsv` for flagged rows. Resolve every `BLOCK` and review warnings in context.
4. Read the dialogue in scene order and check choices, names and pronouns. Rebuild, inspect the decoded text and play through the edited scenes.

```powershell
python -X utf8 tools/lean.py apply audit/chapter01.tsv --tag es
python -X utf8 tools/lean.py check --all
python -X utf8 tools/lean.py status
python -X utf8 tools/lean.py scenes --kind dialogue
python -X utf8 tools/release.py
```

For a fresh source comparison, `python -X utf8 tools/extract.py` writes `build/extracted_source.tsv` while preserving your translations. The historical import, migration and QA scripts in `tools/` and `analysis/` can depend on earlier versions or private test fixtures. Use the commands above for normal editing and builds.

### Text controls and fonts

- Keep `[n]` for line breaks and `[wait]` for pauses. Preserve the existing `[cXX:...]` arguments, `[gXX]` glyphs and `[icon:...]` tokens. Check the [codec](adapter/codec.py) before introducing a new control.
- `[c15]` through `[c18]` select the four player voices. Adjacent selectors can share a line. `[c14]` resumes shared text. Test all four readings, including punctuation and line breaks.
- The current text encoder accepts **printable ASCII** (`U+0020` through `U+007E`) plus supported controls. UTF-8 stores the script on disk. Accented letters and other writing systems require additional game glyphs and encoding support.
- To extend the font, coordinate the encoder and decoder in [codec.py](adapter/codec.py), the [font exporter](tools/font_fe.py), the [runtime renderer](adapter/font_runtime.asm) and the [width table](data/font_widths.json). Review name entry, compact menus and fixed tiles such as Yes/No. The exporter uses Pillow and can regenerate assets with `python -X utf8 tools/font_fe.py`. Its current tables have 128 slots. Adding glyphs beyond that range also requires changes to table sizes, indexing and ROM allocation.
- Some tests check English labels and fixed widths. Adapt their expected text alongside the translations, preserving the layout and control checks. Test long names, three-digit HP/MP, shop prices and a full party in battle.

## Verification and credits

The v0.24 catalog has 5,881 entries. The English build passed readback and patch replay. Emulator checks covered a save load, Skills help and terminology in message history. A full campaign and complete coverage of text embedded in graphics remain unverified. See the [v0.24 report](reports/REPORT_v0.24-glossary-humanQA.md), [known issues](KNOWN_ISSUES.md) and [human QA checklist](reports/HUMAN_QA.md).

Share your BPS patch, source changes and terminology. Keep ROMs, emulator states and personal saves local. The original game is by T&E Soft and Group SNE. Font artwork comes from the Lil' Manster translation team. See [credits and tool provenance](CREDITS.md).
