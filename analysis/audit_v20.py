"""Read-only audit views, explicit review ledger and guarded TSV preparation."""
from pathlib import Path
import csv,hashlib,json,re,sys,unicodedata,collections,difflib,shutil
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'adapter'),str(R/'tools')]
import layout,lean
A=R/'audit/v20'; A.mkdir(exist_ok=True)
def rows():return lean.load_master(R)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):
    s=s.replace('゛','\u3099').replace('゜','\u309a')
    s=unicodedata.normalize('NFKC',s)
    s=re.sub(r'\[n\]',' ',s)
    s=re.sub(r'\[(?:wait|c02|c03:[^\]]*)\]',' / ',s)
    return re.sub(r' +',' ',s).strip()
def views(s):return list(dict.fromkeys(norm(v) for v in layout.variants(s)))
def compact(v):
    out=[v[0]]
    for n,t in enumerate(v[1:],2):
        a=v[0].split();b=t.split();diff=[]
        for tag,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
            if tag!='equal':diff.append(' '.join(a[i:j])+' => '+' '.join(b[k:l]))
        d='; '.join(diff)
        out.append(f'  variant{n}: '+(d if len(d)<len(t) else t))
    return '\n'.join(out)
def init():
    b=R/'analysis/v20_baseline';b.mkdir(exist_ok=True)
    src=['data/master.tsv','data/glossary.tsv','CHECKPOINT_ACTIVE.md','tools/release.py','SwordWorld2-English.sfc','build/SwordWorld2-English.sfc','reports/runtime_validation.json']
    manifest={}
    for rel in src:
        p=R/rel;dest=b/rel;dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists():shutil.copyfile(p,dest)
        manifest[rel]=dict(sha256=sha(dest),bytes=dest.stat().st_size)
    cfg=lean.load_cfg(R);clean=R/cfg['clean_rom']
    assert hashlib.sha1(clean.read_bytes()).hexdigest()==cfg['clean_rom_sha1']
    save=(Path.home()/'Documents/MesenCE/Saves/SwordWorld2-English.srm')
    for name,p in [('clean',clean),('live_save',save)]:
        manifest[name]=dict(path=str(p),sha256=sha(p),sha1=hashlib.sha1(p.read_bytes()).hexdigest())
    (b/'protected.json').write_text(json.dumps(manifest,indent=2),'utf8')
    export(1)
def export(p):
    rr=rows();seen={};entries=[];dups={};keep=[]
    for row in rr:
        j=views(row['jp']);e=views(row['jp'] if row['en']=='=' else row['en'])
        key=(tuple(j),tuple(e)) if p==1 else tuple(e)
        if key in seen:
            dups[row['id']]=seen[key];continue
        seen[key]=row['id']
        if row['en']=='=' and not re.search('[\u3040-\u30ff\u3400-\u9fff\uff66-\uff9f]',row['jp']):
            keep.append(row['id']);continue
        head=f"{row['id']} {row['scene']} {row['kind']}"
        text=head+'\n'+('J '+compact(j)+'\nE ' if p==1 else '')+compact(e)
        entries.append((row['id'],text))
    chunks=[];current=[];size=0
    for id,t in entries:
        if size+len(t)>19000 and current:chunks.append(current);current=[];size=0
        current.append((id,t));size+=len(t)
    if current:chunks.append(current)
    folder=A/f'pass{p}';folder.mkdir(exist_ok=True)
    for i,c in enumerate(chunks,1):
        (folder/f'{i:02}.txt').write_text('\n'.join(t for _,t in c)+'\n','utf8')
    manifest=dict(pass_number=p,master_sha256=sha(R/'data/master.tsv'),rows=len(rr),unique_entries=len(entries),symbol_keep_ids=keep,duplicate_of=dups,chunks={str(i):[id for id,_ in c] for i,c in enumerate(chunks,1)})
    (folder/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),'utf8')
    print(json.dumps({k:v for k,v in manifest.items() if k not in ('symbol_keep_ids','duplicate_of','chunks')},ensure_ascii=False), 'chunks',len(chunks),'duplicates',len(dups),'symbol_keep',len(keep))
def mark(p,nums,note):
    f=A/'ledger.json';d=json.loads(f.read_text('utf8')) if f.exists() else {}
    m=json.loads((A/f'pass{p}/manifest.json').read_text('utf8'))
    assert m['master_sha256']==sha(R/'data/master.tsv'),'Audit source changed'
    for n in nums:
        path=A/f'pass{p}/{n:02}.txt';assert str(n) in m['chunks']
        d[f'p{p}/{n:02}']=dict(sha256=sha(path),ids=m['chunks'][str(n)],note=note)
    f.write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
    print('Reviewed',p,nums)
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='init':init()
    elif cmd=='export':export(int(sys.argv[2]))
    elif cmd=='read':
        print((A/f'pass{sys.argv[2]}/{int(sys.argv[3]):02}.txt').read_text('utf8'))
    elif cmd=='mark':mark(int(sys.argv[2]),[int(x) for x in sys.argv[3].split(',')],sys.argv[4])
