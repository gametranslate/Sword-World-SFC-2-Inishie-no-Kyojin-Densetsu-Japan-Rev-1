from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tools'))
import lean
rows={r['id']:r for r in lean.load_master(R)}
r=rows['U01E0A0']
new=r['en'].replace('[c03:0B02]','[c03:0C02]').replace('[c03:0B04]','[c03:0C04]').replace('[c03:0B06]','[c03:0C06]')
assert new!=r['en']
lean.write_tsv(R/'audit/field_v07_equipment_gap.tsv',[dict(id=r['id'],en_old=r['en'],en_new=new,reason='FIELD-005: reserve a full tile gap after the left numeric column; keep right numeric sources intact. ok:tokens')],['id','en_old','en_new','reason'])
