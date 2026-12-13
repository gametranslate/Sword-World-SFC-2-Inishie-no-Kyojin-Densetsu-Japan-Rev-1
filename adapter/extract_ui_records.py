from pathlib import Path
import sys,json,re,collections
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
sys.path.insert(0,str(ROOT/'adapter'))
from recon import R,sj
from extract_messages import ARGS,TABLE

# Short fragments omitted by the initial >=3-character scan. Reviewed against
# surrounding commands, direct callers, or contiguous label pointer tables.
SHORT_STARTS=[
 0x0cec8,0x12724,0x136bd,0x14a2b,0x14abf,
 0x18292,0x182ad,0x182c8,0x182e7,0x19d54,0x1a1df,
 0x1a28c,0x1a29e,0x1a2ae,0x1c10b,0x1d00f,
 0x1e319,0x1e32b,0x1e33d,0x1e34f,0x21f9c,0x21fef,
 0x24045,0x24aee,0x24b87,0x24bcf,0x24bd4,
 0x25253,0x253ca,0x2544c,0x25476,0x254ce,0x254f6,0x2551b,
 0x257a0,0x258da,0x25939,0x25add,0x26072,0x260a5,0x260d6,
 0x31f93,0x31f98,0x31f9d,0x31fc6,0x3aafe,
 0x3af84,0x3b4d2,0x3b4e0,0x3b4e5,0x3b4ea,0x3b503,0x3b508,
 0x4b44a,0x6cd0f,0x6e144,0x6e240,0x6e319,0x6e42e,0x6e4d7,
 0x6f813,0x6f87c,0x6f88b,0x6f89a,0x6f8a9,0x6fa83,0x6fb32,0x6fb38,
 0x7cbf8,0x7cc11,0x7cc2a,0x7cc43,0x7cc59,0x7eba1,0x7ebc1,
 0x7fdb1,0x7fdf2,
]
def parse(p, initial_sjis=True):
    start=p;text=[];nodes=[];cchars=0;sjis=initial_sjis;large=True
    while p<min(start+4096,0x80000):
        q=p;c=R[p];p+=1
        if c>=32 and sjis:
            ch=sj(q)
            if ch is None:raise ValueError('invalid SJIS')
            if not ('\u2000'<=ch<='\u9fff' or '\uff01'<=ch<='\uff5e' or ch in '−×＆ｋｒｉｄｍａｔ'):
                raise ValueError('non-game symbol')
            p+=1;text.append(ch);cchars+=1;kind='sjis'
        elif c>=32:
            text.append(f'[g{c:02X}]' if not large and c>=0xED else TABLE[c-32]);kind='glyph'
        elif 16<=c<=19:
            if sjis:raise ValueError('unexpected native glyph')
            text.append(TABLE[(c-15)*256+R[p]-32]);p+=1;kind='glyph'
        else:
            if c in [26,27,28,29,30,31]:raise ValueError('unexpected command')
            n=ARGS[c];args=R[p:p+n];p+=n;kind='control'
            if c in (7,12,15):
                nodes.append({'offset':q,'kind':kind,'text':'','bytes':R[q:p].hex()})
                return ''.join(text),p,nodes
            if c==4:text.append('[n]')
            elif c==13:text.append('[wait]')
            else:text.append(f'[c{c:02X}'+(':'+args.hex().upper() if args else '')+']')
            if c==14:
                v=int.from_bytes(args,'little')
                if v&2:sjis=bool(v&0x8000)
                if v&1:large=bool(v&0x8000)
        nodes.append({'offset':q,'kind':kind,'text':text[-1],'bytes':R[q:p].hex()})
    raise ValueError('unterminated')
def main():
    spans=json.loads((ROOT/'analysis/ui_spans.json').read_text('utf8'))
    records=[];reject=[];end=0
    for span in spans:
        p=span['offset']
        if p<end:continue
        if len(span['jp'])<3:continue
        original_p=p
        if p==0x389e7:continue # map/event structure, not a text-reader source
        if p==0xee5b:p=0xee61 # four-pointer shop greeting table starts at EE59
        if p==0x6fceb:p=0x6fcf1 # four-pointer mercenary menu table
        if p==0x24bbf:p=0x24bc1  # six-word attribute-name table ends here
        # Scanner may decode the tail of JSL $82DFF8 + RTS as fullwidth A.
        # The verified LDA immediate caller targets the following actual text.
        if R[max(0,p-3):p+2]==bytes.fromhex('22f8df8260'):
            target=(p&0x7fff)+0x8002
            pattern=bytes([0xa9,target&255,target>>8,0x85,0xa1])
            assert pattern in R[max(0,p-24):p],hex(p)
            p+=2
        try:s,e,nodes=parse(p)
        except ValueError as ex:
            reject.append({'offset':p,'jp':span['jp'],'reason':str(ex)});continue
        records.append({'id':f'U{original_p:06X}','scene':f'UI_{p//0x8000:02X}','speaker':'','kind':'menu','jp':s,'en':'','status':'todo','note':'','offset':p,'end':e,'encoding':'sjis','nodes':nodes})
        end=e
    # Include short isolated labels in the proven contiguous location table.
    for span in spans:
        p=span['offset']
        if not 0xa000<=p<0xa620:continue
        if any(r['offset']<=p<r['end'] for r in records):continue
        try:s,e,nodes=parse(p)
        except ValueError:continue
        records.append({'id':f'U{p:06X}','scene':'UI_01','speaker':'','kind':'location','jp':s,'en':'','status':'todo','note':'','offset':p,'end':e,'encoding':'sjis','nodes':nodes})
    for p in SHORT_STARTS:
        if any(r['offset']==p for r in records):continue
        s,e,nodes=parse(p)
        records.append({'id':f'U{p:06X}','scene':f'UI_{p//0x8000:02X}','speaker':'','kind':'battle' if p>=0x6c000 else 'menu','jp':s,'en':'','status':'todo','note':'','offset':p,'end':e,'encoding':'sjis','nodes':nodes})
    records.sort(key=lambda x:x['offset'])
    (ROOT/'analysis/ui_records.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),'utf8')
    (ROOT/'analysis/ui_rejects.json').write_text(json.dumps(reject,ensure_ascii=False,indent=2),'utf8')
    (ROOT/'analysis/ui_records.tsv').write_text('id\tjp\n'+''.join(f'{x["id"]}\t{x["jp"]}\n' for x in records),'utf8')
    print('UI record candidates',len(records),'text chars',sum(len(r['jp']) for r in records),'rejected',len(reject))
if __name__=='__main__':main()
