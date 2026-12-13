"""Extend Lean's handoff with rebuild dependencies, then test the extracted ZIP.

Run after tools/release.py and the human-QA report are current.
No ROM/save/state is shipped. The clean ROM is supplied only to the isolated
local rebuild after extraction. This script does not modify master translations.
"""
from pathlib import Path
import datetime,hashlib,json,shutil,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import lean
from release import VERSION

FONT_BINS={'fe_widths.bin','fe_white_shadow.bin','fe_small_white_shadow.bin',
           'fe_shift_mask.bin','fe_shift_bits.bin','fe_shift_right.bin','fe_sjis_ascii.bin','fe_native_ascii.bin','fe_fixed_digits.bin','fe_fixed_ui.bin','pointer_map.bin'}

def run(root,*args):
    p=subprocess.run([sys.executable,'-X','utf8',*args],cwd=root,capture_output=True,text=True,encoding='utf8')
    if p.returncode:raise RuntimeError(p.stdout+'\n'+p.stderr)
    return p.stdout

def main():
    cfg=lean.load_cfg(ROOT)
    validation=json.loads((ROOT/'build/binary_validation.json').read_text('utf8'))
    runtime=json.loads((ROOT/'reports/runtime_validation.json').read_text('utf8'))
    assert runtime['release_sha1']==validation['output']['sha1'],'QA report is stale'
    for key,rel in [('clean',cfg['clean_rom']),('output',cfg['build_rom']),
                    ('patch',f'build/SwordWorld2-English-{VERSION}.bps')]:
        assert hashlib.sha1((ROOT/rel).read_bytes()).hexdigest()==validation[key]['sha1']
    assert not any(r['severity']=='BLOCK' for r in lean.read_tsv(ROOT/'audit/issues_all.tsv'))
    print(run(ROOT,'tools/lean.py','check','--all').strip(),flush=True)
    print(run(ROOT,'tools/lean.py','handoff').strip(),flush=True)
    base=max((ROOT/'handoff').glob('handoff_swordworld-sfc2-en_*.zip'),key=lambda p:p.stat().st_mtime_ns)
    with zipfile.ZipFile(base) as z:
        entries={i.filename.replace('\\','/'):z.read(i) for i in z.infolist()}
    # Lean's configured build/ directory also holds historical releases.
    # Ship only the current patch so its identity cannot be mistaken.
    for rel in list(entries):
        if Path(rel).suffix.lower() in {'.bps','.ips','.xdelta','.ppf'} and rel!=f'build/SwordWorld2-English-{VERSION}.bps':
            del entries[rel]
    def add(rel):
        p=ROOT/rel
        assert p.is_file(),rel
        entries[rel]=p.read_bytes()
    for rel in ['README_VI.md','CREDITS.md','docs/TECH_GUIDE.md','docs/HANDOFF_SPEC.md','docs/REBUILD.md',
                'data/records.json','data/direct_sources.json','review/english_pass/ledger.json',
                'analysis/TECH_NOTES.md','analysis/source_coverage.md','analysis/source_graphics_inventory.json',
                'analysis/font_fe.json','analysis/voice_runtime_report.md',
                'build/binary_validation.json','build/allocation.json','build/toolchain.json',
                'build/roundtrip.json','build/readback.tsv',f'reports/REPORT_{VERSION}.md',
                'build/creation_changes.json',
                'reports/runtime_validation.json','reports/HUMAN_QA.md']:
        add(rel)
    for name in ['lean','release','setup_runtime','apply_bps','recon','extract','font_fe','probe','package_handoff','dis65816','finalize_status_help_v10']:
        add('tools/'+name+'.py')
    for p in sorted((ROOT/'tests').glob('test_*.py')):add(p.relative_to(ROOT).as_posix())
    for name in FONT_BINS:add('adapter/assets/'+name)
    for name in ['font.json','font_meta.json','README_FOR_AI.md','font_tileset_256x256_indexed.png']:
        add('assets/FE5_LilManster_DialogueFont/'+name)
    for p in sorted((ROOT/'audit').glob('*.json')):add(p.relative_to(ROOT).as_posix())
    for name in ['voice_fixes','voice_spacing_fixes','glossary_release','runtime_layout','duplicate_selector_fixes','creation_ui_fixes','creation_skill_alignment','creation_v03_fixes','creation_v03_skill_rows','creation_v03_manual_spacing','creation_v03_formula_alignment','creation_v03_money_alias']:
        add('audit/'+name+'.tsv')
    add('audit/creation_v03_dynamic_levels.tsv')
    add('audit/creation_v03_money_skip_background.tsv')
    add('audit/creation_v04_layout.tsv')
    add('audit/creation_v04_alignment.tsv')
    add('audit/header_v05_alignment.tsv')
    add('audit/header_v05_slot_prompts.tsv')
    add('audit/header_v05_slot_fill.tsv')
    add('audit/header_v05_return_clear.tsv')
    add('audit/creation_v06_layout.tsv')
    add('audit/creation_v06_cell_border.tsv')
    add('audit/creation_v06_record_height.tsv')
    for name in ['field_v07_layout','field_v07_submenus','field_v07_options',
                 'field_v07_options_control','field_v07_status_bounds','field_v07_equipment_gap']:
        add('audit/'+name+'.tsv')
    for name in ['field_v09_status_fe','field_v09_status_page2','field_v09_equipment_details','field_v09_equipment_overview']:
        add('audit/'+name+'.tsv')
    for name in ['field_v10_status_help','field_v10_help_wrap','field_v10_stat_inset']:
        add('audit/'+name+'.tsv')
    add('audit/field_v11_options.tsv')
    add('audit/field_v11_options_followup.tsv')
    add('audit/field_v11_speed_copy.tsv')
    add('tools/finalize_options_v11.py')
    add('audit/field_v12_layout.tsv')
    add('audit/field_v12_allocations.tsv')
    add('audit/field_v12_level_gutter.tsv')
    add('tools/finalize_town_v12.py')
    add('audit/field_v13_text.tsv')
    add('audit/field_v13_notes.tsv')
    add('tools/finalize_field_v13.py')
    add('reports/field_v13_wrap.json')
    for name in ['field_v16','field_v16_alignment','field_v16_margins']:
        add('audit/'+name+'.tsv')
    for name in ['field_v17','field_v17_units','field_v17_enhance','field_v17_sell']:
        add('audit/'+name+'.tsv')
    add('tools/catalog_v17.py')
    add('reports/AUDIT_v20.md')
    add('reports/AUDIT_v21.md')
    for p in sorted((ROOT/'audit/v21').rglob('*')):
        if p.is_file() and p.suffix in {'.tsv','.json','.txt','.md'}:
            add(p.relative_to(ROOT).as_posix())
    for p in sorted((ROOT/'audit/v20').rglob('*')):
        if p.is_file() and p.suffix in {'.tsv','.json','.txt'}:
            add(p.relative_to(ROOT).as_posix())
    # Evidence comes from an explicit reviewed list, never an analysis/ wildcard.
    for rel in runtime['evidence_files']:add(rel)
    info=json.loads(entries['handoff_info.json'])
    info['patch']=[p for p in info['patch'] if Path(p['path']).name==f'SwordWorld2-English-{VERSION}.bps']
    info.update(release_stage='human QA candidate',coverage_note='100% retained catalog; exhaustive game-source coverage unproven',
                rebuild_entrypoint='python -X utf8 tools/release.py',runtime_report=f'reports/REPORT_{VERSION}.md')
    info['adapter_skipped']=[p for p in info.get('adapter_skipped',[]) if p.replace('\\','/') not in entries]
    entries['handoff_info.json']=json.dumps(info,ensure_ascii=False,indent=2).encode('utf8')
    # BIN is permitted only for the named generated font/directory assets.
    for rel,data in entries.items():
        p=Path(rel)
        assert not p.is_absolute() and '..' not in p.parts
        assert 'runtime' not in p.parts and '__pycache__' not in p.parts
        if p.suffix.lower()=='.md':
            data.decode('utf8') # Markdown documentation, not a Mega Drive image.
        elif p.suffix.lower() in lean.ROM_EXT:
            assert rel.startswith('adapter/assets/') and p.name in FONT_BINS,rel
            assert len(data)<=(32768 if p.name in {'fe_shift_mask.bin','fe_shift_bits.bin','fe_shift_right.bin'} else 4096),rel
        assert hashlib.sha1(data).hexdigest() not in {validation['clean']['sha1'],validation['output']['sha1']},rel
    target=ROOT/f'handoff/SwordWorld2-English-{VERSION}.zip'
    candidate=ROOT/f'handoff/SwordWorld2-English-{VERSION}.pending.zip'
    def write_zip(path,items):
        with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            for rel,data in sorted(items.items()):z.writestr(rel,data)
        with zipfile.ZipFile(path) as z:assert z.testzip() is None
        assert path.stat().st_size<30*1024*1024
    write_zip(candidate,entries)
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    stage=ROOT/'analysis'/('package_rebuild_'+stamp)
    assert stage.resolve().is_relative_to((ROOT/'analysis').resolve()) and not stage.exists()
    stage.mkdir()
    with zipfile.ZipFile(candidate) as z:z.extractall(stage)
    clean_dest=stage/cfg['clean_rom'];clean_dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(ROOT/cfg['clean_rom'],clean_dest)
    assert not (stage/'tools/runtime').exists(),'Bootstrap test must start without installed build tools'
    print('Extracted-package rebuild and clean tool bootstrap running...',flush=True)
    result=run(stage,'tools/release.py')
    (ROOT/'reports/package_rebuild.log').write_text(result,'utf8')
    extracted=json.loads((stage/'build/binary_validation.json').read_text('utf8'))
    assert extracted['output']==validation['output'] and extracted['patch']==validation['patch']
    assert (stage/cfg['build_rom']).read_bytes()==(ROOT/cfg['build_rom']).read_bytes()
    assert (stage/f'build/SwordWorld2-English-{VERSION}.bps').read_bytes()==entries[f'build/SwordWorld2-English-{VERSION}.bps']
    extraction=run(stage,'tools/extract.py')
    assert (stage/'data/master.tsv').read_bytes()==entries['data/master.tsv']
    proof=dict(status='PASS',extract_zip_crc='PASS',fresh_tool_download='PASS',
               extracted_release_command='PASS',rom_identical='PASS',bps_identical='PASS',
               source_reextract=extraction.strip(),master_unchanged=True,
               output=extracted['output'],patch=extracted['patch'],toolchain=extracted['tools'],
               scope='The candidate ZIP was extracted; only the separately supplied clean ROM was added. Final additions are this proof, its log and the file manifest.')
    (ROOT/'reports/package_validation.json').write_text(json.dumps(proof,indent=2),'utf8')
    add('reports/package_validation.json');add('reports/package_rebuild.log')
    manifest={name:dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest()) for name,data in sorted(entries.items())}
    entries['SHA256SUMS.json']=json.dumps(manifest,indent=2).encode('utf8')
    write_zip(candidate,entries)
    with zipfile.ZipFile(candidate) as z:
        assert len(z.namelist())==len(set(z.namelist()))
        for name,meta in manifest.items():
            data=z.read(name)
            assert len(data)==meta['bytes'] and hashlib.sha256(data).hexdigest()==meta['sha256']
    candidate.replace(target)
    # Keep only the dependency-complete user-facing package; this exact base
    # archive was created by this invocation and has been incorporated above.
    assert base.resolve().parent==(ROOT/'handoff').resolve()
    base.unlink()
    digest=hashlib.sha256(target.read_bytes()).hexdigest()
    (target.with_suffix('.zip.sha256')).write_text(digest+'  '+target.name+'\n','ascii')
    print(f'PASS: {target.name}; {target.stat().st_size/1048576:.2f} MiB; {len(entries)} files; SHA256 {digest}')

if __name__=='__main__':main()
