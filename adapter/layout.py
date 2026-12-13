"""SW2 layout: preserve all four voice streams and wrap at word boundaries."""
import re
PARTS=re.compile(r'(\[[^\[\]]*\])')
VOICE=re.compile(r'\[c1[4-8]\]')

def select(p,mask,adjacent):
    op=int(p[2:4],16)
    bit=15 if op==20 else 1<<(op-21)
    return (mask|bit if adjacent and op!=20 else bit),op!=20

def variants(s):
    if not VOICE.search(s):return [s]
    result=[]
    for voice in (1,2,4,8):
        mask=15;adjacent=False;out=[]
        for p in PARTS.split(s):
            if not p:continue
            if VOICE.fullmatch(p):mask,adjacent=select(p,mask,adjacent)
            else:
                if mask&voice:out.append(p)
                adjacent=False
        result.append(''.join(out))
    return result

def following_word(parts,start,mask,T):
    """Widths until the next space/control in each current voice.

    Look through selectors so shared punctuation remains attached to its
    word. Dynamic insertions are indivisible words with configured widths.
    """
    result=[0]*4;remaining=mask;adjacent=False
    for p in parts[start:]:
        if VOICE.fullmatch(p):
            mask,adjacent=select(p,mask,adjacent)
            continue
        adjacent=False
        active=remaining&mask
        if p.isspace() or (p.startswith('[') and not T.width(p)):
            remaining &= ~active
        else:
            for i in range(4):
                if active&(1<<i):result[i]+=T.width(p)
        if not remaining:break
    return result

def wrap(s,max_width,T):
    # A space stays in its original voice mask. Resolve the upcoming word
    # before deciding to replace that space with a newline; never insert a
    # newline inside a word split by voice selectors or before punctuation.
    parts=[p for p in re.split(r'(\[[^\[\]]*\]| +)',s) if p]
    mask=15;adjacent=False;widths=[0]*4;out=[]
    for pos,p in enumerate(parts):
        if VOICE.fullmatch(p):
            out.append(p);mask,adjacent=select(p,mask,adjacent)
            continue
        adjacent=False
        active=[i for i in range(4) if mask&(1<<i)]
        if p=='[n]' or p.startswith('[c03:') or p=='[c02]':
            out.append(p)
            for i in active:widths[i]=0
        elif p.isspace():
            upcoming=following_word(parts,pos+1,mask,T)
            if any(widths[i] and widths[i]+T.width(p)+upcoming[i]>max_width for i in active):
                out.append('[n]')
                for i in active:widths[i]=0
            else:
                out.append(p)
                for i in active:widths[i]+=T.width(p)
        else:
            out.append(p)
            for i in active:widths[i]+=T.width(p)
    return ''.join(out)
