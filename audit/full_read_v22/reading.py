"""Prepare paired, resumable reading packets. Only an explicit reviewer action signs a packet."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import unicodedata

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import lean

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()

def lines(file):
    return [json.loads(x) for x in file.read_text('utf8').splitlines()] if file.exists() else []

def inventory():
    rows = lean.load_master(ROOT)
    records = {r['id']: r for r in json.loads((ROOT/'data/records.json').read_text('utf8'))}
    assert len(rows) == len(records) == 5881 and {r['id'] for r in rows} == records.keys()
    cfg = lean.load_cfg(ROOT)
    clean = (ROOT/cfg['clean_rom']).read_bytes()
    built = (ROOT/'SwordWorld2-English.sfc').read_bytes()
    assert hashlib.sha1(clean).hexdigest() == cfg['clean_rom_sha1']
    assert built == (ROOT/cfg['build_rom']).read_bytes()
    deps = {p:sha((ROOT/p).read_bytes()) for p in ['GAME_BRIEF.md','data/glossary.tsv','adapter/layout.py','DECISIONS.md','data/project.json']}
    result=[]
    for n,r in enumerate(rows):
        src=records[r['id']]
        assert r['jp']==src['jp'],r['id']
        a,b=src['offset'],src['end']
        result.append(dict(id=r['id'],source=r['jp'],target=r['en'],
            category='structural' if not r['jp'].replace('[n]','') else 'text',
            source_status='unresolved' if src.get('excluded') else 'readable',
            context=dict(scene=r['scene'],speaker=r['speaker'],kind=r['kind'],order=n,source_offset=a,end=b,
                         source_bytes_sha256=sha(clean[a:b]),extraction_note=src.get('note',''),note=r['note']),
            dependencies=deps))
    result.sort(key=lambda r:(not r['id'].startswith('M'),r['context']['order']))
    (D/'inventory.jsonl').write_bytes(b''.join(canonical(r)+b'\n' for r in result))
    ident={'rom_sha1':hashlib.sha1(built).hexdigest(),'clean_sha1':hashlib.sha1(clean).hexdigest(),
        'master_sha256':sha((ROOT/'data/master.tsv').read_bytes()),'records_sha256':sha((ROOT/'data/records.json').read_bytes()),
        'dependencies':deps,'counts':dict(Counter(r['category']+'/'+r['source_status'] for r in result))}
    (D/'identity.json').write_text(json.dumps(ident,indent=2),'utf8')
    return result

def form(s):
    s=unicodedata.normalize('NFC',s.replace('゛','\u3099').replace('゜','\u309a'))
    for tag, marker in zip(('14','15','16','17','18'),('⁰','¹','²','³','⁴')):
        s=s.replace(f'[c{tag}]',marker)
    return s.replace('[n]','¦').replace('[wait]','⌛')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['init','view','ack','status'])
    p.add_argument('start',type=int,nargs='?',default=1)
    p.add_argument('end',type=int,nargs='?',default=1)
    p.add_argument('--pass-id',type=int,choices=range(1,5),default=1)
    p.add_argument('--note')
    a=p.parse_args()
    rows=inventory() if a.action=='init' else lines(D/'inventory.jsonl')
    assert rows
    if a.action=='init': print((D/'identity.json').read_text());return
    selected=rows[a.start-1:a.end]
    if a.action=='view':
        for i,r in enumerate(selected,a.start):
            print(f"{i} {r['id']} {form(r['source'])} ｜ {form(r['target'])}")
    elif a.action=='ack':
        assert a.note and 1<=a.start<=a.end<=len(rows)
        f=D/f'pass{a.pass_id}.jsonl'
        receipt=dict(receipt_id=f"p{a.pass_id}-{a.start}-{a.end}",pass_id=f"p{a.pass_id}",reviewer='Codex',method='direct-reading',read_complete=True,note=a.note,
                     items=[dict(id=r['id'],sha256=sha(canonical(r))) for r in selected])
        assert receipt['receipt_id'] not in {r['receipt_id'] for r in lines(f)}
        with f.open('a',encoding='utf8') as out: out.write(canonical(receipt).decode()+'\n')
    else:
        for k in range(1,5):
            have={(i['id'],i['sha256']) for rec in lines(D/f'pass{k}.jsonl') for i in rec['items']}
            unread=[r for r in rows if (r['id'],sha(canonical(r))) not in have]
            print(k,len(rows)-len(unread),'/',len(rows),'next',unread[0]['id'] if unread else 'end')

if __name__=='__main__': main()
