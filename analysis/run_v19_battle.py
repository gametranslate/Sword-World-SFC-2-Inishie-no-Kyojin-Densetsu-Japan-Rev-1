"""Private CPU-entry fixtures; production ROM is unchanged during a probe."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+9,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')+text('analysis/v16_economy.lua')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
base=[(100,'x'),(300,'a')]
def invoke(address,prepare='',extra=''):
 return '''
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 PREPARE
 local s=emu.getState();s['cpu.k']=BANK;s['cpu.pc']=PC;emu.setState(s)
 local f=assert(io.open(out..'fixture.txt','w'));f:write('Private CPU entry fixture ADDRESS; ROM unchanged, copied SRAM only.');f:close()
end,emu.callbackType.exec,0x83936D)
'''.replace('PREPARE',prepare).replace('BANK',str(address>>16)).replace('PC',str(address&65535)).replace('ADDRESS',hex(address))+extra
def write(a,v):return f'emu.writeWord({a},{v},emu.memType.snesMemory)\n'
for name,routine in [('attack',0x8FC5BD),('damage',0x8FC779),('dodge',0x8FC725)]:
 prep=write(0xD0,0x66F)+write(0xD2,0x79B)+write(0x79B,0x8000)+write(0x79D,0xFD)+write(0x1C11,0x0C00)+write(0x1EA7,17)+write(0x1EB0,0)+write(0x70205C,0)+write(0x1CF4,0x8000)
 forward=f'''emu.addMemoryCallback(function() local s=emu.getState();s['cpu.pc']={routine&65535};emu.setState(s) end,emu.callbackType.exec,0x8FC5F1)
local message_ready=false
emu.addMemoryCallback(function()
 message_ready=true
 emu.writeWord(0x4A,0,emu.memType.snesMemory);emu.writeWord(0x4C,0,emu.memType.snesMemory)
 local f=assert(io.open(out..'message.png','wb'));f:write(emu.takeScreenshot());f:close()
end,emu.callbackType.exec,0x8FCB5B)
function probe_input(input,f) if message_ready and f<1300 then input.a=false end end
'''
 run(name,1800,dict(load_state=state,input=ev(base+[(1400,'a')])),invoke(0x8FC5ED,prep,forward)+obs)
