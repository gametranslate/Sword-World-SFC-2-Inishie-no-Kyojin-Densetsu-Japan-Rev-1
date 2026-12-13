"""Append verified extraction additions and quarantine named probe false positives.

No row is deleted. This migration refuses changes to translated source rows and
records every changed ID in an audit file. It is separate from translation apply.
"""
from pathlib import Path
import sys,json,csv,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import lean

REJECT={
 'G01DBDE':'Starts one byte before equipment text; correct entry is G01DBDF.',
 'G01ADA9':'Beyond nine-entry bard-name table; accidental pointer.',
 'G01B487':'Beyond 41-entry sorcery-name table; accidental pointer.',
 'G01BAB1':'Beyond 41-entry sorcery-name table; accidental pointer.',
 'G01B494':'Beyond 29-entry spirit-name table; accidental pointer.',
 'G01BC8D':'Beyond 26-entry divine-name table; accidental pointer.',
 'G013B12':'Beyond six-entry race-description table; continuation byte.',
 'U019A13':'SJIS false positive inside glyph record G019A11.',
 'U01B764':'SJIS false positive inside glyph record G01B75D.',
 'U01B7DA':'SJIS false positive inside glyph record G01B7D8.',
 'U01BC67':'SJIS false positive inside glyph record G01BC64.',
 'U01DBFC':'SJIS false positive inside glyph record G01DBF8.',
 'U01DC08':'SJIS false positive inside glyph record G01DC03.',
 'U01DD48':'SJIS false positive inside glyph record G01DD43.',
 'U0206B4':'SJIS false positive inside glyph record G0206B1.',
 'U0207F1':'SJIS false positive inside glyph record G0207EE.',
 'U0208A5':'SJIS false positive inside glyph record G0208A2.',
}

def main():
    path=ROOT/'data/master.tsv'
    old=path.read_bytes()
    rows=lean.load_master(ROOT);byid={r['id']:r for r in rows}
    records=json.loads((ROOT/'data/records.json').read_text('utf8'))
    rb={r['id']:r for r in records};offsets={r['offset']:r['id'] for r in records}
    changes=[]
    for rid,reason in REJECT.items():
        if rid not in byid or rb[rid].get('excluded'):continue
        r=byid[rid]
        assert r['status']=='todo' and not r['en'],rid
        r.update(kind='unused?',en='=',status='keep',note='CATALOG_REJECT: '+reason)
        rb[rid].update(excluded=True,exclusion_reason=reason)
        changes.append({'id':rid,'action':'quarantine','reason':reason})
    extracted=json.loads((ROOT/'analysis/glyph_records.json').read_text('utf8'))['records']
    extracted+=json.loads((ROOT/'analysis/ui_records.json').read_text('utf8'))
    for r in extracted:
        if r['id'] in rb and rb[r['id']]['offset']!=r['offset']:
            rid=r['id'];previous=rb[rid];row=byid[rid]
            assert row['status']=='todo' and not row['en'],rid
            assert r['offset']==previous['offset']+2 and previous['jp'][1:]==r['jp'],rid
            changes.append({'id':rid,'action':'correct_source_boundary','old_offset':previous['offset'],'new_offset':r['offset'],'reason':'Non-text bytes preceding the verified caller or table target were included in the scan.'})
            offsets.pop(previous['offset']);previous.update(r);offsets[r['offset']]=rid
            row['jp']=r['jp'];row['note']='Source boundary corrected from verified caller.'
            continue
        if r['offset'] in offsets:
            rid=offsets[r['offset']]
            if rid==r['id']:assert rb[rid]['jp']==r['jp'],('Source changed',rid)
            # The SJIS probe can also decode glyph data. The existing verified
            # glyph-table record takes precedence at the same entrypoint.
            continue
        if not r['jp']:r.update(en='=',status='keep',kind='unused?',note='Empty source entry retained byte-for-byte.')
        rows.append({k:r.get(k,'') for k in lean.MASTER_COLS});records.append(r)
        changes.append({'id':r['id'],'action':'append','reason':'Bounded pointer table including sparse/empty entries.'})
    audit=ROOT/'audit';audit.mkdir(exist_ok=True)
    backup=audit/'master_before_catalog_reconcile.tsv'
    if not backup.exists():backup.write_bytes(old)
    if changes:
        lean.save_master(ROOT,rows)
        (ROOT/'data/records.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),'utf8')
        audit_path=audit/('catalog_reconcile_'+hashlib.sha256(old).hexdigest()[:10]+'.json')
        audit_path.write_text(json.dumps({'before_sha256':hashlib.sha256(old).hexdigest(),'changes':changes},ensure_ascii=False,indent=2),'utf8')
    print(json.dumps({'rows':len(rows),'changed':len(changes),'audit':'audit/catalog_reconcile_*.json'},ensure_ascii=False))
if __name__=='__main__':main()
