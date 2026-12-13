"""Usage: python extract.py PROJECT. Re-read the specified release through its adapter."""
from pathlib import Path
import collections, csv, hashlib, json, re, subprocess, sys, tempfile
R = Path(sys.argv[1]).resolve()
D = Path(__file__).resolve().parents[1]
def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as src:
        return list(csv.DictReader(src, delimiter='\t'))
def save(name, value):
    (D/name).write_text(json.dumps(value, indent=2, ensure_ascii=False)+'\n', encoding='utf8')
def sha(path):
    return hashlib.sha1(path.read_bytes()).hexdigest()
rom = R/'SwordWorld2-English.sfc'
source = next(p for p in (R/'rom').glob('*.sfc') if sha(p)=='a90412a32828fdf02968bf7b1f2efd57453ef031')
assert sha(rom)=='2f5344ca08fad9d8acbd49f45eb0a8b01b610e28'
with tempfile.TemporaryDirectory() as tmp:
    dest=Path(tmp)/'readback.tsv'
    subprocess.run([sys.executable,str(R/'adapter/readback.py'),str(rom),'--out',str(dest)],check=True)
    built={r['id']:r['text'] for r in rows(dest)}
master=rows(R/'data/master.tsv')
records={r['id']:r for r in json.loads((R/'data/records.json').read_text('utf8'))}
assert len(master)==len(built)==len(records)==5881
def readable(text):
    text=text.replace('[n]',' ').replace('[wait]',' / ').replace('[pad1]','')
    text=re.sub(r'\[c19:00\]','{hero}',text)
    return ' '.join(text.split()).strip(' /')
tables=collections.defaultdict(list)
refs=collections.defaultdict(list)
prices=[]
runtime=json.loads((R/'reports/v23_layout/measurements.json').read_text('utf8'))['shops']
excluded=[]
for r in master:
    id=r['id']; rec=records[id]; t=built[id]
    if r['status']!='done':
        excluded.append(dict(id=id,reason='source quarantine' if rec.get('excluded') else 'preserved structure or symbol'));continue
    assert t==r['en'],id
    info=dict(id=id,source_offset=hex(rec['offset']),kind=r['kind'],text=readable(t))
    if r['kind']=='choice':
        info['display_lines']=[readable(line) for line in t.split('[n]') if readable(line)]
    tables[r['scene']].append(info)
    if r['kind'] in ('skill','item','name','status','location','item_desc','skill_desc','choice'):
        refs[r['kind']].append(info)
    if id in runtime or id=='M004_027':
        entries=[]
        for line in t.split('[n]'):
            line=readable(line)
            if not line:continue
            m=re.fullmatch(r'(.+?)\s+(\d+) Gamel',line);assert m,line
            entries.append(dict(label=m[1].strip(),gamel=int(m[2])))
        if id in runtime:assert [x['gamel'] for x in entries]==runtime[id]['prices_in_source_order']
        prices.append(dict(id=id,source_offset=info['source_offset'],evidence='Native selector in Mesen 2.2.1 and ROM readback' if id in runtime else 'ROM readback only',rows=entries))
for key,entries in refs.items():save(key+'.json',entries)
source_bytes=source.read_bytes()
def glyph_id(base, slot):
    start=base+2*slot
    pointer=int.from_bytes(source_bytes[start:start+2],'little')
    if pointer==0:return None
    assert pointer>=0x8000
    return f'G{((base & ~0x7fff) + (pointer & 0x7fff)):06X}'
matched=[]
for family,names,descs,count in [('Supplies',0x197c8,0x19e19,97),('Bard songs',0x1a5dd,0x1a62d,9),('Sorcery',0x1a98b,0x1ab97,41),('Spirit magic',0x1b13b,0x1b277,29),('Divine magic',0x1b703,0x1b967,26)]:
    for slot in range(count):
        name_id=glyph_id(names,slot);desc_id=glyph_id(descs,slot)
        if not name_id or not desc_id:continue
        if any(not built[k].strip() or not re.search('[A-Za-z]',built[k]) for k in (name_id,desc_id)):continue
        matched.append(dict(family=family,slot=slot,name=readable(built[name_id]),effect=readable(built[desc_id]),name_id=name_id,description_id=desc_id,name_pointer=hex(names+2*slot),description_pointer=hex(descs+2*slot)))
save('effects.json',matched)
film=json.loads((R/'reports/video_v23_validation.json').read_text('utf8'))
assert film['full_decode']=='PASS'
encounters=[]
for name_id,chapter in [('G020559','Fighting the Ogre'),('G020941','Facing a Manticore'),('G020A53','Forest Giants'),('G020842','Facing the Gladiator'),('G0207BB','The Goblin battle')]:
    span=next(c for c in film['chapters'] if c['chapter']==chapter)
    encounters.append(dict(name=built[name_id],name_id=name_id,source_offset=hex(records[name_id]['offset']),evidence='Mesen 2.2.1 arena capture on copied save',movie=film['name'],movie_sha256=film['sha256'],chapter=chapter,from_second=span['from_sec'],to_second=span['to_sec']))
save('encounters.json',encounters)
save('market.json',prices);save('preserved.json',excluded)
notes=D/'script';notes.mkdir(exist_ok=True)
blocks=[];n=1;size=0
def write_part():
    (notes/f'part{n:02}.md').write_text('\n'.join(blocks),encoding='utf8')
for table,entries in tables.items():
    body='## '+table+'\n\n'+'\n'.join(x['id']+' '+x['text'] for x in entries)+'\n'
    if blocks and size+len(body)>80000:
        write_part();n+=1;blocks=[];size=0
    blocks.append(body);size+=len(body)
write_part()
save('inventory.json',dict(rom_sha1=sha(rom),source_sha1=sha(source),total=len(master),published_text=sum(map(len,tables.values())),preserved=len(excluded),parts=n,table_counts={k:len(v) for k,v in tables.items()}))
print(len(tables),'tables;',n,'digest parts;',sum(len(p['rows']) for p in prices),'market entries')
