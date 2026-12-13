# Sword World SFC 2 · English v0.24

Bản v0.24 cập nhật 5 địa danh và 3 tên thần trong 134 bản ghi. Hãy áp patch BPS lên bản game Nhật của bạn để tạo tệp chơi trên giả lập.

Để tự áp BPS, dùng ROM Nhật Rev 1 gốc, dung lượng 2.097.152 byte, CRC32 `CB148365`, SHA-1 `a90412a32828fdf02968bf7b1f2efd57453ef031`. Chạy lệnh sau từ thư mục gốc repo với đường dẫn tới ROM Nhật của bạn.

```powershell
python -X utf8 tools/apply_bps.py patches/SwordWorld2-English-v0.24-glossary-humanQA.bps "ROM-Nhat.sfc" SwordWorld2-English.sfc
```

Nếu dùng gói human QA, thay `patches/` bằng `build/` trong lệnh trên.

ROM tiếng Anh có CRC32 `492785BD`, SHA-1 `ff2c46f4d33d758890e8a43a387ab476b08de5b3`. Khi cập nhật từ bản cũ, sao lưu tệp .srm, mở lại giả lập với ROM mới rồi tải save từ menu của game.

Xem kết quả kiểm trên Mesen trong `reports/REPORT_v0.24-glossary-humanQA.md` và hướng dẫn build trong `docs/REBUILD.md`. Font do nhóm dịch Lil' Manster thực hiện.
