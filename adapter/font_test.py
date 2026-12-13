from pathlib import Path
import subprocess,sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from recon import R
out=ROOT/'analysis/font_test';out.mkdir(exist_ok=True)
rom=bytearray(R)+bytearray([255])*0x200000
rom[0x7fd7]=12
# Replace the title menu's first label with a same-size encoded test string.
jp='冒険に旅立つ'.encode('shift_jis')
p=R.find(jp)
print('label',hex(p))
en='Hello!'
data=b''.join(bytes([0x13,ord(c)+0x60]) for c in en)
assert len(data)==len(jp)
rom[p:p+len(data)]=data
path=out/'SW2-Font-Test.sfc';path.write_bytes(rom)
subprocess.run([str(ROOT/'tools/runtime/asar/asar.exe'),'--no-title-check',str(ROOT/'adapter/font_runtime.asm'),str(path)],check=True)
print(path)
