"""Exact-ROM shop regression. Redirect one native Help call in CPU state only.

Explicit debug fixture: isolated SRAM, unchanged ROM bytes, shop code and inputs
are native. This proves UI behavior, not natural world-map reachability.
"""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+9,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')+text('analysis/v16_economy.lua')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
run('field',2500,dict(input=[],save_at=2300),text('analysis/v11f_field_controller.lua'),'analysis/v17_baseline/live.srm')
def invoke(address):
    return '''
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 local s=emu.getState()
 s['cpu.k']=BANK;s['cpu.pc']=PC
 emu.setState(s)
 local f=assert(io.open(out..'fixture.txt','w'));f:write('DEBUG CPU fixture: native Items entry redirected to shop ADDRESS; ROM bytes unchanged.');f:close()
end,emu.callbackType.exec,0x83936D)
'''.replace('BANK',str(address>>16)).replace('PC',str(address&65535)).replace('ADDRESS',hex(address))
base=[(100,'x'),(300,'a')]
run('arms',3200,dict(load_state=state,input=ev(base+[(650,'down'),(950,'a'),(1250,'a'),(1600,'a'),(2000,'down'),(2350,'a'),(2750,'down')]),save_at=1400),invoke(0x84D038)+obs)
run('goods',3800,dict(load_state=state,input=ev(base+[(650,'right'),(950,'a'),(1400,'right'),(1800,'right'),(2200,'a'),(2600,'b'),(3000,'b'),(3400,'b')])),invoke(0x8DEE2C)+obs)
run('instruments',3600,dict(load_state=state,input=ev(base+[(650,'down'),(950,'a'),(1400,'right'),(1800,'right'),(2200,'a'),(2600,'b'),(3000,'b'),(3300,'b')])),invoke(0x8DEE2C)+obs)
run('magicmod',3500,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(500,'a'),(800,'down'),(1050,'a'),(1400,'down'),(1650,'a'),(2100,'right'),(2400,'down'),(2700,'right'),(3200,'b')])),obs)
