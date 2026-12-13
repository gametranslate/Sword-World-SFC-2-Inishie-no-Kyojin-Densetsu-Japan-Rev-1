"""SW2 text codec; source and FE escapes share the original control grammar."""
import re
from extract_messages import ARGS,TABLE
from ui_icons import ICON_BYTES
TOKEN=re.compile(r'(\[[^\[\]]*\])')

def encode(text,terminator=15):
    result=bytearray()
    for part in TOKEN.split(text):
        if not part:continue
        if part in ICON_BYTES:result.extend(ICON_BYTES[part])
        elif part=='[n]':result.append(4)
        elif part=='[wait]':result.append(13)
        elif re.fullmatch(r'\[g(?:E[D-F]|F[0-9A-F])\]',part):result.append(int(part[2:4],16))
        elif part.startswith('[c'):
            m=re.fullmatch(r'\[c([0-9A-F]{2})(?::([0-9A-F]+))?\]',part)
            if not m:raise ValueError('Unknown control '+part)
            op=int(m[1],16);args=bytes.fromhex(m[2] or '')
            if op not in ARGS or len(args)!=ARGS[op]:raise ValueError('Invalid control '+part)
            result.append(op);result.extend(args)
        elif part.startswith('['):raise ValueError('Unknown token '+part)
        else:
            for c in part:
                if not 32<=ord(c)<=126:raise ValueError('Unsupported English character '+repr(c))
                result.extend((0x13,ord(c)+0x60))
    result.append(terminator)
    return bytes(result)

def read_built(rom,offset,initial_sjis=False):
    p=offset;sjis=initial_sjis;large=True;out=[]
    while p<min(offset+32768,len(rom)):
        op=rom[p];p+=1
        icon=next((t for t,b in ICON_BYTES.items() if rom[p-1:p-1+len(b)]==b),None)
        if icon:
            out.append(icon);p+=len(ICON_BYTES[icon])-1
        elif op==0x13 and 0x80<=rom[p]<=0xde:
            out.append(chr(rom[p]-0x60));p+=1
        elif op in (7,12,15):return ''.join(out),p
        elif sjis and op>=32:
            out.append(rom[p-1:p+1].decode('shift_jis'));p+=1
        elif op>=32:out.append(f'[g{op:02X}]' if not large and op>=0xED else TABLE[op-32])
        elif 16<=op<=19:
            out.append(TABLE[(op-15)*256+rom[p]-32]);p+=1
        else:
            args=rom[p:p+ARGS[op]];p+=ARGS[op]
            if op==4:out.append('[n]')
            elif op==13:out.append('[wait]')
            else:out.append(f'[c{op:02X}'+(':'+args.hex().upper() if args else '')+']')
            if op==14:
                v=int.from_bytes(args,'little')
                if v&2:sjis=bool(v&0x8000)
                if v&1:large=bool(v&0x8000)
    raise ValueError(f'Unterminated built string at {offset:06X}')
