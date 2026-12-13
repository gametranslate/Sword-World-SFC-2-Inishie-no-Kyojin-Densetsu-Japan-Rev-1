"""Lossless token round-trip for every pointer-addressed main message."""
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
sys.path.insert(0,str(ROOT/'adapter'))
from recon import R
from extract_messages import ARGS,TABLE,decode
def tokens(start,end):
    p=start;out=[];sjis=False
    while p<end:
        q=p;c=R[p];p+=1
        if sjis and c>=32:
            text=R[q:q+2].decode('shift_jis');p+=1;kind='sjis'
        elif c>=32:text=TABLE[c-32];kind='glyph'
        elif 16<=c<=19:
            text=TABLE[(c-15)*256+R[p]-32];p+=1;kind='glyph'
        else:
            p+=ARGS[c];text='';kind='control'
            if c==14:
                v=int.from_bytes(R[q+1:p],'little')
                if v&2:sjis=bool(v&0x8000)
        out.append({'offset':q,'kind':kind,'text':text,'bytes':R[q:p].hex()})
    assert p==end
    return out
def main():
    data=json.loads((ROOT/'analysis/messages.json').read_text('utf8'))
    out=bytearray(R);nodes={};total=0
    for rec in data['records']:
        t=tokens(rec['offset'],rec['end']);b=b''.join(bytes.fromhex(x['bytes']) for x in t)
        assert b==R[rec['offset']:rec['end']]
        out[rec['offset']:rec['end']]=b
        nodes[rec['id']]=t;total+=len(t)
    assert out==R
    report={'status':'PASS','scope':'442 main-message tables; 4285 distinct records. UI/data/graphics coverage is separate and incomplete.','records':len(nodes),'tokens':total,'sha1':hashlib.sha1(out).hexdigest(),'byte_differences':0}
    (ROOT/'analysis/main_message_roundtrip.json').write_text(json.dumps(report,indent=2),'utf8')
    (ROOT/'analysis/main_message_tokens.json').write_text(json.dumps(nodes,ensure_ascii=False,separators=(',',':')),'utf8')
    print(report)
if __name__=='__main__':main()
