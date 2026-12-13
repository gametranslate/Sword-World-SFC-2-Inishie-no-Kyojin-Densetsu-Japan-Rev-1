from pathlib import Path
import sys, json, hashlib, subprocess, re

R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'tools'),str(R/'analysis/cross_audit_v20_v5/audit_ws')]
import lean, audit
ws=R/'analysis/cross_audit_v21/claude'
cx=audit.Ctx(ws); main,_=audit.collect(cx)
T=lean.Text(lean.load_cfg(R),R)
reasons={
 'G019AE5': 'Đồng ý tên French Marigold: từ điển 日外アソシエーツ xác nhận 紅黄草/コウオウソウ = Tagetes patula. M01C_009 đặt cạnh ba tên cây thật; giữ tác dụng hư cấu đúng JP. Nguồn: https://kotobank.jp/word/紅黄草-494143',
 'G0205E5': 'Chưa đủ căn cứ đổi thành Old Man: nguồn DATA_name đặt 老人/Elder ngay trước ロウジン/Roujin. Cần caller/cảnh để phân biệt nhãn chung với tên riêng; giữ REVIEW, không áp tên mới.',
 'G020AA2': 'Nguồn là バグベアード có âm cuối ド; Bugbeard giữ tên đó. KADOKAWA xác nhận tên バグベアード trong Sword World; Bugbeard là romanization của dự án, không tuyên bố tên Anh chính thức. https://www.kadokawa.co.jp/product/200404000158/',
 'M00A_01E': 'Nhánh c16 JP là lời cảnh báo danh tiếng; câu khẳng định mới khớp dấu ! dùng chung. Đã đọc đủ bốn câu hiệu dụng và so selector, chỉ thay nội dung c16.',
 'M01A_02D': 'Đối chiếu U00A580 và chuỗi lời ca M176_002: canyon nối đúng manh mối địa danh Sunset Canyon. Giữ bốn giọng và mọi token chức năng.',
 'M06F_018': 'Đồng bộ canyon với U00A580/M176_002. Đề xuất gốc rộng 221 > 216 px; ngắt sau dấu ba chấm, giữ trọn câu hỏi và wait.',
 'M07C_020': 'Cùng nhân vật và danh hiệu 自由人パルマー với M07C_01F/M01D_007; viết hoa Freeman nhất quán, không đổi nghĩa.',
 'M138_008': 'Đồng ý để REVIEW: ba dấu ?? là literal trong JP. U04B44A có control bộ đếm thật nhưng chưa chứng minh caller M138_008 không chạy. Không tự chèn số hoặc xóa nghi vấn.',
 'M149_00F': 'Đồng ý để REVIEW: JP chứa ？？？（品物名） literal. M149_00E-011 xác nhận cảnh xem hàng, chưa xác nhận runtime thay tên; giữ nguyên.',
 'M16B_000': 'Đồng ý để REVIEW: tên quái và odds là placeholder JP; M16B_003 là một trận cụ thể khác. Chưa có runtime chứng minh mọi caller; không thay bằng số hoặc quái đoán.',
 'M176_002': 'Lời ca dùng 峡谷; canyon thống nhất nhãn Sunset Canyon và câu suy luận hướng tây. Giữ ý bị phong ấn bằng ảo ảnh.',
 'M176_004': 'JP chỉ khe núi phía tây Denderga; đồng bộ canyon trong cùng cuộc thoại, không sửa địa danh hoặc hướng.',
 'M1A1_007': 'Cùng danh hiệu Palmar the Freeman như M01D_003/M07C_01F; chỉ sửa chữ hoa, giữ mất mát và quyết tâm của hậu duệ.',
}
verify=[]
for rid in cx.chunks['V0001']['ids']:
 prop=main[rid][0][1]
 action='REJECT' if rid=='G0205E5' else 'AGREE'
 en=''
 if rid=='M06F_018':
  action='CHANGE';en='A canyon where the sun sets...[n]Is there a canyon like that near here?[wait]'
 verify.append(dict(id=rid,action=action,type=prop['type'],sev=prop['sev'],en_new=en,reason=reasons[rid]))
audit.write_tsv(ws/'results/codex/V0001.tsv',verify,audit.RES_COLS)
args=['-X','utf8',str(ws/'audit.py')]
subprocess.run([sys.executable,*args,'done','--ws',str(ws),'--auditor','codex','V0001','--summary','Đã đọc JP/EN 13 đề xuất và cảnh lân cận: xác nhận 9 đề xuất nội dung, chỉnh wrap canyon 221px, giữ Roujin và ba placeholder ở REVIEW; không xác nhận lại toàn 5881 dòng.'],check=True)
out=R/'audit/v21';out.mkdir(parents=True,exist_ok=True)
subprocess.run([sys.executable,*args,'final','--ws',str(ws),'--out',str(out/'v5_final')],check=True)
master=lean.load_master(R);by={r['id']:r for r in master}
assert (R/'data/master.tsv').read_bytes()==(R/'analysis/v21_baseline/data/master.tsv').read_bytes()
fixes=[]
for row in lean.read_tsv(out/'v5_final/audit_changes.tsv'):
 if row['en_new']==row['en_old']:
  continue  # Do not let KEEP erase existing visual/source uncertainty notes.
 rid=row['id'];assert row['en_old']==by[rid]['en']
 reason=reasons[rid]
 if rid=='G019AE5':
  reason='Resolved botanical label via dictionary (Tagetes patula); game effect preserved. See reports/AUDIT_v21.md.'
 elif by[rid]['note']:
  reason=by[rid]['note']+' | '+reason
 assert len('audit: '+reason)<=400
 fixes.append(dict(id=rid,en_old=row['en_old'],en_new=row['en_new'],reason=reason))
for rid in ['M006_010','M01C_009','M17A_001']:
 old=by[rid]['en'];assert 'Kouou Herb' in old
 new=T.wrap(old.replace('Kouou Herb','French Marigold'),by[rid]['kind'])
 fixes.append(dict(id=rid,en_old=old,en_new=new,reason='Glossary dependency of verified G019AE5: コウオウソウ = French Marigold; preserve the fictional effects in JP.'))
assert len(fixes)==12 and len({f['id'] for f in fixes})==12
candidate=[]
for f in fixes:
 m=by[f['id']]
 assert T.tokens(m['en'])==T.tokens(f['en_new'])
 candidate.append(dict(m,en=f['en_new'],note=f['reason']))
issues=lean.check_rows(candidate,T,None)
assert not any(i['severity']=='BLOCK' for i in issues),issues
lean.write_tsv(out/'apply.tsv',fixes,['id','en_old','en_new','reason'])
gl=lean.read_tsv(R/'data/glossary.tsv'); changes=[]
for row in gl:
 if row['jp'] in {'バグベアード','コウオウソウ'}:
  old=row['en'];new={'バグベアード':'Bugbeard','コウオウソウ':'French Marigold'}[row['jp']]
  assert old=={'バグベアード':'Bugbear','コウオウソウ':'Kouou Herb'}[row['jp']]
  changes.append(dict(jp=row['jp'],en_old=old,en_new=new,reason='Verified cross-audit v21; see reports/AUDIT_v21.md.'))
  row['en']=new;row['note']='Cross-audit v21: verified JP label; see reports/AUDIT_v21.md.'
assert len(changes)==2
lean.write_tsv(out/'glossary_changes.tsv',changes,['jp','en_old','en_new','reason'])
lean.write_tsv(R/'data/glossary.tsv',gl,lean.GLOSS_COLS)
(out/'verification.json').write_text(json.dumps({'verified_proposals':13,'applied_text_changes':12,'derived_glossary_rows':3,'remaining_review':4,'keep_not_applied':['U00A52C','M006_00B'],'candidate_blocks':0,'old_width_M06F_018':221,'limit':216},indent=2),encoding='utf-8')
print('Prepared 12 guarded text changes; 2 glossary updates; 4 unresolved reviews.')
