"""Conservative Shift-JIS text-span catalog; hypotheses kept separate."""
from pathlib import Path
import json,sys,collections,re
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from recon import R,sj,o2a
def main():
    spans=[];p=0
    while p<0x80000:
        q=p;s=''
        while p<0x80000 and (c:=sj(p)) is not None:
            s+=c;p+=2
        if s:
            spans.append({'offset':q,'end':p,'jp':s,'before':R[max(0,q-8):q].hex(),'after':R[p:p+8].hex()})
        p=max(p,q+1)
    good=[];sus=[]
    for t in spans:
        p=t['offset'];s=t['jp']
        if 0x16d3d<=p<0x1763d or 0x7fc0<=p<0x8000:continue
        # Only candidates terminating at an actual text command and containing
        # hiragana, katakana, or kanji. Latin symbol/code false positives go to review.
        if R[t['end']]<=0x19 and re.search('[ぁ-んァ-ヶ一-龯]',s):
            good.append(t)
        elif len(s)>=3 and re.search('[ぁ-んァ-ヶ]',s):sus.append(t)
    (ROOT/'analysis/ui_spans.json').write_text(json.dumps(good,ensure_ascii=False,indent=2),'utf8')
    (ROOT/'analysis/ui_suspects.json').write_text(json.dumps(sus,ensure_ascii=False,indent=2),'utf8')
    (ROOT/'analysis/ui_spans.tsv').write_text('offset\tjp\tbefore\tafter\n'+''.join(f'{x["offset"]:06X}\t{x["jp"]}\t{x["before"]}\t{x["after"]}\n' for x in good),'utf8')
    print('candidate spans',len(good),'characters',sum(len(x['jp']) for x in good),'suspects',len(sus))
if __name__=='__main__':main()
