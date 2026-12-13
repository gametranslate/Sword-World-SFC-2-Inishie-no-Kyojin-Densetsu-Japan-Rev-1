from pathlib import Path
p=Path('adapter/field_ui.py');s=p.read_text('utf8')
assert '0x808399' not in s
s=s.replace("    (0x83C3A8, '06', '08', 'No-magic notification matches the full FE HUD height'),\n",'')
for a,old,new in [('83E2E5','14','15'),('83E30E','14','15'),('83E20B','1400','1500'),('82C767','ac00','ae00')]:
    lines=s.splitlines()
    for i,l in enumerate(lines):
        if '(0x'+a+',' in l:
            parts=l.split("'");assert parts[3]==old;parts[3]=new;lines[i]="'".join(parts)
    s='\n'.join(lines)+'\n'
lines=s.splitlines()
for i,l in enumerate(lines):
    if '(0x81B76D,' in l:
        parts=l.split("'");old=bytes.fromhex(parts[1])
        new=bytes(0xB0+round((v-0xC0)*(0xF7-0xB0)/(0xF7-0xC0)) if v>=0xC0 else v for v in old)
        parts[3]=new.hex();lines[i]="'".join(parts)
s='\n'.join(lines)+'\n'
s=s.replace('EDITS = [', '''EDITS = [
    (0x808399, 'a5a08d0c42', '2200b7feea', 'Keep field HUD visible; commit window pointer in VBlank before HDMA enable'),
    (0x8083AF, '2276b681', 'eaeaeaea', 'Remove movement-driven automatic HUD hide/reveal'),''')
p.write_text(s,'utf8')
p=Path('tools/release.py');s=p.read_text('utf8').replace("VERSION='v0.7-field-humanQA'","VERSION='v0.8-hud-humanQA'");p.write_text(s,'utf8')
p=Path('DECISIONS.md');s=p.read_text('utf8');s+='\n- 2026-11-10 FIELD-006/007: field HUD one-member frame becomes native 72x48px (x22/y1/w9/h6), name x24 with cursor x23, HP/MP x23; full FE retained. Field NMI keeps HUD visible during movement and sets HDMA pointer before enable; modal and record-screen lifecycles retained. Supersedes v0.7 minimum height 64px.\n';p.write_text(s,'utf8')

