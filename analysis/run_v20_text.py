"""Private CPU/RAM fixtures, exact release ROM and copied SRAM only."""
exec((__import__('pathlib').Path(__file__).with_name('run_v19_controls.py')).read_text().split("run('temple'")[0])
state='analysis/v20a_field/checkpoint.mss'
sys.path[:0]=[str(R/'tools'),str(R/'adapter')]
from codec import encode,read_built
from recon import a2o,o2a
import struct
rom=ROM.read_bytes();mapping={}
for bank in range(64):
 tableptr,count,_=struct.unpack_from('<IHH',rom,0x208000+bank*8)
 for i in range(count):
  old,new,nb,_=struct.unpack_from('<HHHH',rom,a2o(tableptr)+i*8)
  mapping[((bank+128)<<16)|old]=(nb<<16)|new
records={r['id']:r for r in json.loads(text('data/records.json'))}
def raw(id):
 r=records[id];a=o2a(r['offset']);p=a2o(mapping.get(a,a));_,end=read_built(rom,p,r['encoding']=='sjis');return rom[p:end]
header=encode('[c00:0002021C0A03000000][c01:00][c02][c08:01011E0C][c0E:0180]')[:-1]
def payload_fixture(id):
 payload=(bytes.fromhex('8000')+raw(id)).hex()
 prep="""
 local hex='PAYLOAD'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 """.replace('PAYLOAD',payload)
 return invoke(0x82FAB5,prep)
def rendered_voice_fixture(id,voice):
 import layout
 decoded,_=read_built(raw(id),0)
 selected=layout.variants(decoded)[{1:0,2:1,4:2,8:3}[voice]]
 data=bytes.fromhex('8000')+encode(selected)
 prep="local hex='"+data.hex()+"';for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end"
 return invoke(0x82FAB5,prep)
for voice in (1,2,4,8):
 run('render'+str(voice),1700,dict(load_state=state,input=ev(base)),rendered_voice_fixture('M01E_029',voice)+obs)
for voice in (1,2,4,8):
 run('voice'+str(voice),1700,dict(load_state=state,force_voice=voice,input=ev(base)),payload_fixture('M01E_029')+obs)
run('long',4200,dict(load_state=state,input=ev(base+[(1300,'a'),(2000,'a'),(2700,'a'),(3400,'a')])),payload_fixture('M084_016')+obs)
clear_cursor=''.join(write(a,0) for a in (0x620,0x624,0x628,0x62C))
run('prayer',1700,dict(load_state=state,input=ev(base)),invoke(0x8DDD1C,write(0xCC,0x66F)+clear_cursor)+obs)
# Stop before native funds routine returns to an unrelated fixture caller.
extra='''
emu.addMemoryCallback(function()
 local code={0x22,0x4D,0xE4,0x82,0x80,0xFE};for i,v in ipairs(code) do emu.write(0x7FF7FF+i,v,emu.memType.snesMemory) end
 local s=emu.getState();s['cpu.k']=0x7F;s['cpu.pc']=0xF800;emu.setState(s)
end,emu.callbackType.exec,0x81D217)
'''
prep=clear_cursor+write(0x1BE9,123)+"local st=emu.getState();st['cpu.x']=0x66F;emu.setState(st)"
run('funds',1700,dict(load_state=state,input=ev(base)),invoke(0x81D1F5,prep,extra)+obs)
run('intro',6800,dict(input=[]))
