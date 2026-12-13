"""One-command reproducible QA build, BPS creation, independent replay and rebuild."""
from pathlib import Path
import sys,subprocess,json,hashlib,zlib,struct,tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'adapter')]
import lean
from apply_bps import apply
from name_entry import extended_table
from creation_ui import owned_ranges
from field_ui import owned_ranges as field_ranges
VERSION='v0.24-glossary-humanQA'
def run(*args):
    p=subprocess.run(list(map(str,args)),cwd=ROOT,capture_output=True,text=True,encoding='utf8')
    if p.returncode:raise RuntimeError(p.stdout+'\n'+p.stderr)
    print(p.stdout.strip())
def py(*args):run(sys.executable,'-X','utf8',*args)
def info(data):
    return dict(size=len(data),sha1=hashlib.sha1(data).hexdigest(),crc32=f'{zlib.crc32(data):08X}')
def main():
    from setup_runtime import ensure
    tool_versions=ensure()
    cfg=lean.load_cfg(ROOT);source=ROOT/cfg['clean_rom'];clean=source.read_bytes()
    assert info(clean)['sha1']==cfg['clean_rom_sha1']
    assert info(clean)['crc32']==cfg['clean_rom_crc32']
    rows=lean.load_master(ROOT)
    assert all(r['status'] in ('done','keep') and r['en'] for r in rows)
    assert json.loads((ROOT/'review/english_pass/ledger.json').read_text('utf8'))['completed']==list(range(1,25))
    py('tools/lean.py','check','--all')
    assert not any(r['severity']=='BLOCK' for r in lean.read_tsv(ROOT/'audit/issues_all.tsv'))
    py('adapter/build.py','--roundtrip','--out','build')
    py('adapter/build.py')
    py('adapter/readback.py',cfg['build_rom'])
    py('tools/lean.py','readback','build/readback.tsv')
    py('tests/test_sw2_layout.py')
    py('tests/test_font_assets.py')
    py('tests/test_fast_fe.py')
    py('tests/test_options_ui.py')
    py('tests/test_numeric_controls.py')
    py('tests/test_creation_bounds.py')
    py('tests/test_field_ui.py')
    py('tests/test_status_help.py')
    py('tests/test_town_ui.py')
    py('tests/test_history_bounds.py')
    py('tests/test_presentation_v19.py')
    built=(ROOT/cfg['build_rom']).read_bytes()
    assert len(built)==0x400000 and built[0x7fd5]==0x30 and built[0x7fd7]==12 and built[0x7fd8]==6
    complement,checksum=struct.unpack_from('<HH',built,0x7fdc)
    assert complement^checksum==65535 and sum(built)&65535==checksum
    owned=[(0x4e,0x52),(0x1140,0x1144),(0x7fd7,0x7fd9),(0x7fdc,0x7fe0),(0x10a15,0x10a1d),
           (0x16a9c,0x16aa2),(0x16058,0x1605e),(0x16568,0x1656d),
           (0x15fba,0x15fbe),(0x17a76,0x17a7a),(0x3a6a1,0x3a8b1),
           (0x176ee,0x176f2),(0x3a02e,0x3a033),
           (0x43ef6,0x43f16),(0x43f79,0x43f8b),(0x43f94,0x43fa2),(0x43faf,0x43fbd),
           (0x200000,0x208000),(0x208000,0x220000),(0x220000,0x400000)]
    for index,raw in extended_table()[1]:owned.append((0x16d3d+index*2,0x16d3d+index*2+2))
    owned.extend(owned_ranges())
    owned.extend(field_ranges())
    illegal=[i for i,(a,b) in enumerate(zip(clean,built)) if a!=b and not any(s<=i<e for s,e in owned)]
    assert not illegal,[hex(i) for i in illegal[:20]]
    patch=ROOT/f'build/SwordWorld2-English-{VERSION}.bps'
    flips=ROOT/'tools/runtime/flips/flips.exe'
    run(flips,'--create','--bps','--exact',source,ROOT/cfg['build_rom'],patch)
    replay=apply(clean,patch.read_bytes());assert replay==built
    with tempfile.TemporaryDirectory(prefix='sw2-release-',dir=ROOT/'analysis') as tmp:
        tmp=Path(tmp)
        run(flips,'--apply','--exact',patch,source,tmp/'replayed.sfc')
        assert (tmp/'replayed.sfc').read_bytes()==built
        wrong=bytearray(clean);wrong[0]^=1
        try:apply(wrong,patch.read_bytes())
        except ValueError as e:assert 'Wrong input ROM' in str(e)
        else:raise AssertionError('Wrong ROM accepted by Python replay')
        (tmp/'wrong.sfc').write_bytes(wrong)
        p=subprocess.run([str(flips),'--apply','--exact',str(patch),str(tmp/'wrong.sfc'),str(tmp/'rejected.sfc')],capture_output=True)
        assert p.returncode!=0 and not (tmp/'rejected.sfc').exists()
        py('adapter/build.py','--out',tmp/'rebuild')
        assert (tmp/'rebuild/SwordWorld2-English.sfc').read_bytes()==built
        second=tmp/'repeat.bps'
        run(flips,'--create','--bps','--exact',source,tmp/'rebuild/SwordWorld2-English.sfc',second)
        assert second.read_bytes()==patch.read_bytes()
    report=dict(version=VERSION,clean=info(clean),output=info(built),patch=info(patch.read_bytes()),
        checks=dict(catalog_block=0,source_roundtrip='PASS',readback='PASS',allocation='PASS',
          snes_header='PASS',python_replay='PASS',flips_replay='PASS',wrong_rom_rejected_both='PASS',
          fresh_build_identical='PASS',patch_rebuild_identical='PASS'),
        owned_ranges=[[f'{s:06X}',f'{e:06X}'] for s,e in owned],catalog_rows=len(rows),tools=tool_versions)
    (ROOT/'build/binary_validation.json').write_text(json.dumps(report,indent=2),'utf8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
