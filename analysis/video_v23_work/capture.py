import ctypes as C,os,sys,time,json,shutil
from pathlib import Path
R=Path(__file__).resolve().parents[2]; W=Path(__file__).resolve().parent
name=sys.argv[1]; language=sys.argv[2]; frames=int(sys.argv[3]); lua_file=Path(sys.argv[4])
home=W/name;home.mkdir(exist_ok=True);(home/'Saves').mkdir(exist_ok=True)
rom=(R/'build/SwordWorld2-English.sfc') if language=='en' else next((R/'rom').glob('*.sfc'))
if len(sys.argv)>5 and sys.argv[5]!='-':shutil.copyfile(sys.argv[5],home/'Saves'/(rom.stem+'.srm'))
dll=C.WinDLL(str(R/'tools/runtime/MesenCore.dll'))
B=C.c_bool; I=C.c_int32; S=C.c_char_p; P=C.c_void_p
def api(name,args=(),rest=None):
 f=getattr(dll,name);f.argtypes=args;f.restype=rest;return f
api('InitDll')()
print('version',hex(api('GetMesenVersion',rest=C.c_uint32)()),flush=True)
# Windows x64 passes configuration structures larger than 8 bytes indirectly.
class Pad(C.Structure):_fields_=[('data',C.c_ubyte*16384)]
import struct
sn=bytearray(16384); controller_size=992
struct.pack_into('<I',sn,988,1)
o=controller_size*10
sn[o+11]=1
struct.pack_into('<IIII',sn,o+16,0,0,7,8)
struct.pack_into('<8I',sn,o+36,*([100]*8))
struct.pack_into('<I',sn,o+72,1)
struct.pack_into('<I',sn,o+88,100)
api('SetSnesConfig',[Pad])(Pad.from_buffer_copy(sn))
api('InitializeEmu',[S,P,P,B,B,B,B])(str(home).encode(),None,None,True,True,True,True)
api('Pause')()
flag=api('SetEmulationFlag',[I,B]);flag(16,True)
assert api('LoadRom',[S,S],B)(str(rom).encode(),b'')
api('InitializeDebugger')()
body=lua_file.read_text('utf-8-sig')
script='local frame=0\n'+body+f'\nemu.addEventCallback(function() frame=frame+1; if frame=={frames} then emu.stop(0) end end,emu.eventType.endFrame)'
sid=api('LoadScript',[S,S,S,I],I)(b'gameplay',str(home).encode(),script.encode(),-1)
class Options(C.Structure):_fields_=[('codec',I),('level',C.c_uint32),('system',B),('input',B)]
avi=home/(name+'.avi')
api('AviRecord',[S,Options])(str(avi).encode(),Options(1,3,False,False))
flag(4,True);api('Resume')()
t0=time.time();running=api('IsRunning',rest=B);logfn=api('GetScriptLog',[I,P,I]);b=C.create_string_buffer(100000)
while running():
 time.sleep(.5)
 if time.time()-t0>max(30,frames/30):raise RuntimeError('core timed out')
logfn(sid,b,len(b))
(home/'route.log').write_bytes(b.value)
api('AviStop')();print('stop',api('GetStopCode',rest=I)(),avi.stat().st_size if avi.exists() else 0,b.value[-600:],flush=True)
api('Stop')();api('Release')()

