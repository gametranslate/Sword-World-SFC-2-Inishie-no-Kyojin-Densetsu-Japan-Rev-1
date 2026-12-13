# Audit bản dịch v20 — bốn lượt

Đã sửa 101 dòng qua TSV có en_old guard. Mọi dòng ngoài danh sách sửa giữ nguyên; control hiệu dụng của từng voice giữ nguyên và độ rộng pixel hợp lệ. 5.881 dòng catalog: 5.471 done, 410 keep, todo/flag 0, 100% catalog.

| Lượt | Phương pháp và phạm vi |
|---|---|
| 1 | Đọc đối chiếu JP–EN, nghĩa/đối tượng/phủ định/story; 45/45 phần, 5.221 mục duy nhất, 659 mục trùng liên kết và 1 ký hiệu giữ nguyên. |
| 2 | Đọc English về ngữ pháp, tự nhiên, câu dịch sát và giọng; 29/29 phần. |
| 3 | Quét toàn corpus và đối chiếu thủ công các cảnh/candidate về giọng/story; 1.408 dòng có bốn voice. Sau sửa: 33 nhánh lệch độ dài và 37 candidate văn phong đã xem, giữ khi phù hợp nguồn. |
| 4 | Quét toàn corpus về chữ Nhật, thuật ngữ, số, control, pixel và câu trùng; đối chiếu các kết quả nghi vấn. |

Lượt 3/4 không phải hai lần đọc tay lại từng dòng. Nhật ký, hash đầu vào và phân loại từng candidate có trong audit/v20. Bốn lượt audit đã hoàn tất theo các phương pháp trên; không có bảo đảm bản dịch tuyệt đối không còn lỗi.

## Những lỗi đã sửa

- Dudent là bên bị xâm lược; Arvel cần khôi phục tư cách hiệp sĩ, không phải lần đầu trở thành hiệp sĩ.
- Bổ sung ý thiếu ở female voice M01E_029; giữ bốn giọng riêng.
- Đáp án về Yard, câu đố núi lửa/bão, đất cần thu thập, đại từ chỉ quái vật và nghĩa khoảng ba tầng.
- Bỏ thói quen uống rượu tự thêm; cải thiện giọng Ketcha khoe phép, lời báo cáo của Arvel và nhiều câu cứng.
- Chỉnh câu chuyển tiền và lời cầu nguyện theo thứ tự caller chèn tên; thống nhất Shia, Ramurias, Kingdom's End, New Kingdom Calendar và tên hai loại nhẫn.
- Giữ Deldenga trong lời kẻ giả mạo vì JP cũng khác Dendelga; giữ tiếng Common vụng của lizardmen.

## Chữ Nhật và giới hạn

Không thấy chữ Nhật bỏ sót trong các mục active của catalog. 17 hit đều là mảnh giải mã nhầm/đã excluded có lý do trong records.json. Logo/bản quyền Nhật giữ nguyên. Điều này không chứng minh đã tìm hết mọi chữ/ảnh trong ROM.

0 BLOCK; còn 186 WARN glossary, 131 WARN số, 6 WARN inconsistency. Đã xem các nhóm: MP/HP so với tên ability, viết tắt/plural, chữ số viết thành chữ/comma/万, các card mở đầu/kết thúc nối nhau, wrap/control và counter khác context. Không xóa warning chỉ để đạt số 0.

Lean đếm 5 note bắt đầu bằng `?`; thêm M006_00B chứa `?` sau tiền tố audit (6 note chứa dấu nghi vấn). Các vấn đề còn: tên thực vật, tên đá, typo nguồn ở câu chết; M138_008/M149_00F/M16B_000 placeholder chưa rõ runtime. M005_004/M005_00C vẫn có XXX từ nguồn. Không tự bịa dữ liệu thay placeholder.

Chưa full playthrough, mọi nhánh và ending/credits trên ROM mới. Báo cáo runtime riêng ghi đúng SHA và phạm vi thử.
