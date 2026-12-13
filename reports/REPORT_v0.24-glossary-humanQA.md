# Sword World SFC 2 · English v0.24 · Kết quả kiểm patch

Đã áp 8 cách viết được duyệt cho 134 ID. Năm địa danh là Eremire, Lomar, Saine, Plysis và Lake Air. Ba tên thần là Pharis, Phalaris và Rahda. Danh sách thay đổi ở `audit/glossary_v24.tsv`. Bằng chứng về cách viết ở `reports/DOI_CHIEU_GLOSSARY_LODOSS_v0.23.md`.

| Tệp | CRC32 | SHA-1 |
|---|---|---|
| ROM Nhật Rev 1 | CB148365 | a90412a32828fdf02968bf7b1f2efd57453ef031 |
| ROM tiếng Anh v0.24 | 492785BD | ff2c46f4d33d758890e8a43a387ab476b08de5b3 |
| BPS v0.24 | 2144DF1C | 12808f5b391b0aa63babdfe142ad73adb60fff2b |

| Phép kiểm | Kết quả |
|---|---|
| Đọc lại catalog từ ROM tiếng Anh | PASS. Đủ 5.881 ID, 0 lệch, 0 thiếu. |
| Build lặp, header SNES, checksum và vùng ghi | PASS. Hai lần build cho ROM và BPS giống từng byte. |
| Áp patch lên ROM Nhật sạch | PASS. Python và Flips tái tạo đúng ROM v0.24. Cả hai từ chối đầu vào sai. |
| Khởi động Mesen 2.2.1 và tải save | PASS. Dùng bản sao SRAM. Vào bản đồ ở frame 1302. |
| Help → Skills | PASS. Ảnh frame 1900 hiện đủ nhãn Pharis và Rahda. Con trỏ ở Pharis, lời giải thích hiện đủ ba dòng. |
| Hiển thị đủ 8 tên mới | PASS trong khung History. Năm ca thử đưa nội dung đọc lại từ ROM vào lịch sử tin nhắn. Các ảnh nằm trong `reports/v24_glossary/`. |
| Theo cốt truyện tới từng địa danh và thần điện, chơi đến ending, máy thật, giả lập thứ hai | NOT_RUN trên v0.24. |

Catalog có 5.471 dòng done, 410 keep, 0 todo, 0 flag, 4 ghi chú mở bằng dấu hỏi. Kiểm toàn bộ có 0 BLOCK, 186 cảnh báo glossary, 6 cảnh báo nhất quán và 131 cảnh báo số. SOURCE-003 còn mở về độ bao phủ các nguồn chữ ngoài catalog. Phạm vi kiểm của các bản trước được ghi trong báo cáo theo phiên bản.

Kết quả build lại sau khi giải nén và hash từng thành phần được lưu trong `reports/package_validation.json` và `SHA256SUMS.json` của gói human QA.
