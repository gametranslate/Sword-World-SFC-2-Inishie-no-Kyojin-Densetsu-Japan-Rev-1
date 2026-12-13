# Sword World SFC 2 · Kiểm ba lỗi hiển thị trên v0.23

| Phép kiểm trên Mesen 2.2.1 | Kết quả |
|---|---|
| Câu tấn công dài | PASS. Cả hai chiều giữa nhân vật có tên rộng `44444` và `Giant Master Mummy` hiển thị đủ dấu chấm. Đội 4 giữ một dòng. Đội 5 và 6 xuống dòng trước mục tiêu. Điểm mực phải nhất ở x150, trước HUD bắt đầu tại x176. |
| Tám bảng giá nhiều hàng | PASS. Cùng một mẫu pixel của chữ Gamel xuất hiện thẳng cột trong cả 22 hàng. M004_02B hiện ba giá 1500, 1000, 800 theo thứ tự Nhật. Cả ba chữ Gamel bắt đầu tại x168, kể cả khi con trỏ ở hàng hai. Đã đối chiếu số tiền và thứ tự từng hàng với bản Nhật ở cả tám bảng. |
| Chữ số cuối của MP | PASS. Dấu mực của các chữ số MP khớp từng pixel với HP có cùng giá trị. Điểm cuối ở x237, x231, x235, x231 lần lượt cho 99, 100, 144, 255. Với một trong hai chỉ số đạt 100, nhãn đổi thành H và M. Đã xem thêm 99/100, 100/99, 244/244 và 0/255. |
| Ba lỗi cũ khi New Game | PASS. Từ SRAM trống, hai khung Items và Formation hiển thị khi đi một mình. Nhấn B đóng menu, hình chuyển sang bản đồ ở frame 6166 và duy trì đến hết khoảng đo. |

Bộ chọn, bộ vẽ HUD và bộ xử lý trận đều chạy trên ROM English v0.23. Fixture dùng bản sao save để đặt giá trị, quân số, tên và mở danh sách giá mong muốn. Bộ nút điều khiển đi qua New Game từ đầu. Số đo, hash ROM theo lần chạy và ảnh gốc nằm trong `reports/v23_layout/`.

| Tệp | CRC32 | SHA-1 |
|---|---|---|
| ROM Nhật Rev 1 | CB148365 | a90412a32828fdf02968bf7b1f2efd57453ef031 |
| ROM English v0.23 | 473A7DA3 | 2f5344ca08fad9d8acbd49f45eb0a8b01b610e28 |
| Patch BPS | 2144DF1C | e54b404bad9aa0788a09b60143bd69b74e36b44f |

PASS. Đọc lại 5.881 bản ghi, 0 lệch, 0 thiếu. Phép kiểm vùng ghi, header SNES, build lặp và áp patch bằng Python và Flips đều đạt. Cả hai trình áp patch đều từ chối đầu vào sai. Catalog đạt 100%, có 5.471 done, 410 keep, 0 todo, 0 flag và 4 ghi chú bắt đầu bằng `?`. Bằng chứng build từ gói nằm trong `reports/package_validation.json` của ZIP.

NOT_RUN trong đợt này gồm chơi hết game, đi theo cốt truyện tới từng quầy, mọi kết hợp HP/MP trên giả lập, ending, máy thật và giả lập thứ hai. 57 đề xuất văn phong của v0.22 vẫn ở trạng thái PROPOSED.

