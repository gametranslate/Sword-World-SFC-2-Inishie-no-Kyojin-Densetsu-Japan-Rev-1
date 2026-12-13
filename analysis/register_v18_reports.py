from pathlib import Path
import csv,shutil
R=Path(__file__).resolve().parents[1]
p=R/'bugs.tsv';rows=list(csv.DictReader(p.open(encoding='utf8'),delimiter='\t'));fields=list(rows[0]);known={r['bug_id'] for r in rows}
new=[('FIELD-060','Dialogue choices','Cursor erases first letters','M000_000'),('FIELD-061','Thief shop','Questionable term; tiny currency overlaps HUD','G0198CF'),('FIELD-062','General shop','Buy Instrument overlaps adjacent cursor/caption','U06F42B'),('FIELD-063','General shop icons','Last icon/highlight too close to HUD',''),('FIELD-064','Magic descriptions','Align description with icon','G01B9AF'),('FIELD-065','Populated History','Truncated records read unrelated bytes; ghost text above frame',''),('CREATE-025','Begin Adventure','Black wipe overwrites widened HUD',''),('CREATE-026','Manual Ability Scores','No-Background Money label below dice/results; investigate sex/race','U03AF84')]
for bid,where,what,rid in new:
 assert bid not in known,bid
 row=dict.fromkeys(fields,'');row.update(bug_id=bid,build_crc32='0A35BAE8',where=where,what=what,text_id=rid,status='in_progress');rows.append(row)
f=p.open('w',encoding='utf8',newline='');w=csv.DictWriter(f,fieldnames=fields,delimiter=chr(9));w.writeheader();w.writerows(rows);f.close()
folder=R/'analysis/v18_user_reports';folder.mkdir(exist_ok=True)
names = [f'{i:02d}' for i in range(1, 9)]
for name in names:
 s=(R/'local-fixtures/v18')/f'{name}.png'
 shutil.copyfile(s,folder/s.name)
print('Recorded eight user reports')
