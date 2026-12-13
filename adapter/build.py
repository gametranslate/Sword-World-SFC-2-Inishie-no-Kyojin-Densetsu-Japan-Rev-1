"""Reproducible SW2 build from clean ROM + catalog. Unfinished builds are tests.

python -X utf8 adapter/build.py --roundtrip
python -X utf8 adapter/build.py --test --overrides analysis/prototype.tsv
python -X utf8 adapter/build.py
"""
from pathlib import Path
import argparse,hashlib,json,struct,subprocess,sys,zlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
import lean
from recon import a2o,o2a
from roundtrip import tokens
from codec import encode
from name_entry import GRID_ID,encode_grid,extended_table
from creation_ui import patch_rom
from field_ui import patch_rom as patch_field
EXPECTED='a90412a32828fdf02968bf7b1f2efd57453ef031'

def source():
    cfg=lean.load_cfg(ROOT)
    rom=(ROOT/cfg['clean_rom']).read_bytes()
    if hashlib.sha1(rom).hexdigest()!=EXPECTED:raise ValueError('Clean ROM identity mismatch')
    return rom

def build(args):
    clean=source();records=json.loads((ROOT/'data/records.json').read_text('utf8'))
    rows=lean.load_master(ROOT);byid={r['id']:r for r in rows}
    outdir=Path(args.out).resolve() if args.out else ROOT/('analysis/adapter_test' if args.test or args.roundtrip else 'build')
    outdir.mkdir(parents=True,exist_ok=True)
    if args.roundtrip:
        out=bytearray(clean)
        for r in records:
            if r.get('excluded'):continue
            nodes=r.get('nodes') or tokens(r['offset'],r['end'])
            payload=b''.join(bytes.fromhex(n['bytes']) for n in nodes)
            assert payload==clean[r['offset']:r['end']],r['id']
            out[r['offset']:r['end']]=payload
        assert out==clean
        report={'status':'PASS','scope':'All cataloged source records; storage round-trip, not completeness proof','records':sum(not r.get('excluded',False) for r in records),'sha1':hashlib.sha1(out).hexdigest(),'byte_differences':0}
        (outdir/'roundtrip.json').write_text(json.dumps(report,indent=2),'utf8')
        print(json.dumps(report));return
    if args.overrides:
        assert args.test,'Overrides require --test'
        for r in lean.read_tsv(Path(args.overrides)):
            assert r['id'] in byid,r['id']
            byid[r['id']]=dict(byid[r['id']],en=r['en'],status='done')
    pending=[r['id'] for r in byid.values() if r['status']=='todo' or not r['en']]
    if pending and not args.test:raise ValueError(f'{len(pending)} untranslated rows: production build refused')
    rom=bytearray(clean)+bytearray([255])*0x200000
    creation_changes=patch_rom(rom,clean)
    creation_changes.extend(patch_field(rom,clean))
    rom[0x7fd7]=12
    _,extra=extended_table()
    for index,raw in extra:
        pos=0x16d3d+index*2
        assert clean[pos:pos+2]=='\u3000'.encode('shift_jis')
        rom[pos:pos+2]=raw
    cursor=0x220000;maps={};manifest=[]
    for r in records:
        row=byid[r['id']]
        if r.get('excluded') or row['en'] in ('','=') or row['en']==r['jp']:continue
        if r['id']==GRID_ID:
            payload=encode_grid(row['en'])
            assert len(payload)==r['end']-r['offset']-1
            rom[r['offset']:r['offset']+len(payload)]=payload
            manifest.append({'id':r['id'],'source':r['offset'],'offset':r['offset'],'end':r['offset']+len(payload),'mode':'fixed indexed SJIS name grid','sha256':hashlib.sha256(payload).hexdigest()})
            continue
        term=clean[r['end']-1]
        if term not in (7,12,15):raise ValueError(('Terminator',r['id'],term))
        payload=encode(row['en'],term)
        if len(payload)>0x8000:raise ValueError('String exceeds one bank: '+r['id'])
        if cursor//0x8000!=(cursor+len(payload)-1)//0x8000:cursor=(cursor+0x7fff)&~0x7fff
        if cursor+len(payload)>0x3D8000:raise ValueError('Expanded text pool overlaps FE shift tables')
        rom[cursor:cursor+len(payload)]=payload
        src=o2a(r['offset']);dst=o2a(cursor)
        maps[src]=dst
        manifest.append({'id':r['id'],'source':r['offset'],'offset':cursor,'end':cursor+len(payload),'sha256':hashlib.sha256(payload).hexdigest()})
        cursor+=len(payload)
    # Each eight-byte directory entry stores a far table pointer and count.
    directory=bytearray(0x200);tabledata=bytearray();bank_tables=[]
    for bank in range(0x40):
        entries=sorted((src&0xffff,dst) for src,dst in maps.items() if src>>16==bank+0x80)
        if not entries:continue
        pos=0x208200+len(tabledata);size=8*len(entries)
        if pos//0x8000!=(pos+size-1)//0x8000:
            tabledata.extend(bytes([255])*((-pos)&0x7fff));pos=0x208200+len(tabledata)
        assert size<=0x8000
        address=o2a(pos)
        struct.pack_into('<IHH',directory,bank*8,address,len(entries),0)
        for src,dst in entries:tabledata.extend(struct.pack('<HHHH',src,dst&0xffff,dst>>16,0))
        bank_tables.append({'source_bank':bank+0x80,'offset':pos,'count':len(entries)})
    mapblob=directory+tabledata
    assert 0x208000+len(mapblob)<=0x220000,'Map overlaps text'
    # Asar LoROM incbin does not skip lower CPU half-banks. Insert map bytes
    # through Python; assembly only defines the directory address.
    rom[0x208000:0x208000+len(mapblob)]=mapblob
    (ROOT/'adapter/assets/pointer_map.bin').write_bytes(directory)
    path=outdir/'SwordWorld2-English.sfc';path.write_bytes(rom)
    assembled=subprocess.run([str(ROOT/'tools/runtime/asar/asar.exe'),'--no-title-check',str(ROOT/'adapter/patch.asm'),str(path)],capture_output=True,text=True)
    if assembled.returncode:
        raise RuntimeError(assembled.stdout+'\n'+assembled.stderr)
    built=bytearray(path.read_bytes())
    built[0x7fdc:0x7fe0]=bytes.fromhex('ffff0000')
    checksum=sum(built)&0xffff
    struct.pack_into('<HH',built,0x7fdc,checksum^0xffff,checksum)
    path.write_bytes(built)
    report={'test_only':bool(args.test),'untranslated':len(pending),'mapped_records':len(manifest),'map_tables':bank_tables,'text_pool_end':cursor,'source_sha1':EXPECTED,'output_sha1':hashlib.sha1(built).hexdigest(),'output_crc32':f'{zlib.crc32(built):08X}','records':manifest}
    (outdir/'allocation.json').write_text(json.dumps(report,indent=2),'utf8')
    (outdir/'creation_changes.json').write_text(json.dumps(creation_changes,indent=2),'utf8')
    print(json.dumps({k:v for k,v in report.items() if k not in ('records','map_tables')}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--test',action='store_true');p.add_argument('--roundtrip',action='store_true');p.add_argument('--overrides');p.add_argument('--out')
    build(p.parse_args())
