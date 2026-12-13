from pathlib import Path
import shutil,json,hashlib
R=Path(__file__).resolve().parents[1]
B=R/'analysis/v15_baseline';B.mkdir(exist_ok=True)
files=['adapter/field_runtime.asm','adapter/font_runtime.asm','adapter/font_small.asm','adapter/field_ui.py','adapter/options_runtime.asm','adapter/patch.asm','tools/release.py']
for name in files:
 p=B/name;p.parent.mkdir(parents=True,exist_ok=True)
 if not p.exists():shutil.copyfile(R/name,p)
protected=[R/'SwordWorld2-English.sfc',next((R/'rom').glob('*.sfc')),(Path.home()/'Documents/MesenCE/Saves/SwordWorld2-English.srm')]
if not (B/'protected_inputs.json').exists():
 (B/'protected_inputs.json').write_text(json.dumps({str(p):{'size':p.stat().st_size,'sha1':hashlib.sha1(p.read_bytes()).hexdigest()} for p in protected},indent=2),'utf8')
 shutil.copyfile(protected[-1],B/'current-save.srm')
def edit(name,old,new):
 p=R/name;s=p.read_text('utf8');assert old in s,(name,old);p.write_text(s.replace(old,new,1),'utf8')
edit('adapter/field_runtime.asm','jsl $82E44D\n; A modal return may keep the field window hidden while the old dialogue\n; tilemap is cleared. Reveal only after the new HUD has reached VRAM.\nstz $1BE5','; Caller publishes the complete panel with its HUD, never a HUD-only frame.\n; Glyph cache remains dirty until the caller uploads its final tilemap.\nstz $1BE5')
edit('adapter/field_runtime.asm','field_fe_hud:\nphp','field_fe_hud:\nphp\nrep #$20\npha\nlda #$0001\nsta.l $702062\npla\nplp\nphp')
start=(R/'adapter/field_runtime.asm').read_text('utf8')
a=start.index('field_commit_window:');b=start.index('assert pc() < $FEB800',a)
start=start[:a]+'''field_commit_window:
php
rep #$20
pha
; Only committed tilemaps decide visibility. Rendering can clear $061A
; temporarily without hiding the panel that is still displayed in VRAM.
lda.l $702060
beq .hidden
lda #$0000
bra .phase
.hidden
lda #$017A
.phase
clc
adc #$B76D
sta $4372
lda $A0
and #$0080
bne .done
jsl field_static_window
.done
pla
plp
lda $A0
sta $420C
rtl
'''+start[b:]
(R/'adapter/field_runtime.asm').write_text(start,'utf8')
edit('adapter/font_runtime.asm','sta.l $70205E\njsl init_fixed_ui','sta.l $70205E\nsta.l $702060\nsta.l $702062\nsta.l $702064\nsta.l $702068\njsl init_fixed_ui')
edit('adapter/font_small.asm','.usage_ready\nldx #$0000','.usage_ready\nlda.l $702064\ntax')
edit('adapter/font_small.asm','rep #$20\ntxa\nclc\nadc #$012D','rep #$20\ntxa\ninc\nsta.l $702064\ndec\nclc\nadc #$012D')
edit('adapter/font_small.asm','small_build_usage:\nldx #$0000\nlda #$0000','small_build_usage:\nldx #$0000\nlda #$0000\nsta.l $702064')
edit('adapter/field_ui.py',"(8517503, '17', '1f',", "(8517503, '17', '1e',")
edit('adapter/field_ui.py',"(8517592, '14', '1c',", "(8517592, '14', '1c',")
edit('adapter/patch.asm','incsrc "field_v13.asm"','incsrc "field_v13.asm"\nincsrc "field_v15.asm"')
# Register guarded operands with the existing ownership and clean-byte gate.
edit('adapter/field_ui.py','EDITS = [','''EDITS = [
    (0x82E607, '9c2821229da881', '2200e1feea eaea'.replace(' ', ''), 'Commit field visibility at DMA completion, not native cursor mutation'),
    (0x82DCFC, 'e220a59f', '5c80e1fe', 'Publish pending HUD cache before native tilemap-only transfer'),
    (0x84DF64, '22bf9080', '2200e2fe', 'Hide UI throughout sleep and fade'),
    (0x84DF83, '22cedf84', '2240e2fe', 'End sleep suppression before recovery dialogue'),
''')
