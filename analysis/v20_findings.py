from pathlib import Path
import csv,json,re,sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
import lean
rows=lean.load_master(R)
by={r['id']:r for r in rows}
ledger=json.loads((R/'audit/v20/ledger.json').read_text('utf8'))
ids=set(re.findall(r'\b(?:M[0-9A-F]{3}_[0-9A-F]{3}|[GUD][0-9A-F]{6})\b',' '.join(v['note'] for v in ledger.values())))
f=json.loads((R/'audit/v20/findings_working.json').read_text('utf8'))
ids.update(x['id'] for x in f['confirmed_pending'])
for x in f['context_checks']:ids.update(x['ids'])
ids=sorted(ids)
if len(sys.argv)>1 and sys.argv[1]=='list':
    print(len(ids),'candidates'); print(' '.join(ids))
elif len(sys.argv)>1 and sys.argv[1]=='slice':
    for id in ids[int(sys.argv[2]):int(sys.argv[3])]:
        r=by[id]; print(id,'J',r['jp'],'\nE',r['en'])
else:
    for id in sys.argv[1:]:
        r=by[id]; print(id,'J',r['jp'],'\nE',r['en'])
