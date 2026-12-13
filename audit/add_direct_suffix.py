"""Add the exact immediate interior target $87:AF84 found by source_audit."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
import lean
from extract_ui_records import parse
records=json.loads((ROOT/'data/records.json').read_text('utf8'))
rows=lean.load_master(ROOT)
id='U03AF84'
assert not any(r['id']==id for r in rows),'Already applied'
jp,end,nodes=parse(0x3af84)
parent=next(r for r in rows if r['id']=='U03AF7A')
en=parent['en'].split('[c03:130A]',1)[1]
row=dict(id=id,scene=parent['scene'],speaker='',kind='menu',jp=jp,en=en,status='done',
    note='ENTRY-001: immediate caller $87:A182 starts inside U03AF7A at Money; independent mapped suffix.')
rows.append(row)
records.append(dict(row,offset=0x3af84,end=end,nodes=nodes,encoding='sjis'))
lean.save_master(ROOT,rows)
(ROOT/'data/records.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),'utf8')
(ROOT/'audit/direct_suffix_evidence.json').write_text(json.dumps(dict(id=id,caller='87:A182',source='87:AF84',parent='U03AF7A',jp=jp,en=en,unchanged_control_only_entry='87:A69D = 01 01 02 0F; no printable text'),ensure_ascii=False,indent=2),'utf8')
print('Added',id,en)
