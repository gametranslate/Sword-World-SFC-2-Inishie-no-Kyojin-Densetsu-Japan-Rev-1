from pathlib import Path
import sys
base=(Path(__file__).parent/'capture.py').read_text()
base=base.replace("api('SetSnesConfig',[Pad])(Pad.from_buffer_copy(sn))",'''# use native SNES defaults initially
debug=bytearray(16384)
debug[53]=1
struct.pack_into('<I',debug,56,3)
api('SetDebugConfig',[Pad])(Pad.from_buffer_copy(debug))
if 'custom' in name:
 api('SetSnesConfig',[Pad])(Pad.from_buffer_copy(sn))
''')
base=base.replace("script='local frame=0", "script='local frame=0")
base=base.replace("if frame=={frames}", "if frame%120==0 then emu.log(frame) end; if frame=={frames}")
base=base.replace("api('AviRecord'", "api('WaveRecord',[S])(str(home/'audio.wav').encode());print('sid',sid,flush=True)\napi('AviRecord'")
base=base.replace("while running():","while True:")
base=base.replace("time.sleep(.5)", """time.sleep(.2)
 logfn(sid,b,len(b))
 if b.value: (home/'route-progress.log').write_bytes(b.value)
 if not running():break""")
base=base.replace("api('AviStop')();","api('WaveStop')();api('AviStop')();")
exec(compile(base,'capture.py','exec'))

