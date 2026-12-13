"""Record an isolated Mesen session with the game's PCM audio and a Lua input route."""
from pathlib import Path
import ctypes as C, hashlib, json, os, shutil, struct, sys, time
R=Path(__file__).resolve().parents[2]; W=Path(__file__).resolve().parent
take,lang,scene,limit,style=sys.argv[1:6]; limit=int(limit); style=int(style)
out=W/take;out.mkdir(exist_ok=True); (out/'Saves').mkdir(exist_ok=True)
rom=R/'build/SwordWorld2-English.sfc' if lang=='en' else next((R/'rom').glob('*.sfc'))
digest=hashlib.sha1(rom.read_bytes()).hexdigest()
assert digest=={'en':'2f5344ca08fad9d8acbd49f45eb0a8b01b610e28','jp':'a90412a32828fdf02968bf7b1f2efd57453ef031'}[lang]
save=Path(os.environ['TEMP'])/'sw2-audit-5c8d91650c814e22aa9d7c94dd5aa251/tools/runtime/Saves/SW2-ring4audit_field.srm' if scene=='battle' else R/('analysis/v16_baseline/live.srm' if scene=='guild' else 'analysis/v18_baseline/live.srm')
shutil.copyfile(save,out/'Saves'/(rom.stem+'.srm'))
dll_path=R/'tools/runtime/MesenCore.dll'
assert hashlib.sha256(dll_path.read_bytes()).hexdigest()=='55a5f918c8ead04d4a401fc12f0ce9e4de69bebbc484f1ca3a7c018916b1fad1'
dll=C.WinDLL(str(dll_path));B=C.c_bool;I=C.c_int32;S=C.c_char_p;P=C.c_void_p
def fn(name,args=(),ret=None):
 f=getattr(dll,name);f.argtypes=args;f.restype=ret;return f
fn('InitDll')()
# Preserve the installed core's actual default audio/video options. Its public
# setter takes the whole SNES config; only the first controller type is changed.
setter=C.cast(dll.SetSnesConfig,P).value
code=C.string_at(setter,42)
assert code[4:7]==bytes.fromhex('488b05') and bytes.fromhex('41b828270000') in code
emu=P.from_address(setter+11+struct.unpack_from('<i',code,7)[0]).value
settings=P.from_address(emu+0x88).value
config=C.create_string_buffer(C.string_at(settings+0x1600,0x2728),0x2728)
struct.pack_into('<I',config,988,1)
fn('SetSnesConfig',[P])(config)
fn('InitializeEmu',[S,P,P,B,B,B,B])(str(out).encode(),None,None,True,True,True,True)
fn('Pause')();flag=fn('SetEmulationFlag',[I,B]);flag(16,True)
assert fn('LoadRom',[S,S],B)(str(rom).encode(),b'')
fn('InitializeDebugger')()
route=(W/'record_route.lua').read_text('utf8')
route=route.replace('-- TACTICAL_DRIVER', (W/'tactics.lua').read_text('utf8') if style>=10 else '')
script=f'local frame=0; local scene="{scene}"; local style={style}; local finish={limit}\n'+route
sid=fn('LoadScript',[S,S,S,I],I)(b'gameplay',str(out).encode(),script.encode(),-1)
class Opt(C.Structure):_fields_=[('codec',I),('level',C.c_uint32),('hud',B),('input',B)]
fn('WaveRecord',[S])(str(out/'audio.wav').encode())
fn('AviRecord',[S,Opt])(str(out/'raw.avi').encode(),Opt(1,1,False,False))
flag(4,True);fn('Resume')();started=time.monotonic()
running=fn('IsRunning',ret=B);logfn=fn('GetScriptLog',[I,P,I]);buf=C.create_string_buffer(160000)
lines=[];seen=set()
while True:
 time.sleep(.35);logfn(sid,buf,len(buf))
 for line in buf.value.decode(errors='replace').splitlines():
  if line not in seen: seen.add(line);lines.append(line)
 (out/'route.log').write_text('\n'.join(lines),'utf8')
 if not running():break
 if time.monotonic()-started>max(75,limit/25):raise TimeoutError('recording exceeded time limit')
fn('AviStop')();fn('WaveStop')();fn('Stop')();fn('Release')()
(out/'take.json').write_text(json.dumps(dict(scene=scene,language=lang,rom_sha1=digest,source_save_sha256=hashlib.sha256(save.read_bytes()).hexdigest(),frames=limit,style=style),indent=2))

