"""Strict, dependency-free BPS replay, independent of Floating IPS creation.

Usage: python tools/apply_bps.py patch.bps clean.sfc SwordWorld2-English.sfc
"""
from pathlib import Path
import sys,struct,zlib

def apply(source,patch):
    if patch[:4]!=b'BPS1' or len(patch)<16:raise ValueError('Not a BPS patch')
    crc_source,crc_target,crc_patch=struct.unpack_from('<III',patch,len(patch)-12)
    if zlib.crc32(patch[:-4])!=crc_patch:raise ValueError('Patch CRC mismatch')
    if zlib.crc32(source)!=crc_source:raise ValueError('Wrong input ROM (CRC mismatch)')
    at=4
    def number():
        nonlocal at
        value=0;shift=1
        while True:
            if at>=len(patch)-12:raise ValueError('Truncated BPS integer')
            b=patch[at];at+=1;value+=(b&127)*shift
            if b&128:return value
            shift<<=7;value+=shift
            if shift>1<<63:raise ValueError('Invalid BPS integer')
    src_size=number();dst_size=number();meta_size=number();at+=meta_size
    if src_size!=len(source):raise ValueError('Wrong input ROM size')
    if dst_size>64*1024*1024 or at>len(patch)-12:raise ValueError('Invalid BPS sizes')
    out=bytearray();sr=tr=0
    while len(out)<dst_size:
        action=number();length=(action>>2)+1;kind=action&3
        if len(out)+length>dst_size:raise ValueError('BPS write exceeds output')
        if kind==0:
            pos=len(out)
            if pos+length>len(source):raise ValueError('SourceRead out of bounds')
            out.extend(source[pos:pos+length])
        elif kind==1:
            if at+length>len(patch)-12:raise ValueError('Truncated TargetRead')
            out.extend(patch[at:at+length]);at+=length
        else:
            delta=number();delta=-(delta>>1) if delta&1 else delta>>1
            if kind==2:
                sr+=delta
                if sr<0 or sr+length>len(source):raise ValueError('SourceCopy out of bounds')
                out.extend(source[sr:sr+length]);sr+=length
            else:
                tr+=delta
                if tr<0 or tr>=len(out):raise ValueError('TargetCopy out of bounds')
                for _ in range(length):out.append(out[tr]);tr+=1
    if at!=len(patch)-12:raise ValueError('Trailing BPS actions')
    if zlib.crc32(out)!=crc_target:raise ValueError('Output CRC mismatch')
    return bytes(out)

if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit(__doc__)
    patch,source,destination=map(Path,sys.argv[1:])
    if destination.resolve() in (source.resolve(),patch.resolve()):raise SystemExit('Output must be a separate file')
    try:
        result=apply(source.read_bytes(),patch.read_bytes())
        destination.write_bytes(result)
        print(f'PASS: {destination} ({len(result)} bytes, CRC32 {zlib.crc32(result):08X})')
    except (OSError,ValueError) as exc:raise SystemExit(str(exc))
