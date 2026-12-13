"""Read-only entrypoint inventory. Exact pointer patterns, not speculative disassembly."""
from pathlib import Path
import sys,json,re,collections
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
import lean
from recon import a2o,o2a
from roundtrip import tokens
rom=(ROOT/lean.load_cfg(ROOT)['clean_rom']).read_bytes()
records=json.loads((ROOT/'data/records.json').read_text('utf8'))
active=[r for r in records if not r.get('excluded')]
starts={r['offset']:r for r in active}
messages=json.loads((ROOT/'analysis/messages.json').read_text('utf8'))
aliases=messages['aliases']
assert all(p in starts for g,i,p in aliases)
glyph=json.loads((ROOT/'analysis/glyph_records.json').read_text('utf8'))
table_ptrs=glyph['pointers']
missing_tables=[p for p in table_ptrs if p['target'] not in starts]
direct=[]
pattern=re.compile(rb'\xa9(..)\x85\xa1\xa9(.)\x00\x85\xa3',re.S)
for m in pattern.finditer(rom[:0x80000]):
    word=int.from_bytes(m[1],'little');bank=m[2][0]
    if word<0x8000 or bank<0x80:continue
    off=a2o(bank*65536+word)
    owners=[r for r in active if r['offset']<off<r['end']]
    following=[r for r in active if off<=r['offset']<off+80]
    direct.append(dict(caller=f'{o2a(m.start()):06X}',offset=off,target=f'{bank:02X}{word:04X}',
        exact=starts.get(off,{}).get('id',''),interior=[r['id'] for r in owners],
        following=[r['id'] for r in following],near_reader=(bytes.fromhex('22f8df82') in rom[m.end():m.end()+32])))
trace=[]
for tag in ['complete_smoke','qa_menu']:
    p=ROOT/f'analysis/{tag}/reader_calls.tsv'
    for line in p.read_text('utf8').splitlines():
        f=line.split('\t');addr=int(f[1],16)
        if addr&0x8000 and 0x80<=addr>>16<0xC0:
            off=a2o(addr)
            trace.append(dict(run=tag,frame=int(f[0]),address=f[1],offset=off,
                exact=starts.get(off,{}).get('id',''),
                interior=[r['id'] for r in active if r['offset']<off<r['end']]))
overlap=[]
for i,r in enumerate(sorted(active,key=lambda r:r['offset'])):
    for other in active:
        if r['offset']<other['offset']<r['end']:overlap.append([r['id'],other['id']])
native_slots=collections.Counter()
for r in active:
    for n in r.get('nodes') or tokens(r['offset'],r['end']):
        if n['kind']=='glyph':
            b=bytes.fromhex(n['bytes'])
            value=(b[0]-15)*256+b[1] if b[0] in range(16,20) else b[0]
            native_slots[value-32]+=1
extra=json.loads((ROOT/'adapter/assets/fe_extra_sjis.json').read_text('utf8'))
slot_uses={r['index']:native_slots[r['index']] for r in extra}
out=dict(active_records=len(active),quarantined=len(records)-len(active),
    main_groups=len({v['base'] for v in messages['groups'].values()}),aliases=len(aliases),
    main_alias_starts='PASS',glyph_pointer_count=len(table_ptrs),missing_glyph_starts=missing_tables,
    exact_immediate_direct_callers=direct,observed_reader_addresses=trace,
    catalog_overlaps=overlap,extended_slot_catalog_uses=slot_uses,
    scope='Inventory of known tables, exact direct pattern, and observed traces. Other computed callers, graphics and late-game execution are not proven exhaustive.')
(ROOT/'audit/source_inventory.json').write_text(json.dumps(out,indent=2),'utf8')
print(json.dumps({k:v for k,v in out.items() if k not in ('exact_immediate_direct_callers','observed_reader_addresses','catalog_overlaps')},indent=2))
print('Direct patterns',len(direct),'interior:',[d for d in direct if d['interior']])
print('Overlap count',len(overlap),'Unmapped observed starts:',[d for d in trace if not d['exact'] and not d['interior']][:30])
