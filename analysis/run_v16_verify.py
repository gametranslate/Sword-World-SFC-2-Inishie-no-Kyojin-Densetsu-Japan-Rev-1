"""Isolated exact-build regressions and explicitly synthetic item latency fixture."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs): return [[f,f+9,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')+text('analysis/v16_economy.lua')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
if PREFIX.endswith('old'):
    ROM=R/'analysis/v16_baseline/release.sfc'; SHA=hashlib.sha1(ROM.read_bytes()).hexdigest()
run('field',2500,dict(input=[],save_at=2300),text('analysis/v11f_field_controller.lua'),'analysis/v16_baseline/live.srm')
fixture='''
local injected=false
emu.addEventCallback(function()
 if load_state and not loaded then return end
 if frame==20 and not injected then
  injected=true
  for i,v in ipairs({0x11,0x14,0x2A,0x01,0,0}) do emu.write(0x1B94+i,v,emu.memType.snesMemory) end
  local f=assert(io.open(out..'fixture.txt','w'));f:write('Synthetic isolated inventory: Greataxe(20), Mage Staff(1). Four original members unchanged.');f:close()
 end
end,emu.eventType.endFrame)
local function capture(f)
 return (f>=1898 and f<=2070) or (f>=2298 and f<=2470) or (f>=2698 and f<=2870) or (f>=3098 and f<=3270)
end
'''
run('equipmulti',3700,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(450,'down'),(650,'a'),(1000,'a'),(1400,'a'),(1900,'down'),(2300,'down'),(2700,'up'),(3100,'up'),(3500,'b')])),fixture+obs+text('analysis/v16_timing.lua'))
run('discardno',3000,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(900,'down'),(1100,'down'),(1300,'down'),(1500,'a'),(1750,'down'),(1950,'a'),(2200,'a'),(2500,'down'),(2700,'a')])),obs)
run('discardback',2850,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(900,'down'),(1100,'down'),(1300,'down'),(1500,'a'),(1750,'down'),(1950,'a'),(2200,'a'),(2500,'b')])),obs)
savefixture='''
emu.addEventCallback(function()
 if load_state and not loaded then return end
 if frame==20 then
  emu.write(0x07A1,0xE6,emu.memType.snesMemory)
  emu.write(0x07A2,0x1D,emu.memType.snesMemory)
  emu.write(0x07A3,0,emu.memType.snesMemory)
  emu.write(0x1B95,0x2A,emu.memType.snesMemory)
  emu.write(0x1B96,0x01,emu.memType.snesMemory)
 end
end,emu.eventType.endFrame)
'''
run('savefixture',2100,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(950,'a'),(1350,'a')])),savefixture+obs)
run('reloadfixture',2500,dict(input=[]),text('analysis/v11f_field_controller.lua')+text('analysis/v16_economy.lua'),f'analysis/{PREFIX}_savefixture/sram.bin')
