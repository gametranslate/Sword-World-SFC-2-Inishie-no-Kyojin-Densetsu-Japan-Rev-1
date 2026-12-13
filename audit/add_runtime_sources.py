"""One-shot SOURCE-002 audit: direct glyph UI omitted by the SJIS-only scan."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
import lean
from extract_ui_records import parse

glyph={
0x11e3:'HP [c06:E605000204][c05:00][n]',
0x11f0:'MP [c06:E805000204][c05:00][n][n]',
0xf7c3:':',0x13fd9:'Male',0x13fde:'Female',0x14281:'Normal',
0x14657:'Fighter [c06:E605000103][n]',
0x14664:'Thief [c06:E605000103][n]',
0x14671:'Ranger [c06:E605000103][n]',
0x1467f:'Sage [c06:E605000103][n]',
0x1468d:'Bard [c06:E605000103][n]',
0x1469c:'Sorcerer [c06:E605000103][n]',
0x146a9:'Shaman [c06:E605000103][n]',
0x146b6:'Priest [c06:E605000103][n]',
0x19749:'([c06:E605000140]',0x19751:')',
0x1a4d4:'([c06:E605000140]',0x1a4dc:')',
0x1c3aa:' knows no magic!',0x1c3b6:' is unconscious!',
0x1c3cd:'Sorcery',0x1c3d6:'Spirit Magic',0x1c3dc:'Divine Magic',0x1c3e2:'Bard Songs',
0x1e434:'([c06:E605000140])',0x1e443:'-[c06:E705000104]',
0x1eba5:'Unequip',
0x1ec45:'Accuracy  1H  2H[n]Power     1H  2H[n]Critical[c0E:0100][c03:0E02]--[c03:0E04]--[c03:1402]--[c03:1404]--[c03:0806][c06:E605000104]',
0x1ecc0:'Throwable',
0x1ece9:'Accuracy[n]Evasion[c03:0A02][c0E:0100][c06:E6050001C0][n][c06:E8050001C0]',
0x1ed37:'Evasion[n]Armor[n]Dmg. Reduction[c03:0A02][c0E:0100][c06:E6050001C0][n][c06:E8050001C0][n][c06:EA050001C0]',
0x24392:'Fighter',0x243a8:'Thief',0x243be:'Ranger',0x243d5:'Sage',
0x243ec:'Bard',0x24404:'Sorcerer',0x2441a:'Shaman',0x2442f:'Priest',
}
sjis={
0x113c7:'THIS GAME PAK IS NOT[c03:0605]DESIGNED FOR YOUR[c03:0907]SUPER FAMICOM[c03:0E08]OR[c03:0B09]SUPER NES.[c03:130B]T&E SOFT',
0x1e361:'Accessory[c0E:0100][c0E:0200] ',
0x2353a:'MAP=[c06:0000000103][c05:00]',
0x23689:'X=[c06:0000000103]  Y=[c06:0200000103][c05:00][c03:0507]X=[c06:9006000103]  Y=[c06:9206000103][c05:00]',
0x32055:'-',
0x3aee0:'A[c03:0906]B[c03:0409]C[c03:090C]D[c03:040F]E[c03:090F]F[c03:0412]G[c03:0915]H[c03:0607]+[c03:060A]+[c03:060D]+[c03:0610]+[c03:0613]+[c03:0616]+[c03:0B07]=[c03:0B0A]=[c03:0B0D]=[c03:0B10]=[c03:0B13]=[c03:0B16]=[c0E:0180][c03:0C07]Dexterity[c03:0C0A]Agility[c03:0C0D]Intelligence[c03:0C10]Strength[c03:0C13]Vitality[c03:0C16]Spirit[c03:1307]',
0x3b3cf:'/+[c06:711E000140][n][c06:721E000104]/+[c06:731E000140][n][c06:741E000104]/+[c06:751E000140][n][c06:761E000104]/+[c06:771E000140][n][c06:781E000104]/+[c06:791E000140][n][c06:7A1E000104]/+[c06:7B1E000140][c03:0714][c06:7C1E000201][n][c06:7E1E000201][c0E:0180][c03:0207]Dexterity[n]Agility[n]Intelligence[n]Strength[n]Vitality[n]Spirit[n][c03:0214]Money[n]Experience[c03:0D07]Skills[c03:0D14]Is this OK?[c03:0E16]Yes    No[c03:0E11]',
0x3b9ff:'-  ----',
}
rows=lean.load_master(ROOT)
records=json.loads((ROOT/'data/records.json').read_text('utf8'))
added=[]
for mode,values in [(False,glyph),(True,sjis)]:
    for offset,en in values.items():
        id=f'D{offset:06X}'
        assert not any(r['id']==id for r in rows),'Audit already applied'
        jp,end,nodes=parse(offset,mode)
        row=dict(id=id,scene=f'DIRECT_{offset//0x8000:02X}',speaker='',kind='menu',jp=jp,en=en,status='done',note='SOURCE-002: verified direct UI source; English reviewed once with this named audit.')
        if offset==0x1e361:row['note']+=' Original at labels three accessory slots.'
        rows.append(row)
        records.append(dict(row,offset=offset,end=end,nodes=nodes,encoding='sjis' if mode else 'glyph'))
        added.append(dict(id=id,offset=offset,end=end,encoding='sjis' if mode else 'glyph',jp=jp,en=en))
lean.save_master(ROOT,rows)
(ROOT/'data/records.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),'utf8')
(ROOT/'data/direct_sources.json').write_text(json.dumps(added,ensure_ascii=False,indent=2),'utf8')
(ROOT/'audit/runtime_sources_evidence.json').write_text(json.dumps(dict(bug='SOURCE-002',added=len(added),scope='Exact direct pointer candidates plus observed no-magic and accessory sources; female follows male in a proven two-entry table.',excluded={'024255':'Malformed/debug candidate: decoder runs into code. Not accepted as a valid text record.'}),indent=2),'utf8')
print('Added',len(added),'direct UI records')
