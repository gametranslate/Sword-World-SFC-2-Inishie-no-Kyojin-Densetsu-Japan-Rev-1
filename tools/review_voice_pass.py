"""Compact display for the ONE English scene pass; does not edit the catalog."""
from pathlib import Path
import sys,re,json,difflib
ROOT=Path(__file__).resolve().parents[1]
base=ROOT/'review/english_pass'
start,end=map(int,sys.argv[1:3])
seen={}
for number in range(1,end+1):
    if number>=start: print(f'--- CHUNK {number:02d} ---')
    for line in (base/f'{number:02d}.txt').read_text('utf8').splitlines():
        if not line.strip():continue
        id,text=line.split(' ',1)
        voices=text.split(' /VOICE/ ')
        if number>=start:
            if text in seen: print(f'{id} = {seen[text]}')
            else:
                print(id,voices[0])
                for index,voice in enumerate(voices[1:],2):
                    # Token diffs retain all changes, with the exact old/new phrases.
                    a=voices[0].split();b=voice.split();changes=[]
                    for tag,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
                        if tag!='equal':changes.append(' '.join(a[i:j])+' => '+' '.join(b[k:l]))
                    print(f' v{index}: '+' | '.join(changes))
        seen.setdefault(text,id)
