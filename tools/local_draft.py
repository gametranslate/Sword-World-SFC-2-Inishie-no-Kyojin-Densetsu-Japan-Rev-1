"""Local draft helper. Output is never automatically marked reviewed/done."""
from pathlib import Path
import os,sys,json,re,unicodedata,time
ROOT=Path(__file__).resolve().parents[1]
MODEL = Path(os.environ.get('SW2_DRAFT_MODEL', ROOT / 'models/sugoi-v4-ja-en-ct2-int8'))
DEPS = Path(os.environ.get('SW2_DRAFT_DEPS', ROOT / 'python_deps'))
DLL_HANDLES=[]
if os.name=='nt':
    bins=sorted({str(p.parent.resolve()) for p in (DEPS/'nvidia').rglob('*.dll')})
    os.environ['PATH']=os.pathsep.join(bins)+os.pathsep+os.environ['PATH']
    DLL_HANDLES=[os.add_dll_directory(p) for p in bins]
import ctranslate2,sentencepiece as spm
def normalize(s):
    return unicodedata.normalize('NFKC',s.replace('゛','\u3099').replace('゜','\u309a'))
def variant(s,voice=1):
    parts=re.split(r'(\[c(?:14|15|16|17|18)\])',s);out=[];mask=15
    for i,p in enumerate(parts):
        if re.fullmatch(r'\[c1[4-8]\]',p):
            v=int(p[2:4],16);new=15 if v==20 else 1<<(v-21)
            # Adjacent selectors form a union, not a replacement.
            prior=parts[i-1] if i else None
            if i>=2 and prior=='' and re.fullmatch(r'\[c1[5-8]\]',parts[i-2]) and v!=20:mask|=new
            else:mask=new
        elif mask&voice:out.append(p)
    return normalize(''.join(out))
def main():
    ja=spm.SentencePieceProcessor(model_file=str(MODEL/'spm.ja.nopretok.model'))
    en=spm.SentencePieceProcessor(model_file=str(MODEL/'spm.en.nopretok.model'))
    translator=ctranslate2.Translator(str(MODEL),device='cuda',compute_type='int8_float32')
    if '--all-main' in sys.argv:
        rows=json.loads((ROOT/'analysis/messages.json').read_text('utf8'))['records']
        terms=json.loads((ROOT/'data/term_seeds.json').read_text('utf8'))
        queries=set()
        for r in rows:
            s=variant(r['jp'])
            s=s.replace('[n]','' if '[wait]' in s else '[break]')
            for frag in re.split(r'\[[^]]+\]',s):
                if frag.strip():queries.add(frag.strip())
        cache_path=ROOT/'analysis/local_draft_cache.jsonl';cache={}
        if cache_path.exists():
            for ln in cache_path.read_text('utf8').splitlines():
                item=json.loads(ln);cache[item['jp']]=item
        pending=sorted(queries-cache.keys(),key=len);count=len(pending)
        print(json.dumps({'queries':len(queries),'cached':len(cache),'pending':count}),flush=True)
        def prep(s):
            for jp,en in sorted(terms.items(),key=lambda x:-len(x[0])):s=s.replace(jp,en)
            return s.replace('。','@').replace('.','@')
        start=time.monotonic()
        with cache_path.open('a',encoding='utf8') as f:
            for k in range(0,count,24):
                batch=pending[k:k+24]
                encoded=[ja.encode(prep(s),out_type=str) for s in batch]
                assert all(len(t)<384 for t in encoded),'Input too long: split explicitly'
                res=translator.translate_batch(encoded,beam_size=4,max_decoding_length=384,max_input_length=0,disable_unk=True)
                for s,r in zip(batch,res):
                    out=en.decode(r.hypotheses[0]).replace('@','.')
                    flags=[]
                    if len(r.hypotheses[0])>=384:flags.append('DECODE_LIMIT')
                    if re.search('[ぁ-んァ-ヶ一-龯]',out):flags.append('SOURCE_REMAINS')
                    item={'jp':s,'draft_en':out,'flags':flags,'provenance':'local sugoi-v4; UNREVIEWED'}
                    f.write(json.dumps(item,ensure_ascii=False)+'\n')
                f.flush()
                print(json.dumps({'done':min(k+24,count),'total':count,'seconds':round(time.monotonic()-start)}),flush=True)
        return
    tests=['あんたたち、冒険者か？ 何か仕事を探しているのかい。','毒にかかっています。魔晶石を使って精神力を回復します。','こちらはエレミアの盗賊ギルドです。ガメルが足りません。','手綱をすりかえた後は、鍛冶ギルドの倉庫に忍びこむつもりだったんだな。']
    t0=time.monotonic()
    rs=translator.translate_batch([ja.encode(s.replace('。','@'),out_type=str) for s in tests],beam_size=4,max_decoding_length=256,max_input_length=0)
    for s,r in zip(tests,rs):print(s,'=>',en.decode(r.hypotheses[0]).replace('@','.'))
    print('seconds',round(time.monotonic()-t0,2))
if __name__=='__main__':main()
