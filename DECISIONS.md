# Decisions

- 2026-11-09: Clean input is headerless Japan Rev 1, CRC32 CB148365; all builds start from its verified SHA-1.
- 2026-11-09: English subtitle is Legend of the Ancient Giant; names without an authoritative English form use the project glossary.
- 2026-11-09: FE artwork uses original white and black-shadow layers only; gray edging is discarded. Original per-glyph horizontal advances are retained (Hello = 19 px).
- 2026-11-09: Large text retains FE's 16-pixel artwork. Dense native eight-pixel rows use an area-reduced derivative of the same white/shadow layers, pending visual QA.
- 2026-11-09: Keep the native five-character saved-name schema; add Latin input without extending stored names.
- 2026-11-09: Runtime scratch uses added SRAM beyond the original 8 KiB; header advertises 16 KiB. Save/load compatibility must be tested before release.
- 2026-11-09: Preserve source group pointers and redirect documented source entrypoints by bank; retain aliases and separate overlapping entrypoints.
- 2026-11-09: G0207E4 and G0207EE are distinct name-table targets (indices 324/325). The first source lacks a terminator and runs into the second. Translate the first as Chest Imitator and the second as Mirror Imitator; keep exact source bytes in round-trip mode and record the intentional source defect correction.
- 2026-11-09: Do not merge local machine-translation cache as reviewed English; it discards three voice variants and contains known mistranslations.
- 2026-11-09: Native small-mode slider glyphs ED/EE/EF remain raw UI symbols. They are explicitly reserved from the FE cache, with [gXX] tokens in the source corpus.
- 2026-11-09: Add a voice-aware layout adapter and extend inactive-voice skipping only in relocated English streams; this supports natural English line breaks while retaining all four variants.
- 2026-11-09: 精神力 is Spirit as an ability and MP as a spendable resource; 生命力 is Vitality as an ability and HP as a recoverable resource. Compact stat labels use Dex/Agi/Int/Str/Vit/Spr.
- 2026-11-09: シング is Sing in the bard-song list but Thing for the shape-changing magical creature in M00F; do not globally replace this homograph.
- 2026-11-09: Fixed selector-boundary spaces via 36 named audit/apply corrections; wrapping now replaces only original spaces, preserving complete words and attached punctuation. Four isolated voice probes passed in Mesen; no full gameplay claim.
- 2026-11-09: B0004 uses reviewed English clause variants compiled to explicit voice selectors. All functional controls are retained and shared, each rendered voice is compared before/after wrapping, and evidence is saved in audit/B0004_voice_evidence.json. This staging format is not machine translation.
- 2026-11-09: B0004 adds Ramurias, Sero, Coria, bluewhisker, Panna fruit, Regal, Giant-Slaying Sword, Wraith Form, Low Ancient and Sealing Jar to the glossary. Existing canonical Village Elder and Jewel Box are retained.
- 2026-11-09: B0006 adds Palmar Lawrie, Fleeting Dream Inn, Perfect Giant, Falaris, Prisis and Rodoril to the glossary; check these named terms during the single English voice pass.
- 2026-11-09: B0007 adds Rainbow Cape, Linked Stones, Deldenga, Zaza, Namal Chit, Altar of the Pact, Elemia Quality Improvement Committee and Artisans Guild to the glossary.

- 2026-11-09: Release glossary audit unifies Wicked Earth / tainted soil as Tainted Earth; adds Primordial Giant and Rufus. Deldenga is retained only for the false elder, matching his distinct source spelling; no global renaming.

- 2026-11-09: SOURCE-002 adds 47 reviewed direct glyph/SJIS UI records omitted by the first scan; D03B3CF reuses the approved compact stat suffix via a named audit.
- 2026-11-09: FONT-002 reserves native numeric tiles $121-$12C; compact FE cache now uses $12D-$1EC (192 tiles). Fixed numeric blitters keep eight-pixel cells for column alignment, with FE white strokes and black shadow and no gray palette pixels.
- 2026-11-09: Deliver v0.1-humanQA as a local ROM-free candidate. Full playthrough, shop alignment, late-game computed sources and ending/credits are outstanding human QA tasks, not PASS claims.

- 2026-11-09: NAME-001 stores five FE codes plus one-byte terminator in the original 11-byte field; SAVE-001 caches native small kana for imported Japanese saves. Fresh-process lowercase name reload and one early Japanese save were observed.
- 2026-11-09: LIST-001 tracks the expected text cursor in SRAM $70200A/$70200C. External row repositioning finalizes a pending tile; ordinary same-position text/name fragments retain proportional joining.

- 2026-11-09: CACHE-001 expands cache ownership/restore scans to both text pages $7E4000-$7E4FFF. Shop rows are built at offset $0800 before copying; these offscreen references must remain allocated.

- 2026-11-09: HUD-002 uploads pending compact pixels at the HUD builder return $809140, because first field entry after creation can omit the normal text flush. Only display cache is affected; saved character data is unchanged.

- 2026-11-09 STATIC-001: shared Yes/No tilemap literals and shop slash/G bypass the text reader; reserve six FE tiles (186 dynamic cache slots), preserve native choice order/cursor/return flags, compose words with FE advances and no gray edging.

2026-11-10: CREATE-001..004: frames match the 30-tile header; left-column arrows x=2, labels x=3. Name alphabet uses full-height FE and independent allocation; five-character save preserved. Creation dice alone use palette 5, independent of FE palette 7 and dice prompt palette 6.
- 2026-11-10: Theo yêu cầu chủ dự án, mỗi lượt sửa bàn giao thêm ROM đã áp patch sẵn tại SwordWorld2-English.sfc ở gốc dự án, cùng patch BPS; xác minh hash với ROM build và giữ basename ổn định.
- 2026-11-10: INTRO-001 converts scrolling FE planes idempotently (background transparent, white strokes and black shadow), preserving palette values on repeated scroll passes.
- 2026-11-10: CREATE-005 spreads name-key display/navigation/END together; Start invokes native END validation only for a nonempty name. Original five-character/11-byte save schema remains unchanged.
- 2026-11-10: CREATE-006..007 uses full-height FE on reported creation screens, unpadded dynamic skill levels, aligned Help/formula rows and separate registration allocations; native numeric blank padding must not allocate FE glyphs.
- 2026-11-10: CREATE-008 isolates seven native dice tiles $1F0..$1F6 with palette 5; roll digits use $2340 plus slot offset and explicit dirty uploads. Nonhuman Manual Money alias explicitly repositions its heading because its caller skips Background.
- 2026-11-10: CREATE-009 allocates record names at $2212 + slot*5 and HUD at $2241, avoiding the occupied-slot modal. HUD uses three-pixel padding and 24 snapshot columns; portraits move +4 px, sprites -12 px. Temporarily disable window HDMA 5/6 during live-table rebuild to prevent border stripes without blocking input.
- 2026-11-10: QA v0.3 Elf Manual skips the Background roll and reuses slot 8 for Money. Set U03AF84 Money heading to (19,7), above slot-8 dice/result (19,9); verify the native $87AF84 route with race 1. Preserve RNG, race rules and save schema.
- 2026-11-10: v0.4 supersedes CREATE-009's mid-frame HDMA disabling and custom border overlays: native record geometry/snapshots queue the original table builder for VBlank; stale Register cursors are cleared before frame redraw. Candidate7 CRC 303FF91C passed HDMA timing, Copy/Erase save comparisons and two 120-frame flicker checks.
- 2026-11-10: v0.4 supersedes CREATE-005 Start behavior: Start selects native END index $75 even with an empty name; A invokes native validation. Grid/cursor columns stay inside the original bevel; five-character/11-byte save schema is unchanged.
- 2026-11-10: v0.4 uses eight equal native 6x4 Manual cells with interior FE labels and measured centered values; full stat names and explicit measured numeric columns replace abbreviated labels. White strokes/black shadow and FE advances remain unchanged.
- 2026-11-10: v0.4 skill-cost alignment patches FORMAT at $87B385, never source length at $87B384. Changing the latter overran the native four-byte scratch and corrupted cursor pointer $44. Added static source-length validation and runtime numeric/cursor/Help assertions; candidate6 is superseded by candidate7.
- 2026-11-10: v0.4 HUD uses native x22/width9 and 9x26 snapshots at column origins 0/9/18; allocation resets per list and stays within the large bitmap buffer for the tested three-slot/six-member stress. HP/MP above99 and exhaustive gameplay remain unverified.

- 2026-11-10: v0.5 CREATE-017 aligns headers with body text, excluding the cursor/portrait column; record headers follow names/Empty. Long record headings and slot prompts use two lines inside the native frame, with the full four-row header interior cleared on prompt replacement. Manual diagram uses x3; results retain x2. Keep full FE white/shadow artwork and advances.

- 2026-11-10 / v0.6 CREATE-018..020: dùng ba slot native cao 56 px, header 40 px, trái 21 tile và HUD 9 tile, cùng đáy y216; lời nhắc slot một dòng. HP/MP giữ FE đầy đủ, chỉ gap giữa hai nhóm là 2 px. Manual 5x4 tile giữ hai hàng chữ trong lòng ô; mũi tên skill tách khỏi level. Kiểm 16 tuyến/45.600 frame trên CRC 8EBA884F.
- 2026-11-10 / v0.7 FIELD-001..005: Begin đổi sang cột con trỏ theo yêu cầu mới. Field HUD dùng FE đầy đủ trong khung native x21/y1/w10, copy bitmap sang cache có quản lý occupancy; thông báo trái x1/w20 cao tối thiểu 8 tile. Căn body thoại x2, menu chữ x3/x12 và con trỏ x2/x11; sửa cả clear/copy. Xúc xắc lấy màu nền window gốc. Với 4–6 người, portrait dialogue tạm ẩn HUD để tránh cắt chữ, đóng thoại khôi phục HUD. Không đổi font artwork/advance, tên 5 ký tự hay clean/live save.

- 2026-11-10 FIELD-006/007: field HUD one-member frame becomes native 72x48px (x22/y1/w9/h6), name x24 with cursor x23, HP/MP x23; full FE retained. Field NMI keeps HUD visible during movement and sets HDMA pointer before enable; modal and record-screen lifecycles retained. Supersedes v0.7 minimum height 64px.

- 2026-11-11 / v0.9 FIELD-008..014: dùng mũi tên actor gốc và giữ pixel bevel x176 trong HDMA; Status/Equipment/Save dùng FE nguyên cỡ. Equipment chọn đồ giữ icon + yêu cầu và có header theo số dòng; overview dùng cột tên ô x3 và tên đầy đủ x10 (86 tên vừa 88px), không lặp icon/yêu cầu ở overview. Chỉ xóa extent native đã dùng, giữ artwork/palette gốc.

- 2026-11-11 / v0.9 c12: sau upload của riêng Equipment selector, phục hồi tile viền dưới gốc 2107 dưới mũi tên cuộn; thông báo sau trang bị không còn chỗ khuyết. Giữ mũi tên hiển thị, timing và dữ liệu trang bị gốc.
- 2026-11-11 / v0.9 c13: numeric hook dùng JML, cờ âm nằm tại SP+1 lúc vào và SP+$11 sau tám lần lưu 16-bit; sửa độ rộng dấu trừ FE, đối chiếu số render với nguồn WRAM trong observer và chạy lại các tuyến trên đúng ROM cuối.

2026-11-11: v0.10 Status left divider x11, values inset; resistance icons are original shield/head glyphs shared with Help. Help cursor x2, text/description x3, native frame width21; full FE patron names.

- 2026-11-11 / v0.10: Status numeric endpoints x84 (left), x144 (score), x157 (modifier/resistance/XP). Short panel label Bonus D.; Help retains Bonus Dmg. Help arrow x16, option/description x24. FIELD-018 records the existing six-member field bevel clip; it is not part of the Status/Help fixes.

- 2026-11-11 / v0.11 FIELD-019..022: Help chỉ giữ icon resistance trong mô tả, Status giữ icon; Options dùng viền native, chữ x24/con trỏ x16 và FE nguyên cỡ. Tăng tốc bitplane/HUD, chỉ redraw Help khi đổi mục, clear cursor khi chuyển cửa sổ và upload glyph trước tilemap. Giữ font trắng/bóng đen, advance, save schema; số đo độ trễ bằng ảnh tách riêng timing nội bộ. FIELD-018 vẫn mở.

- 2026-11-11 / v0.12 FIELD-023..029: giữ FE trắng/bóng đen, advance ASCII; icon resistance 9px, nhãn đầy đủ, word gap Status 2px tại prerender 82C036. HUD HP/MP phân tách | trong khung cũ và ẩn khi đi field; FIELD-018 superseded, battle chưa kiểm. Help/inn hai cột, Sound thẳng lề. Level Up chỉ dựng trang khi đổi/mua, giữ nguyên native XP/cost logic; c09 chỉ xóa cột con trỏ trong lòng khung bằng tile 2120, không dùng tile trong suốt 0100; timing nội bộ tách khỏi visible latency.

- 2026-11-11 / v0.13 FIELD-030..037: FE currency owns inn/recruit animation only; dialogue width216px with voice-aware audit; HP/MP separator / and map-return HUD hide; Equipment allocations separate and selector-only gutter; Magic renders visible rows for category preview and selected lists. Native border/icon/gameplay logic retained; exact-ROM QA and private save protected. Checkpoints remain silent, never a handoff stop.

- 2026-11-11 / v0.14 FIELD-038/039: dialogue visibility has its own latch, independent of cursor flags; reset at modal/HUD rebuild. Restore native72px HUD with HP 11/MP 7; label spaces adapt and dense digits consume only blank trailing columns, full FE strokes/shadows preserved. No catalog edits; scoped exact-ROM QA; silent checkpoints never stop authorized work.

- 2026-11-11: Chủ dự án hủy chỉ dẫn dừng bị chép vào handoff v0.15. Checkpoint chỉ lưu trạng thái kỹ thuật; tiếp tục sửa và bàn giao ROM/BPS/ZIP, không yêu cầu continue.

- 2026-11-11 / v0.15 FIELD-040..044: textbox x8..248; HUD72px retained; publish complete field panels, suppress HUD throughout sleep, preserve Formation while rendering, next-free cache hint, plain tilemap transfer never repaints stale arrows. Exact-build18 routes/37500 frames; source/save protected. Checkpoints are recovery data only; no handoff-induced pause.

- 2026-11-12 / v0.16 FIELD-045..049: four-member world panel matches HUD; Guild FE quantity/currency/range and modal ownership; stable Equip list cache. Four original party members; six-member historical fixtures are synthetic only. Exact-SHA evidence, isolated Save/reload and economy/Formation assertions. HUD72px and HP 11/MP 7 retained; no silent checkpoint stops.

- 2026-11-12 v0.17: preserve full FE white/black font and 72px HUD; center native horizontal arrows four pixels higher using two pinned cache tiles. Give Enchant, Strength, crystal and sale quantities isolated full-height allocations; update only changed values to preserve controller edges.
- 2026-11-12 v0.17: add computed Arrow/Bolt/instrument descriptions and item units through audit TSV; mana crystal quantities consistently use MP. Source discovery remains incomplete (SOURCE-003); static M004 shop price alignment stays open (ALIGN-001).

- 2026-11-12: 盗賊の知恵 → Thief's Wisdom; căn mô tả Magic theo icon x3; giữ hiệu ứng cuộn Begin Adventure, giới hạn x176 theo HUD mới.
- 2026-11-12 v0.18: History keeps 30 records, expanded from 128 to 1024 bytes each at $71:0000..77FF. Text staging moves to $70:4000..7FFF; original game saves $70:0000..1FFF and FE scratch $70:2000..3FFF stay disjoint. Header requests 64 KiB SRAM; existing smaller normal saves are tested by fresh load and save/reload, never by overwriting the live file.
- 2026-11-12 v0.18: dialogue c0A uses destination/size/source order; preserve full source x2, shift choices to x3, and clear x2 for every choice row. Background remains native race/upbringing-only (Human and Human-raised Half-Elf), independent of sex; fresh 12-branch tests document the behavior.
2026-11-12 v19: theo playtest, Begin Adventure cuộn toàn bộ UI (cả slot đang chọn và HUD); battle attack ghép actor + attacked + target thành câu đầy đủ, giữ riêng thông báo kết quả do game tính.

2026-11-12 v19 FIELD-073: giữ HUD HP/MP suốt trận theo cờ native $1CF4 bit15; cập nhật trước publish và giữ window mở. Log rộng 240px ở dưới cho tối đa 4 người; đội 5–6 người dùng khung bên trái, tránh đè HUD 72px. Không đổi công thức chiến đấu hoặc dữ liệu save.
2026-11-12 v20: Ramurias theo glossary; Shia theo map label; painting Kingdom's End; New Kingdom Calendar; Magic Ward Ring / Fire Ward Ring. Giữ Deldenga vì tên đảo trong JP của kẻ giả mạo trưởng làng; giữ lời nói bập bẹ lizardmen và placeholder nguồn chưa rõ reachability.

- 2026-11-12 v21 cross-audit: verify 13 Claude findings; 12 text fixes (8 CHANGE + French Marigold and 3 references), 2 glossary labels. Bugbeard transliterates バグベアード; コウオウソウ = French Marigold per dictionary; preserve game effects. Keep Roujin and source placeholders unresolved. Gemini automated done markers do not establish semantic coverage. See reports/AUDIT_v21.md.

- 2026-11-21 v0.22 FIELD-074..076: Empty Items and solo Formation use the visible notice opener. Retire the top-level field menu before native window setup, so HDMA and tile uploads agree on visibility during close.

- 2026-11-21 v0.23. Đội từ 5 người ngắt dòng trước mục tiêu. HUD dùng H/M khi HP hoặc MP đạt 100. Bảy bảng giá dùng khoảng đệm 1 px để căn Gamel.

- 2026-11-26 v0.24. Dùng Eremire, Lomar, Saine, Plysis và Lake Air theo bản đồ booklet CD Sword World, dùng Pharis, Phalaris và Rahda theo bản Anh The Grey Witch. Các ID thay đổi nằm trong `audit/glossary_v24.tsv`.
