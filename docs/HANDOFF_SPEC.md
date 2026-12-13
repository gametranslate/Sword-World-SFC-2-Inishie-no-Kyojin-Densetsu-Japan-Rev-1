# HANDOFF_SPEC — zip bàn giao và vòng audit chéo

Checkpoint/handoff nội bộ chỉ ghi trạng thái để phục hồi, không yêu cầu dừng, chờ xác nhận hay chờ “continue”. Khi nhận lỗi, tiếp tục sửa, kiểm tra và bàn giao đủ ROM build sẵn + BPS + ZIP human QA theo AGENTS.md. Quy tắc này áp dụng cho mọi phiên sau.

Không chép yêu cầu tạm dừng đã hết hiệu lực vào handoff như một chỉ dẫn hiện tại. Khi phục hồi từ handoff, phần việc còn lại phải được thực hiện ngay theo yêu cầu đang có; việc lưu checkpoint không hoàn thành nhiệm vụ.

## 1. Zip do `lean.py handoff` tạo (`handoff/handoff_<project>_<ngày>.zip`)

| File | Nội dung |
|---|---|
| `handoff_info.json` | game/hệ/revision, % hoàn thành, số issue theo loại, CRC32/SHA-1 ROM sạch + ROM build + patch |
| `data/master.tsv` | toàn bộ text: id, scene, speaker, kind, jp, en, status, note |
| `data/glossary.tsv` | thuật ngữ jp, en, kind, note |
| `data/project.json` | cấu hình: mã điều khiển, giới hạn khung |
| `data/progress.json` | tiến độ |
| `GAME_BRIEF.md` | cốt truyện, tông, nhân vật, giọng |
| `DECISIONS.md`, `KNOWN_ISSUES.md` | quyết định, hạn chế đã biết |
| `audit/issues_all.tsv` | kết quả `check --all` lúc đóng gói |
| `build/readback_issues.tsv` | kết quả đọc lại ROM (nếu đã chạy) |
| `bugs.tsv` | lỗi playtest và trạng thái sửa |
| patch | IPS/BPS/xdelta/PPF |
| `adapter/` | code giải mã/chèn/build (bỏ file ROM và file > 5 MB) |

Không có ROM trong zip. Zip phải < 30 MiB.

## 2. Audit chéo (Claude) trả về

- `audit_changes.tsv`: `id  en_old  en_new  reason`. `en_old` dùng để chống ghi đè nhầm; dòng nào master đã khác `en_old` sẽ bị bỏ qua và báo xung đột.
- `AUDIT_REPORT.md`: tóm tắt tiếng Việt: số dòng đã soát, loại lỗi, các vấn đề hệ thống (thuật ngữ, giọng, mã chèn), đề xuất cập nhật glossary/brief.
- Có thể kèm `glossary_changes.tsv` (jp, en, kind, note) nếu cần đổi thuật ngữ toàn game.

Codex áp dụng:
```
python tools/lean.py apply audit/audit_changes.tsv --tag audit
python tools/lean.py check --all
```
Rồi build lại (Phase D) và handoff lại.

## 3. Lỗi playtest của chủ dự án (`bugs.tsv`)

`bug_id  build_crc32  where  what  text_id  screenshot  savestate  status  fix_note`

- `where`: map/scene/menu, ví dụ `Shop Edo / Buy`.
- `what`: tràn chữ, lệch khung, rác hình, freeze, crash...
- `text_id`: nếu biết (để trống cũng được).
- Codex sửa xong ghi `status=fixed`, `fix_note` 1 dòng (nguyên nhân + cách sửa), build lại.
