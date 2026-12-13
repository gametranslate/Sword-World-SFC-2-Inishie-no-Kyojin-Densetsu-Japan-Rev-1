"""Complete a prepared V5 workspace with SW2-specific read-only references."""
from pathlib import Path
import sys,json,hashlib,zipfile,shutil,collections,re,unicodedata,subprocess
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tools'),str(R/'adapter')]
import lean,layout
P=R/'analysis/cross_audit_v20_v5';W=P/'audit_ws';A=W/'reference';A.mkdir(exist_ok=True)
plan=json.loads((W/'plan.json').read_text('utf8'));progress=json.loads((W/'progress.json').read_text('utf8'))
assert progress=={'done':{}}
rows=lean.read_tsv(W/'src/master.tsv');by={r['id']:r for r in rows}
assert len(rows)==5881 and (W/'src/master.tsv').read_bytes()==(R/'data/master.tsv').read_bytes()
ids=[i for c in plan['chunks'] if c['type']=='full' for i in c['ids']]
assert len(ids)==len(set(ids))==len(rows) and set(ids)==set(by)
assert all((W/'views'/f"{c['id']}.txt").is_file() for c in plan['chunks'])
for name in ['audit.py','CROSS_AUDIT_HANDOFF_V5.md']:shutil.copyfile(P/name,W/name)
variants=[]
for r in rows:
 j=layout.variants(r['jp']);e=layout.variants(r['en'])
 if len(j)==1 and len(e)==1:continue
 assert len(j) in (1,4) and len(e) in (1,4)
 for n,mask in enumerate((1,2,4,8)):
  jp=j[n] if len(j)==4 else j[0];en=e[n] if len(e)==4 else e[0]
  readable=unicodedata.normalize('NFKC',jp.replace('゛','\u3099').replace('゜','\u309a'))
  variants.append(dict(id=r['id'],selector=f'[c{21+n:02X}]',voice_mask=str(mask),jp_raw=jp,jp_readable=readable,en=en))
lean.write_tsv(A/'voice_variants.tsv',variants,['id','selector','voice_mask','jp_raw','jp_readable','en'])
records=json.loads((R/'data/records.json').read_text('utf8'))
excluded=[dict(id=x['id'],kind=by[x['id']]['kind'],status=by[x['id']]['status'],reason=x.get('exclusion_reason','')) for x in records if x.get('excluded')]
lean.write_tsv(A/'excluded_records.tsv',excluded,['id','kind','status','reason'])
hotids=[i for c in plan['chunks'] for i in c['hot']];assert len(hotids)==len(set(hotids))==6
lean.write_tsv(A/'hot_rows.tsv',[by[i] for i in hotids],list(rows[0]))
for src,dst in [('reports/AUDIT_v20.md','PRIOR_SELF_AUDIT_v20.md'),('reports/REPORT_v0.20-translation-audit-humanQA.md','RUNTIME_REPORT_v20.md'),('analysis/source_graphics_inventory.json','source_graphics_inventory.json'),('adapter/layout.py','layout.py')]:
 shutil.copyfile(R/src,A/dst)
project_note='''# Lưu ý riêng Sword World SFC 2 v20

Đầu vào là bản v0.20 đã phát hành human QA. Công việc trong workspace này là một lượt audit chéo mới; progress hiện 0%, không kế thừa kết quả tự audit của model dịch. Chưa có CHANGE/REVIEW/KEEP nào do auditor chéo ghi.

## Nguồn và phạm vi

- src/master.tsv là bản chụp nguyên byte từ handoff v20: 5.881 dòng. Không sửa src/ hoặc ROM. AGENTS.md của dự án trong reference/ là luật dự án hiện hành; tài liệu V5 là quy trình audit, không thay version của luật dịch.
- 409 mục kind unused? được giữ lại theo luật dự án. reference/excluded_records.tsv chỉ ra các false-positive/alias của extractor đã có bằng chứng. Các mục này không tự động là chữ Nhật hiện trong game; chỉ báo SOURCE nếu có bằng chứng bác phân loại.
- Logo/title art/bản quyền Nhật giữ nguyên theo phạm vi đã chốt. Các card mở đầu/kết thúc M009/M026 là script văn bản: vẫn audit bình thường, không nhầm chúng với logo raster. Câu có thể nối sang card kế tiếp; đối chiếu cả chuỗi trước khi báo thiếu tên/ý.
- reference/PRIOR_SELF_AUDIT_v20.md chỉ là báo cáo của bên dịch, không phải xác nhận độc lập. JP và ngữ cảnh là căn cứ để đồng ý hoặc bác bản dịch.

## Bốn giọng và mã động

- [c15]/[c16]/[c17]/[c18] ứng với mask1/2/4/8; [c14] trở về nội dung chung. Nhiều selector kề nhau có nghĩa dùng chung cho các giọng đó. Đây là lựa chọn giọng, không phải bốn nhánh story.
- reference/voice_variants.tsv tách JP/EN hiệu dụng theo từng selector để đọc nghĩa. jp_readable chỉ chuẩn hóa dakuten/Unicode; jp_raw giữ dạng nguồn. Dòng chỉ có một nhánh được lặp làm nội dung chung. Không dùng tên variant2/3 của bản xem rút gọn để đoán voice native.
- Đề xuất en_new phải là toàn chuỗi có selector như src/master.tsv, không chép một voice rời thay cả câu. Giữ [wait], [c19:...], [c06:...] và các mã động, thứ tự bên trong từng giọng. Không hardcode tên player hoặc số.
- ok:tokens trong note cũ thường ghi nhận chỉnh UI/selector có bằng chứng; khác token JP không tự động là lỗi. audit.py so mã với EN hiện tại. Không thêm ok:tokens chỉ để qua kiểm nếu chưa hiểu thay đổi.
- Khi Phase F áp kết quả, lean.py apply thay thế note thay vì nối. Bên dịch phải giữ các annotation có bằng chứng của note cũ trong file apply đã kiểm trước khi áp; en_old phải khớp, không dùng force hàng loạt. Không tự nới validator.
- TSV là TAB thuần UTF-8, không CSV quoting. Dùng audit.write_tsv hoặc tab-join, không csv.writer. [n] là mã xuống dòng, không chèn newline thật vào ô.

## Trọng tâm

- Nghĩa, thiếu/thêm ý, ngữ pháp, collocation, câu dịch sát, giọng nhân vật, story/spoiler, cùng thuật ngữ khác context và chữ Nhật bỏ sót.
- 6 HOT có trong reference/hot_rows.tsv. Lean đếm5 note bắt đầu ?, audit V5 nhận thêm M006_00B có dấu? sau tiền tố audit. Không tự xóa nghi vấn nguồn khi chưa đủ chứng cứ.
- Deldenga trong lời kẻ giả mạo khác Dendelga theo chính JP. Lizardmen có tiếng Common vụng cố ý. HP/MP khác tên ability Vitality/Spirit tùy ngữ cảnh. Xem glossary và DECISIONS.
- XXX/?? có ở một số placeholder nguồn; ghi REVIEW/SOURCE nếu chưa rõ runtime, không tự bịa số/tên thay thế.
- Chưa có speaker đáng tin cho mọi dòng; không tự gán người nói chỉ vì gần dòng trước. GAME_BRIEF ghi cast đã xác nhận.

## Bàn giao kết quả

Đọc đủ63 chunk (61 C,2 G), done chỉ khi đọc thật. Xuất session sau mỗi phiên. Verify đề xuất bằng model thứ hai khác model đề xuất; không tự verify chính mình. Trả audit_changes.tsv, audit_review.tsv, glossary_changes.tsv, AUDIT_REPORT.md, PHASE_F_PROMPT.txt; không gọi đủ phạm vi nếu còn chunk.
'''
(W/'PROJECT_NOTES.md').write_text(project_note,'utf8');shutil.copyfile(R/'AGENTS.md',A/'AGENTS_PROJECT.md')
prompt='''Hãy audit chéo bản dịch Nhật → Anh của Sword World SFC 2 trong ZIP này. Báo cáo tiếng Việt.

Giải nén ZIP; vào thư mục audit_ws. Đọc CROSS_AUDIT_HANDOFF_V5.md, PROJECT_NOTES.md, src/GAME_BRIEF.md và src/DECISIONS.md. Workspace đã prepare từ v20, chưa có chunk nào được audit; không chạy prepare lại.

Chạy:
python audit.py status --ws .
python audit.py next --ws . --auditor reviewer_a

Đọc thật toàn bộ từng chunk (mở views/Cxxxx.txt nếu output bị cắt), đối chiếu JP trước khi đánh giá EN: nghĩa, thiếu/thêm ý, ngữ pháp, văn phong dịch máy/câu cứng, giọng nhân vật, story, thuật ngữ và chữ Nhật sót. Khi có selector, đọc thêm reference/voice_variants.tsv theo id để kiểm đủ bốn giọng.

Ghi results/reviewer_a/Cxxxx.tsv đúng header V5, rồi chạy done với summary nội dung cảnh. Lặp next → đọc → ghi → done, gồm các chunk G. Không đánh done bằng script chỉ parse, không viết lại câu đúng theo sở thích, không sửa src/master.tsv hoặc ROM. Các dòng HOT bắt buộc có kết quả có căn cứ. Đổi reviewer_a thành tên model thực tế nếu thuận tiện.

Cuối phiên, chạy status và export --ws . --out AUDIT_WS_SwordWorld2_v20_session01.zip (phiên sau tăng số, không ghi đè). Gửi ZIP và số chunk/dòng đã đọc thật. Việc tự audit trước đây của bên dịch không được tính vào tiến độ audit chéo này.

Sau khi xong, model thứ hai khác model đề xuất dùng verify-plan --of reviewer_a rồi verify từng đề xuất bằng auditor khác. Chỉ sau bước đó gom final theo V5; ghi rõ nếu phạm vi còn INCOMPLETE. Gói kết quả gửi lại bên dịch làm Phase F.
'''
(W/'START_AUDIT_PROMPT.txt').write_text(prompt,'utf8')
readme=f'''# Gói audit chéo Sword World SFC 2 v20 — V5

Gói đã chuẩn bị để chuyển cho model/người khác đối chiếu, chưa thực hiện audit chéo.

- 5.881 dòng JP–EN; 61 chunk C +2 chunk G; 6 HOT; tiến độ0/5.881.
- Nguồn: SwordWorld2-English-v0.20-translation-audit-humanQA.zip, ROM SHA-1 0f83bf585e58eedd7e4311588c26f63560eaa037.
- Có nguyên bản audit.py và hướng dẫn từ CROSS_AUDIT_V5.zip, snapshot nguồn, glossary/brief/decisions, bảng bốn voice và ghi chú riêng dự án.
- Không chứa ROM, SRAM, savestate, patch hay file kết quả đã giả định hoàn tất.

Đính kèm ZIP này cho auditor, dán START_AUDIT_PROMPT.txt. Nếu chạy thủ công: giải nén, cd audit_ws, chạy `python audit.py status --ws .`, rồi `python audit.py next --ws . --auditor reviewer_a`. Dùng Python3.10+ và standard library.

Các số trong package_validation.json chỉ xác nhận tính toàn vẹn/chia chunk, không phải PASS về chất lượng bản dịch. SHA256SUMS.json ghi hash/size từng file trước khi xuất ZIP.
'''
(W/'README_VI.md').write_text(readme,'utf8')
source=R/'handoff/SwordWorld2-English-v0.20-translation-audit-humanQA.zip';template=(Path.home()/'Desktop/CROSS_AUDIT_V5.zip')
def meta(p):return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
proof=dict(status='PACKAGE_CHECKS_PASS',semantic_audit='NOT_STARTED',source_handoff=dict(name=source.name,**meta(source)),template=dict(name=template.name,**meta(template)),master=meta(W/'src/master.tsv'),total_rows=len(rows),full_chunks=61,global_chunks=2,hot_ids=hotids,voice_records=len(variants)//4,voice_rows=len(variants),excluded_records=len(excluded),all_ids_once=True,progress_empty=True,source_matches_v20_handoff=True,template_files_unchanged=True)
z=zipfile.ZipFile(template)
for name in ['audit.py','CROSS_AUDIT_HANDOFF_V5.md']:assert (W/name).read_bytes()==z.read(name)
z.close()
(W/'package_validation.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),'utf8')
manifest={p.relative_to(W).as_posix():meta(p) for p in sorted(W.rglob('*')) if p.is_file() and p.name!='SHA256SUMS.json'}
(W/'SHA256SUMS.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),'utf8')
print(json.dumps(proof,ensure_ascii=False,indent=2))
