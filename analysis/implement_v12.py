from pathlib import Path
import csv,sys,json
sys.path[:0]=['tools','adapter']
from dis65816 import a2o
clean=next(Path('rom').glob('*.sfc')).read_bytes()
def edit(a,new,why):
 b=bytes.fromhex(new);return f"    (0x{a:06X}, '{clean[a2o(a):a2o(a)+len(b)].hex()}', '{new}', {why!r}),\n"
p=Path('adapter/field_ui.py');s=p.read_text();assert '# field-v12:' not in s
new='    # field-v12: native calculations, compact full-FE presentation\n'
for a,b,why in [(0x84C0BF,'2200ccfeeaea','Build only selected Level Up page'),(0x84C187,'5c20ccfeea','Redraw only on page changes'),(0x84C1B2,'2003c36b2015c56b2055c16beaeaeaea','Native skill/ability/XP bridges'),(0x84C312,'2200cdfe','Visible FE skill setup'),(0x84C47E,'2280cdfe','Aligned FE skill level/cost'),(0x84C580,'2200cefe','Visible FE abilities'),(0x84C175,'2280cefe','Full FE XP'),(0x84C10F,'01071514','Level Up body matches header'),(0x84C11A,'0302','Level Up header x3'),(0x84C150,'02','Level Up cursor x2'),(0x84C153,'02','Level Up cursor x2'),(0x84C655,'0300','Skill selection x3'),(0x84C65E,'0800','Skill baseline y8'),(0x84C667,'1200','Skill interior width18'),(0x84CC0A,'0300','Ability selection x3'),(0x84CC13,'0800','Ability baseline y8'),(0x84CC1C,'1200','Ability interior width18'),(0x88BECA,'5c00cffe','FE confirmation preserves Carry/Zero'),(0x84DF34,'2200d1fe','FE inn currency and cost'),(0x84DF8A,'0302','Stay prompt x3'),(0x84DFAB,'0302','Repeat stay prompt x3'),(0x84DC66,'0302','Inn labels x3'),(0x84DC75,'06','Inn compact height6'),(0x84DC9B,'0203050202060204080c02','Inn two-column navigation retains indices'),(0x82B27B,'0203050202060204080c02','Help two-column navigation retains indices'),(0x82B288,'0302','Help origin x3'),(0x82B297,'06','Help height6')]:new+=edit(a,b,why)
s=s.replace(']\n\n\ndef owned_ranges',new+']\n\n\ndef owned_ranges');p.write_text(s)
rows={r['id']:r for r in csv.DictReader(open('data/master.tsv',encoding='utf-8-sig'),delimiter='\t')}
changes={'U013298':'Races[c03:0304]Skills[c03:0D02]Attributes','U025C76':'Talk[c03:0304]Stay the Night[c03:0D02]Level Up','U01405E':rows['U01405E']['en'].replace('Bonus D.','Bonus Dmg').replace('Dmg Red.','Dmg Reduc.').replace('[icon:physical]','[icon:physical] P. Resist').replace('[icon:mental]','[icon:mental] M. Resist'),'U0128D2':rows['U0128D2']['en'].replace('[c03:0414]','[c03:0314]').replace('[c03:0C14]','[c03:0B14]')}
for id in ['U0246F2','U024C62']:
 if id in rows:changes[id]=rows[id]['en'].replace('[c09:010706060001]','[c09:020701120001]')
with open('audit/field_v12_layout.tsv','w',encoding='utf8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['id','en','note'],delimiter='\t');w.writeheader()
 for id,en in changes.items():w.writerow(dict(id=id,en=en,note='ok:tokens user UI revision v0.12; layout only'))
p=Path('adapter/ui_icons.py');s=p.read_text();a=s.index('PATTERNS =');b=s.index('\ndef glyphs',a)
s=s[:a]+'''PATTERNS = [
 ['.######.', '##....##', '#..##..#', '#.####.#', '#..##..#', '.#....#.', '.##..##.', '..####..', '...##...'],
 ['..####..', '.##..##.', '.#.#..#.', '#.###.#.', '#..#..#.', '.#....##', '.#....#.', '.#..###.', '.####...'],
]
'''+s[b:];s=s.replace('enumerate(pattern, 2)','enumerate(pattern, 4)').replace('else 6','else 2').replace('12px','8px').replace('14px','10px');p.write_text(s)
p=Path('data/project.json');cfg=json.loads(p.read_text('utf8'))
for k,v in cfg.items():
 if isinstance(v,dict):
  for token in ['[icon:physical]','[icon:mental]']:
   if token in v:v[token]=10
p.write_text(json.dumps(cfg,indent=2,ensure_ascii=False)+'\n','utf8')
p=Path('adapter/options_runtime.asm');p.write_text(p.read_text().replace('$7E4506','$7E4504').replace('$7E4546','$7E4544'))
p=Path('adapter/field_menus.asm');s=p.read_text().replace('$03,$07,$10,$13,$80,$06,$F3,$1E,$00,$01,$23','$03,$08,$10,$13,$80,$06,$F3,$1E,$00,$01,$22').replace('$03,$07,$16,$13,$80,$06,$F6,$1E,$00,$01,$23','$03,$08,$16,$13,$80,$06,$F6,$1E,$00,$01,$22');s=s.replace('lda #$0005\nsta.l $70201E','lda #$0007\nsta.l $70201E');p.write_text(s)
p=Path('adapter/field_runtime.asm');s=p.read_text().replace('lda $1BE5\nand #$7FFF\nclc\nadc #$B76D','lda $061A\nbne .modal\nlda #$017A\nbra .phase\n.modal\nlda $1BE5\nand #$7FFF\n.phase\nclc\nadc #$B76D');s=s.replace('lda.w #.stats\nsta $A1','jsl field_hud_spacing\nsta $A1');a=s.index('.stats\n');b=s.index('assert pc() < $FEB300',a);s=s[:a]+s[b:];p.write_text(s)
print('Prepared source and audit')
