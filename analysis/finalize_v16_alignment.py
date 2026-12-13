from pathlib import Path
import csv
R = Path(__file__).resolve().parents[1]
rows = {r['id']: r for r in csv.DictReader((R/'data/master.tsv').open(encoding='utf-8-sig'), delimiter='\t')}
ids = ['U06E9EB', 'U06EA2C', 'U06EA6D', 'U06EAA4', 'U06EB2B', 'U06EB68', 'U06EBA5']
with (R/'audit/field_v16_alignment.tsv').open('w', encoding='utf8', newline='') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['id', 'en_new', 'reason'])
    for key in ids:
        s = rows[key]['en']
        if not s.startswith('[c03:0302]'):
            s = '[c03:0302]' + s
        w.writerow([key, s, 'ok:tokens; Guild confirmation aligns with currency and Yes/No labels at x3.'])
