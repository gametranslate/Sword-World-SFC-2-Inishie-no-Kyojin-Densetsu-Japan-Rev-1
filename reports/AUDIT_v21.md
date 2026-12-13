# Đối chiếu kết quả audit chéo — v0.21

Ngày 2026-11-12. Nguồn: bản v0.20, master SHA256 `69f6f5513cf4a01bdecd9741ae14ece2acec5cbc7bfe1d4dc27838a5655f4efc`.

## Tiếp nhận và phạm vi thật

Hai ZIP session01 cùng tên nhưng khác hash/nội dung; source master, glossary, plan, views, reference và audit.py đều khớp gói v20 đã giao. Result TSV hợp lệ và hash khớp progress. Chi tiết trong audit/v21/intake.json.

- Claude khai báo 63/63 chunk, 5.881 dòng; cung cấp 8 CHANGE, 5 REVIEW, 2 KEEP. Đây là phạm vi bên ngoài khai báo, không thể suy ra việc đọc thật từ done marker.
- Gemini cung cấp 6 KEEP, không CHANGE. File run_sw2_audit.py tạo kết quả cho mọi chunk từ metadata của plan và sáu lý do HOT cố định, rồi gọi done; không đọc JP/EN. Không tính các marker này là bằng chứng audit ngữ nghĩa hoàn tất. Không chạy script nhận từ Gemini, không dùng các KEEP đó để xóa nghi vấn.
- Codex đọc và đối chiếu 13 đề xuất, 2 KEEP, cảnh lân cận và 3 câu phụ thuộc thuật ngữ. Không nhận đã đọc lại toàn bộ 5.881 dòng hoặc làm thêm bốn lượt toàn corpus trong phiên này.

## Bốn phần kiểm tra trong phạm vi đề xuất

1. Nghĩa/ngữ pháp: đối chiếu JP trước, kiểm M00A_01E đủ bốn giọng; nhánh c16 chuyển thành lời cảnh báo khẳng định phù hợp dấu ! chung. Hai KEEP không làm mất note nghi vấn cũ. M006_00B có xác chết ngay sau; cách hiểu 事切れた hợp lý hơn giả thuyết 息切れた trong note lịch sử, nhưng lỗi chữ của nguồn vẫn chưa có xác nhận tác giả.
2. Story/thuật ngữ: đồng bộ canyon ở bốn câu để nối lời ca với U00A580 Sunset Canyon; đồng bộ danh hiệu Palmar the Freeman ở hai câu. Bugbeard giữ đầy đủ バグベアード; không gọi đây là tên tiếng Anh chính thức. Trang [KADOKAWA](https://www.kadokawa.co.jp/product/200404000158/) xác nhận tên Nhật của sinh vật trong Sword World.
3. Kỹ thuật: file apply có en_old, 12/12 khớp; giữ annotation ok:tokens có bằng chứng; không thay JP, speaker, kind hoặc ID. Các câu mới được kiểm bằng font thật và readback từ ROM build. Kết quả cụ thể trong binary_validation.json và REPORT_v0.21-cross-audit-humanQA.md.
4. Kiểm tra phản chứng: đề xuất M06F_018 rộng 221px dù báo cáo bên ngoài nói độ dài không đổi; sửa ngắt dòng sau dấu ba chấm để đạt 216px. So toàn master trước/sau chỉ đúng 12 ID dự kiến thay đổi; bốn giọng giữ functional controls; tên và câu sửa được render từ built text trong fixture riêng. Không suy phạm vi hoàn tất từ marker tự sinh.

## 12 dòng sửa và 2 thuật ngữ

- 8 CHANGE được xác nhận: G020AA2, M00A_01E, M01A_02D, M06F_018, M07C_020, M176_002, M176_004, M1A1_007.
- G019AE5: Kouou Herb → French Marigold. [Từ điển động/thực vật 日外アソシエーツ trên Kotobank](https://kotobank.jp/word/紅黄草-494143) cho 紅黄草（コウオウソウ） = Tagetes patula; M01C_009 đặt tên này cạnh Autumn Crocus, Medick, Belladonna. Đây là căn cứ chọn tên thực vật thông dụng; tác dụng hư cấu của cây trong JP được giữ, không sửa lore cho giống thực vật học ngoài đời.
- Đồng bộ M006_010, M01C_009, M17A_001 theo thuật ngữ mới. Không replace-all master; tất cả đi qua audit/v21/apply.tsv.
- Glossary đổi バグベアード → Bugbeard và コウオウソウ → French Marigold. Câu không đổi chỉ được kiểm; không tự xóa note cần test hình ảnh/nguồn.

## 4 đề xuất còn mở

| ID | Tình trạng |
|---|---|
| G0205E5 | Giữ Roujin; 老人/Elder nằm ngay trước ロウジン trong DATA_name. Cần caller/cảnh để xác định tên riêng hay nhãn chung trước khi đổi Old Man. |
| M138_008 | Có ba ?? literal trong JP; U04B44A dùng control đếm thật nhưng chưa chứng minh M138_008 không reachable. |
| M149_00F | JP có ??? (item name) literal; chưa chứng minh việc thay tên runtime ở cảnh giao hàng. |
| M16B_000 | JP có Monster A/B và ?? literal; cần kiểm caller đấu trường, không bịa quái hoặc tỉ lệ. |

Chữ Nhật trong các bản dịch active được Lean kiểm; không có BLOCK JP_LEFT. Không coi đó là bằng chứng khám phá hết mọi nguồn chữ trong ROM. Logo/bản quyền và các mục excluded giữ nguyên phạm vi v20.

## File thực tế

- audit/v21/apply.tsv: 12 sửa đã áp, en_old được bảo vệ.
- audit/v21/apply_validation.json: đúng 12 ID thay đổi, annotation/source columns được giữ.
- audit/v21/v5_final/: kết quả V5 sau verify; báo cáo có cảnh báo phạm vi khai báo. Không áp trực tiếp raw audit_changes.tsv vì có KEEP và có thể thay note.
- audit/v21/glossary_changes.tsv và verification.json: hai thuật ngữ và số liệu đối chiếu.

Đây là bản human QA. Chưa chạy full playthrough, mọi nhánh story, ending/credits, mọi caller của tên/quái/cây, hoặc emulator khác/máy thật. Các giới hạn kế thừa và runtime v21 được ghi ở REPORT tương ứng.
