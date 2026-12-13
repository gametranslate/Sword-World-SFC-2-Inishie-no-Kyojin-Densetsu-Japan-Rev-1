from pathlib import Path
import json,csv,sys,hashlib,collections
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'));sys.path.insert(0,str(ROOT/'adapter'))
from recon import R
from roundtrip import tokens
def main():
    main=json.loads((ROOT/'analysis/messages.json').read_text('utf8'))['records']
    ui=json.loads((ROOT/'analysis/ui_records.json').read_text('utf8'))
    glyph=json.loads((ROOT/'analysis/glyph_records.json').read_text('utf8'))['records']
    # Probe-derived accidental pointers into a kanji continuation byte.
    glyph=[r for r in glyph if r['offset']!=0x13b12]
    rows=glyph+ui+main
    offsets={};rows2=[]
    for r in rows:
        if r['offset'] in offsets:continue
        offsets[r['offset']]=r['id']
        if not r['jp']:
            r['en']='=';r['status']='keep';r['kind']='unused?';r['note']='Empty source entry retained byte-for-byte.'
        elif r['id'].startswith('M'):
            if '[wait]' not in r['jp']:r['kind']='choice' if '[n]' in r['jp'] else 'menu'
            else:r['kind']='dialogue'
        elif r['id'].startswith('U'):
            if 0xa000<=r['offset']<0xa620:r['kind']='location'
            elif '[wait]' in r['jp']:r['kind']='shop' if r['offset']<0x70000 else 'battle'
        rows2.append(r)
    cols=['id','scene','speaker','kind','jp','en','status','note']
    p=ROOT/'data/master.tsv'
    if p.exists() and len(p.read_text('utf8').splitlines())>1:raise RuntimeError('Master already populated; refusing overwrite')
    with p.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore',delimiter='\t');w.writeheader();w.writerows(rows2)
    (ROOT/'data/records.json').write_text(json.dumps(rows2,ensure_ascii=False,indent=2),'utf8')
    out=bytearray(R)
    for r in rows2:
        nodes=r.get('nodes') or tokens(r['offset'],r['end'])
        raw=b''.join(bytes.fromhex(t['bytes']) for t in nodes)
        assert raw==R[r['offset']:r['end']],r['id']
        out[r['offset']:r['end']]=raw
    assert out==R
    print({'cataloged':len(rows2),'characters':sum(len(r['jp']) for r in rows2),'roundtrip_byte_differences':0,'sha1':hashlib.sha1(out).hexdigest(),'kinds':dict(collections.Counter(r['kind'] for r in rows2))})
if __name__=='__main__':main()
