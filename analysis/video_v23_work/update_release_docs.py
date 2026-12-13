from pathlib import Path
R=Path.cwd()
def update(name,old,new):
 p=R/name;s=p.read_text('utf8');assert old in s, name;p.write_text(s.replace(old,new,1),'utf8')
def prepend(name,section):
 p=R/name;p.write_text(section+'\n\n'+p.read_text('utf8'),'utf8')
update('bugs.tsv','M004_026\t\t\topen\tHuman QA: inspect M004_026..02D and M004_031 in their real shops before claiming alignment PASS.','M004_026\treports/v23_layout/prices.png\t\tfixed\tv0.23 native selector, 22 rows across eight tables, zero pixel spread per table.')
with (R/'bugs.tsv').open('a',encoding='utf8') as f:
 f.write('FIELD-077\tFD982F84\tBattle log\tHUD hides end of long attack with 5–6 characters.\t\treports/v23_layout/battle6-2.png\t\tfixed\tv0.23. Both directions visible with 4, 5 and 6 slots.\n')
 f.write('FIELD-078\tFD982F84\tParty HUD\tMP units digit clips with three-digit HP/MP.\t\treports/v23_layout/hud.png\t\tfixed\tv0.23. Full numeric glyphs measured at 99, 100, 144, 255.\n')
with (R/'DECISIONS.md').open('a',encoding='utf8') as f:
 f.write('\n- 2026-11-21 v0.23. Đội từ 5 người ngắt dòng trước mục tiêu. HUD dùng H/M khi HP hoặc MP đạt 100. Bảy bảng giá dùng khoảng đệm 1 px để căn Gamel.\n')
prepend('KNOWN_ISSUES.md','# Phạm vi v0.23\n\nĐã đóng ALIGN-001, FIELD-077 và FIELD-078 trên Mesen. Xem ảnh và phạm vi trong `reports/REPORT_v0.23-battle-layout-humanQA.md`. Chưa chơi trọn game hoặc tới từng quầy theo cốt truyện. SOURCE-003 và 57 đề xuất văn phong vẫn mở. Các ghi chép bên dưới thuộc những bản trước.')
prepend('CHECKPOINT_ACTIVE.md','# v0.23 · Trạng thái hiện hành\n\nCRC32 473A7DA3. Ba lỗi báo trên v0.22 đã kiểm trên Mesen. Nhật ký phép đo ở `reports/v23_layout/measurements.json`. ROM, BPS và gói QA dùng hậu tố `v0.23-battle-layout-humanQA` cho các tệp có số bản. Video đang dựng trong `analysis/video_v23_work/`.')
prepend('reports/HUMAN_QA.md','# Kiểm tay v0.23 · CRC32 473A7DA3\n\n- Với đội 5–6 người, xem một lượt đồng đội đánh quái và một lượt quái đánh lại. Tên mục tiêu và dấu chấm ở dòng hai. Đối chiếu đội 4 người ở khung dưới.\n- Trong bảng giá có tranh, tượng rồng và hộp trang sức, di chuyển con trỏ qua cả ba hàng. Ba chữ Gamel thẳng cột ở x168 trên ảnh độ phân giải gốc.\n- Kiểm hàng HP/MP khi ít nhất một chỉ số từ 100. Đọc trọn số bên phải nhãn M. Ảnh đối chiếu ở `reports/v23_layout/hud.png` và `mixed.png`.')
update('README_VI.md','v0.22-field-menu-humanQA','v0.23-battle-layout-humanQA')
p=R/'README_VI.md';s=p.read_text('utf8').replace('v0.22-field-menu-humanQA','v0.23-battle-layout-humanQA').replace('FD982F84','473A7DA3').replace('8645332a4992c8ae1c908e5895c8396822a8c739','2f5344ca08fad9d8acbd49f45eb0a8b01b610e28').replace('Sửa khung thông báo khi túi đồ trống hoặc khi đổi đội hình với một nhân vật, cùng lỗi menu hiện lại trong lúc đóng.','Sửa câu tấn công dài khi có 5–6 nhân vật, căn cột Gamel và hiển thị đủ chỉ số MP ba chữ số.').replace('Đã kiểm ba tuyến menu trên Mesen 2.2.1 và đối chiếu hình ảnh khi đóng menu với v0.21.','Đã kiểm cả ba lỗi hiển thị và chạy lại tuyến New Game trên Mesen 2.2.1.');p.write_text(s,'utf8')
update('docs/REBUILD.md','Rebuild v0.22-field-menu-humanQA','Rebuild v0.23-battle-layout-humanQA')

