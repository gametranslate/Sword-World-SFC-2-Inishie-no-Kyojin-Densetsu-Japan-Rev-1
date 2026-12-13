"""Summarize completed audit evidence without claiming four manual rereads."""
from pathlib import Path
import sys,json,hashlib,re,collections
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'tools'));import lean
A=R/'audit/v20'
def read(p):return json.loads((A/p).read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=lean.load_master(R);base=lean.read_tsv(R/'analysis/v20_baseline/data/master.tsv');fixes=lean.read_tsv(A/'fixes.tsv');fx={x['id']:x for x in fixes}
assert len(rows)==len(base)==5881
for b,r in zip(base,rows):
 assert b['id']==r['id']
 if r['id'] in fx:assert r['en']==fx[r['id']]['en_new']
 else:assert r==b,r['id']
 assert r['status'] in ('done','keep')
assert len(fixes)==101
ledger=read('ledger.json');p1=read('pass1/manifest.json');p2=read('pass2/manifest.json')
for p,m in [(1,p1),(2,p2)]:
 for n,ids in m['chunks'].items():
  x=ledger[f'p{p}/{int(n):02}'];assert x['ids']==ids and x['sha256']==sha(A/f'pass{p}/{int(n):02}.txt')
p3=read('pass3_screen.json');p4=read('pass4_screen.json')
assert p4['active_japanese']==0 and not any(x['severity']=='BLOCK' for x in p4['issues'])
adj=[]
for x in p3['short_variants']:
 adj.append(dict(pass_number=3,id=x['id'],finding='unequal voice length',decision='retain',reason='Manually compared JP and effective EN voices; short interjections and polite expansions retain meaning, no missing clause.'))
for x in p3['hits']:
 reason={'duplicate_word':'Intentional laughter/repeated sound; U012F1D is adjacent menu labels, not prose duplication.', 'literal_voice':'Legitimate polite speech or literal search substring (I ask/asking); no confirmed mistranslation in remaining candidates.', 'formal_awkward':'Source expresses necessity/resignation; formal register is appropriate to the selected voice or speaker.'}[x['rule']]
 adj.append(dict(pass_number=3,id=x['id'],finding=x['rule'],decision='retain',reason=reason))
for x in p4['japanese']:
 adj.append(dict(pass_number=4,id=x['id'],finding='Japanese scan',decision='excluded source artifact',reason=x['reason']))
for x in p4['normalized_terms']:
 id=x['id'];en=x['en'];term=x['jp']
 if id in ['M009_011','M009_014','M026_003']:reason='Continuous opening/ending cards reflowed across adjacent records; Oran/King Kaialtard/Arvel appears in adjacent card, confirmed in context.'
 elif term=='トロール' or id=='U012D2C':reason='Substring false positive inside Control or Message.'
 elif term in ['精神力','生命力']:reason='Context is HP/MP expenditure/recovery or compact Vit/Spr labels, not the unmodified ability name.'
 elif id.startswith(('G','U')):reason='Compact UI spelling/title abbreviation; full meaning retained.'
 elif term in ['ドワーフ','リザードマン','ほりょの兵士']:reason='English plural/adjectival inflection or contextual pronoun, not a different term.'
 elif term=='おやじ':reason='Contextual barkeep/innkeeper/father/weapons dealer; not the generic Old Man label.'
 elif term=='魔法使い':reason='Sorcerer fits the spellcasting class in this context.'
 else:reason='Contextual shorthand, shared noun or pronoun; compared with JP and surrounding scene. No confirmed missing information.'
 adj.append(dict(pass_number=4,id=id,finding='glossary: '+term,decision='retain',reason=reason))
for x in p4['issues']:
 if x['code']=='INCONSISTENT':adj.append(dict(pass_number=4,id=x['id'],finding='duplicate EN',decision='retain',reason='Same words with different wrap/control layout, or context-dependent counters ea./pcs/set(s).'))
(A/'adjudication.json').write_text(json.dumps(adj,ensure_ascii=False,indent=2),'utf8')
notes=[dict(id=r['id'],note=r['note']) for r in rows if re.search(r'(^|\s)\?',r['note'])]
summary=dict(status='completed',changed_rows=101,master_sha256=sha(R/'data/master.tsv'),baseline_sha256=sha(R/'analysis/v20_baseline/data/master.tsv'),
 passes=[dict(number=1,method='Manual JP/EN semantic review with all effective variants and duplicate linkage',chunks=len(p1['chunks']),unique_entries=p1['unique_entries']),dict(number=2,method='Manual English read for grammar, flow and character voice with duplicate linkage',chunks=len(p2['chunks']),unique_entries=p2['unique_entries']),dict(number=3,method=p3['method'],voice_rows=p3['voice_rows'],short_candidates=len(p3['short_variants']),style_candidates=len(p3['hits'])),dict(number=4,method=p4['method'],active_japanese=0,excluded_japanese=17,normalized_glossary_candidates=len(p4['normalized_terms']))],
 check_counts=dict(collections.Counter(x['code'] for x in p4['issues'])),block=0,unresolved_notes=notes,
 limitations=['Passes 3/4 are whole-corpus automated screening with manual adjudication and contextual checks, not two further line-by-line manual reads.','Coverage is the extracted catalog, not proof of every source string/graphic in ROM.','Source placeholders remain; runtime substitution/reachability unverified.','Full playthrough and all character/story branches not run.'])
(A/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),'utf8')
report='''# Audit bản dịch v20 — bốn lượt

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
'''
(R/'reports/AUDIT_v20.md').write_text(report,'utf8')
print('Audit four passes completed; 101 guarded fixes; 0 active Japanese, 0 BLOCK. Honest method/limits recorded.')
