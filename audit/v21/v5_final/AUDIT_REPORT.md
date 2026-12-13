> Báo cáo V5 dưới đây tổng hợp trạng thái auditor khai báo; không phải bằng chứng độc lập đã đọc toàn corpus. Codex chỉ đối chiếu 13 đề xuất, 2 KEEP và 3 dòng phụ thuộc glossary. Áp dụng thực tế dùng audit/v21/apply.tsv có en_old và giữ annotation; không áp raw audit_changes.tsv để xóa note. Xem reports/AUDIT_v21.md.

# AUDIT_REPORT (cross-audit/5)

- Game: Sword World SFC 2: Legend of the Ancient Giant | SNES | Japan Rev 1
- master sha256: `69f6f5513cf4a01b…` | 5881 dong
- Trang thai: **PHAM VI DO CLAUDE KHAI BAO: 63 CHUNK; CODEX CHI VERIFY 13 DE XUAT**. Khong phai runtime PASS; chua thay the playtest.

## Phu song

- claude: full 61, global 2
- codex: verify 1

## Ket qua gop

- audit_changes.tsv: 11 dong (sua 9, nhan ban cho dong trung 0, xac nhan dong ?/flag 2)
- Do tin cay: verify cheo 9, 2 model sua giong nhau 0, 1 model chua verify 0
- audit_review.tsv: 4 dong can chu du an/model dich quyet (REVIEW, SOURCE, de xuat bi bac hoac 2 model sua khac nhau)
- glossary_changes.tsv: 1 dong
- Theo muc do/loai: S2/TERM 1, S3/FLOW 1, S3/TERM 7

## Van de he thong (NOTES.md)

## claude session01 (2026-11-12) — audit chéo đủ 63/63 chunk, 5881/5881 dòng
- Thuật ngữ xuyên chunk: 日のしずむ峡谷 = Sunset Canyon → đã CHANGE 'valley/gorge' → 'canyon' ở M01A_02D, M06F_018, M176_002, M176_004 (manh mối lời ca phải nối được).
- 'Palmar the Freeman' viết hoa theo M01D_003/M01D_007/M07C_01F → CHANGE M07C_020, M1A1_007.
- 親書: 'royal letter' (M007_005) vs 'letter' (M01F, M073, M078) — chấp nhận, ngữ cảnh rõ.
- 'tainted earth' viết thường trong thoại, 'Tainted Earth' ở inventory — chấp nhận.
- 魔法使い: glossary 'Mage' (nhãn class), thoại dùng 'sorcerer' (M08C_000/005, M109_003, M10C_003) — chấp nhận, không đổi.
- コウオウソウ: REVIEW G019AE5 (French Marigold?) — nếu nhận thì đồng bộ M006_010, M01C_009, M17A_001 + glossary.
- バグベアード = Bugbeard (CHANGE G020AA2, thêm glossary_changes).
- HOT placeholder: M138_008 / M149_00F / M16B_000 = REVIEW SOURCE, cần test runtime. Bằng chứng: U04B44A là bộ đếm cừu runtime thật ([c06]) → M138_008 nhiều khả năng là template.
- Lỗi nguồn JP đã thấy (EN đúng, không sửa): M06E_026 c17 'ださい', M137_007 '印導', M174_006 'ツンデム', D0113C7 'DESIGINED'.
- G002: toàn bộ là false positive chuỗi con/ngắt dòng hoặc đã có quyết định.
