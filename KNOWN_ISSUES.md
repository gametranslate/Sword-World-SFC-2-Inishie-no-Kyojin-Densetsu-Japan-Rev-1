# Phạm vi v0.23

Đã đóng ALIGN-001, FIELD-077 và FIELD-078 trên Mesen. Xem ảnh và phạm vi trong `reports/REPORT_v0.23-battle-layout-humanQA.md`. Chưa chơi trọn game hoặc tới từng quầy theo cốt truyện. SOURCE-003 và 57 đề xuất văn phong vẫn mở. Các ghi chép bên dưới thuộc những bản trước.

# Hạn chế v0.22-field-menu-humanQA

Phạm vi kiểm tra v0.22 tập trung vào menu ngoài bản đồ, thông báo Items và Formation. Các kết quả audit và battle v0.21 dưới đây thuộc bản trước.

- Chưa full playthrough, mọi story branch, ending/credits, emulator khác hoặc máy thật; chưa chứng minh phát hiện hết mọi nguồn chữ trong ROM.
- Các 18 trường hợp text render từ 12 record đã sửa (hai record x bốn giọng) là History fixture trên RAM/SRAM riêng, lấy text giải mã từ ROM build. Không phải native story selector, không phải đường dùng vật phẩm hoặc gọi tên quái tự nhiên. Tên hai nhãn được kiểm pixel và renderer, chưa chạy mọi caller menu/battle.
- Battle v21b dùng fixture của engine trong save hầm ngục, đi qua command/attack/dodge/damage; không phải full battle coverage. Lượt v21a_battle dùng sai save quán trọ không tới các nhánh này và bị loại khỏi PASS.
- Human female Background chưa tái hiện; ma trận race/sex, HP/MP >99 runtime, mọi Copy/Erase/Options persistence chưa chạy lại. ALIGN-001/SOURCE-003 còn mở. Các kiểm v20 không được tính thành runtime PASS cho v21.
- Bốn REVIEW từ audit: Roujin và ba placeholder M138_008/M149_00F/M16B_000. Linked Stones còn cần đối chiếu landmark; M006_00B giữ nghi vấn lỗi chữ của JP. Lean đếm 4 note bắt đầu ?, tổng 5 note có dấu ?; không tự xóa bằng KEEP.
- Logo/bản quyền Nhật giữ nguyên. Không có BLOCK chữ Nhật trong các bản Anh active, không coi đó là bằng chứng toàn ROM sạch chữ Nhật. WARN: glossary 186, số 131, consistency 6.
