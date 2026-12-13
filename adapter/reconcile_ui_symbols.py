"""One-time audited source corrections; never changes approved translations."""
from pathlib import Path
import json,sys,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
import lean
from extract_ui_records import parse

def main():
    rows=lean.load_master(ROOT);by={r['id']:r for r in rows}
    records=json.loads((ROOT/'data/records.json').read_text('utf8'))
    rb={r['id']:r for r in records};changes=[]
    corrections={'U00EE5B':0xEE61,'U06FCEB':0x6FCF1,'U0128D2':0x128D2,'U012D2C':0x12D2C}
    for rid,off in corrections.items():
        r=rb[rid];s,e,nodes=parse(off)
        if r['offset']==off and r['jp']==s:continue
        assert by[rid]['status']=='todo' and not by[rid]['en']
        changes.append({'id':rid,'before':r['jp'],'after':s,'old_offset':r['offset'],'new_offset':off})
        r.update(offset=off,end=e,jp=s,nodes=nodes)
        by[rid]['jp']=s;by[rid]['note']='Source corrected: pointer-table boundary / native UI gauge symbols.'
    rid='U0389E7'
    if not rb[rid].get('excluded'):
        assert by[rid]['status']=='todo' and not by[rid]['en']
        reason='Map/event structure falsely decoded as SJIS; impossible text positioning/window arguments.'
        rb[rid].update(excluded=True,exclusion_reason=reason)
        by[rid].update(kind='unused?',en='=',status='keep',note='CATALOG_REJECT: '+reason)
        changes.append({'id':rid,'action':'quarantine','reason':reason})
    if not changes:return
    raw=(ROOT/'data/master.tsv').read_bytes();tag=hashlib.sha256(raw).hexdigest()[:10]
    (ROOT/f'audit/master_before_ui_symbols_{tag}.tsv').write_bytes(raw)
    lean.save_master(ROOT,rows)
    (ROOT/'data/records.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),'utf8')
    (ROOT/f'audit/ui_symbols_{tag}.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),'utf8')
    # Reconcile the pending source snapshot as an extraction migration, not a
    # translation edit. Its original version stays in the audit directory.
    for p in (ROOT/'batches/pending').glob('B*.tsv'):
        if '.' in p.stem:continue
        batch=lean.read_tsv(p);changed=False
        for b in batch:
            if b['id'] in {c['id'] for c in changes}:
                b.update(jp=by[b['id']]['jp'],en=by[b['id']]['en'],note=by[b['id']]['note']);changed=True
        if changed:
            (ROOT/f'audit/{p.stem}_before_ui_symbols.tsv').write_bytes(p.read_bytes())
            lean.write_tsv(p,batch,lean.BATCH_COLS)
    print(json.dumps({'source_corrections':len(changes)}))

if __name__=='__main__':main()
