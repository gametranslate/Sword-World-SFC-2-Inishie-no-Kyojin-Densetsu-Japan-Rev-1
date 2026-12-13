from pathlib import Path
import csv
R=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((R/'data/master.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
ids=['U01E319','U01E32B','U01E33D','U01E34F','D01E361']
f=(R/'audit/field_v09_equipment_overview.tsv').open('w',encoding='utf8',newline='')
w=csv.DictWriter(f,fieldnames=['id','en_old','en_new','reason'],delimiter='\t')
w.writeheader()
for r in rows:
    if r['id'] in ids:
        w.writerow(dict(id=r['id'],en_old=r['en'],en_new=r['en'].split('[c0E:')[0]+' ',reason='ok:tokens FIELD-011: slot labels and equipped names remain full FE; two-pixel separator.'))
f.close()
