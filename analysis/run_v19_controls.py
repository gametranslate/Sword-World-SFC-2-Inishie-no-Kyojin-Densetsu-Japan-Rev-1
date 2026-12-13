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
run('temple',4700,dict(load_state=state,input=ev(base+[(800,'down'),(1100,'a'),(1600,'b'),(1950,'down'),(2250,'a'),(2700,'b'),(3050,'down'),(3350,'a'),(3850,'b'),(4300,'b')])),invoke(0x8DD53B,write(0x20,0))+obs)
run('holywater',3000,dict(load_state=state,input=ev(base+[(650,'down'),(850,'right'),(1050,'down'),(1300,'a'),(1900,'a'),(2400,'b')])),invoke(0x8DD53B,write(0x20,0))+obs)
run('petrify',2000,dict(load_state=state,input=ev(base+[(650,'down'),(850,'right'),(1100,'a'),(1600,'down')])),invoke(0x8DD53B,write(0x20,0))+obs)
run('command',1800,dict(load_state=state,input=ev(base)),invoke(0x8DCC3A,write(0xCC,0x066F)+write(0xD0,0x066F))+obs)
for name,routine in [('attack',0x8FC5BD),('damage',0x8FC779),('dodge',0x8FC725)]:
 prep=write(0xD0,0x66F)+write(0xD2,0x79B)+write(0x79B,0x8000)+write(0x79D,0xFD)+write(0x1C11,0x0C00)+write(0x1EA7,17)+write(0x1EB0,0)+write(0x70205C,1)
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
hold='''emu.addMemoryCallback(function() if frame<1400 then local s=emu.getState();s['cpu.pc']=0x8CE3;emu.setState(s) end end,emu.callbackType.exec,0x808CE7)'''
run('target',1800,dict(load_state=state,input=ev(base)),invoke(0x808C74,write(0xCC,0x6A1),hold)+obs)
for name,actions in [('arms',[(650,'down'),(950,'a'),(1250,'a')]),('shield',[(650,'down'),(950,'a'),(1100,'down'),(1400,'a')]),('armor',[(650,'down'),(950,'a'),(1100,'right'),(1300,'down'),(1600,'a')])]:
 run(name,2600,dict(load_state=state,input=ev(base+actions)),invoke(0x84D038)+obs)
