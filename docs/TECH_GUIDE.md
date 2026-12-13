# TECH_GUIDE — phần kỹ thuật (chỉ mở khi làm Phase A và D)

Rút gọn từ handoff gốc v2.0 (mục 6, 10, 11, 12, 13). Mỗi game một adapter riêng; không mượn địa chỉ, bảng mã, layout của game khác chỉ vì cùng hãng hay cùng thể loại.

## 1. Hợp đồng adapter (`adapter/`)

Adapter là code riêng của game, tối thiểu 3 lệnh, chạy lại được bất cứ lúc nào:

| Lệnh | Đầu vào | Đầu ra |
|---|---|---|
| extract | ROM sạch | `data/master.tsv` (lần đầu) — id, scene, speaker, kind, jp; en trống, status `todo` |
| build | ROM sạch + `data/master.tsv` (+ font/asset) | `build/<tên>.sfc` (hoặc tương ứng) + patch IPS/BPS/xdelta/PPF tạo **từ ROM sạch** |
| readback | ROM build | `build/readback.tsv`: `id<TAB>text` giải mã ngược từ ROM, cùng dạng mã điều khiển như master |

**Quy ước master:**
- `id` ổn định, không đổi giữa các lần extract (ví dụ `EV0123_04`, `ITEM_017_NAME`, `MENU_SHOP_BUY`).
- Thứ tự dòng = thứ tự chơi gần đúng nhất (theo chương/map/event), để mẻ dịch liền mạch theo cảnh.
- `scene` = khối hội thoại/map/event (dòng cùng scene được giữ trong cùng một mẻ).
- `speaker` = id nhân vật nếu xác định được từ opcode/portrait; không chắc thì để trống.
- `kind`: `dialogue`, `npc`, `narration`, `choice`, `item`, `item_desc`, `skill`, `skill_desc`, `enemy`, `status`, `menu`, `shop`, `battle`, `location`, `credits`, `unused?`... Mỗi kind có giới hạn riêng trong `data/project.json` → `limits`.
- Mã điều khiển xuất ra dạng chữ khớp `control_token_regex` (mặc định `[...]`, `<...>`, `{...}`); xuống dòng/sang trang dùng `line_break` / `page_break`. Không để byte thô trong master.
- Kiểm round-trip trước khi dịch: extract → build với en = jp → ROM giống hệt (hoặc chỉ khác ở vùng relocation đã biết).

## 2. Giải mã (W01)

- Không mặc định Shift-JIS/ASCII. Kiểm: bảng ký tự riêng, dictionary/DTE, kanji mã hoá theo glyph, số full-width, control code in-band, nén (LZ/RLE/Huffman...).
- Tìm mọi reader: thoại typewriter, hiện tức thì, font 8×16 field, menu, battle bubble, cửa sổ địa điểm, name entry, credits.
- Pointer: bảng pointer, pointer inline trong event script, entrypoint giữa chuỗi (mid-record). Lập bảng mọi entrypoint.
- Ảnh chữ (title, logo, tile chữ trong map/menu): liệt kê riêng trong master với kind `graphic` (en = nội dung cần vẽ), xử lý ở mục 4.

## 3. Chèn text (W08)

- Được dời text sang vùng trống, nhưng **mọi** entrypoint/alias/mid-record target phải trỏ đúng. Không chỉ repoint đầu record.
- Text inline trong event script: chuyển bằng far call/redirect, giữ nguyên opcode và byte kết thúc quanh nó.
- Các giới hạn độc lập, phải kiểm riêng: độ rộng pixel, byte buffer/staging, NUL, stack/heap, cache, vùng xoá (clear rect), vùng tô/highlight, vị trí con trỏ. Mở rộng một chỗ phải sửa mọi caller/stride/allocator liên quan.
- Mã chèn động (tên nhân vật/đồ/địa điểm/số) có thể lấy từ bảng dùng **encoding khác** với hộp thoại. Đổi font/encoding nguồn nào thì lần mọi chỗ chèn nguồn đó: thoại, menu, save, cửa sổ địa điểm, battle log.
- Tên lưu trong save có ô rất ngắn (vd 4 ký tự). Kiểm schema save trước khi đổi; ghi hạn chế vào `KNOWN_ISSUES.md`.
- Không chạy lại script one-off cũ lên dữ liệu đã sửa. Build luôn từ ROM sạch.

## 4. Font, textbox, UI (W03, W07)

- Đo theo pixel. Có VWF thì xuất bảng `font_widths` (JSON ký tự → px) cho `lean.py` kiểm độ rộng thật.
- VWF: bearing, advance, space; thử chữ có descender, tên dài nhất, số, nhiều màu, trang kế. Chữ VWF cạnh chữ số font gốc thì căn baseline theo pixel.
- Textbox: dùng bề ngang hợp lý, căn chữ theo lòng khung, lề đều. Chỉ nới khung vừa đủ.
- Tile dùng chung: một tile kanji có thể dùng ở nhiều màn hoặc được ghép thành nhãn khác. Vẽ lại tile phải tìm mọi chỗ dùng. Theo dõi số tile trống.
- Dời vị trí chữ phải dời cả nhóm: vị trí in, vùng xoá, vùng tô, con trỏ, viền khung.
- Khung bong bóng/tiêu đề cố định theo độ dài chữ Nhật: vẽ lại theo độ dài chữ Anh thật.
- Rác/khối đen/mất nét: kiểm scroll, viewport/clip, stride, tile cuối, clear/upload đủ allocation, cache, palette, VRAM budget. Không chữa bằng cách thêm dấu cách hay cắt chữ.
- Chủ dự án rất chú ý bố cục lệch: chữ, khung, cột số phải thẳng hàng, cân đối, lề đều.
- Logo/ảnh minh hoạ: chuẩn bị file nguồn, template, prompt; phần vẽ do chủ dự án làm bằng công cụ khác. Agent lo phần import.

## 5. Tự kiểm trước bàn giao (Phase D)

Chủ dự án tự chơi thử để bắt lỗi hiển thị/freeze/crash. Agent chỉ cần tự kiểm phần máy làm được:
1. `lean.py readback` 0 lệch, 0 thiếu.
2. `lean.py check --all` không còn BLOCK (hoặc BLOCK còn lại đã ghi trong KNOWN_ISSUES).
3. Patch áp lên ROM sạch (đúng CRC) ra đúng ROM build.
4. Smoke test trên emulator dòng lệnh nếu có: boot → title → new game → câu thoại đầu → menu → (nếu tới được) shop và battle. Chụp ảnh, xem ảnh.

Kỹ thuật khi không có đường vào tự nhiên (ghi rõ là ROM test, không phát hành): nạp state, ROM test gọi thẳng màn, ép điều kiện, trỏ một câu dễ gọi sang câu cần xem, giữ nguyên kích thước ROM khi tạo bản test.

## 6. Gói phát hành (khi chủ dự án yêu cầu)

- Patch tạo từ ROM sạch, kèm CRC32/SHA-1 ROM sạch và ROM kết quả.
- README hướng dẫn áp patch; không phân phối ROM.
- Basename ROM giao cho emulator giữ cố định giữa các bản (để save không bị đứt); version ghi trong tên patch/thư mục.
