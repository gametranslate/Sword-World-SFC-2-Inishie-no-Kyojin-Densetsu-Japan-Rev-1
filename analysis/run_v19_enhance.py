"""Native navigation into Enchant Weapon; exact candidate SHA state only."""
exec((__import__('pathlib').Path(__file__).with_name('run_v17_shops.py')).read_text().split('base=[(100,')[0])
adaptive=r'''
local selection=nil
local selectedAt=nil
local triggered=nil
local enhancement=false
local targets=0
emu.addMemoryCallback(function() targets=targets+1 end,emu.callbackType.exec,0x808C74)
emu.addMemoryCallback(function() selection=emu.readWord(0x42,emu.memType.snesMemory) end,emu.callbackType.exec,0x83C1D1)
emu.addMemoryCallback(function() enhancement=true end,emu.callbackType.exec,0xFEED00)
function probe_input(input,f)
 if f<1850 then return end
 if not triggered then
  if selection==1 then
   if not selectedAt then selectedAt=f end
   if f-selectedAt>=100 then input.a=true;triggered=f end
  elseif selection~=nil and (f-1850)%48<12 then input.down=true end
 else
  local age=f-triggered
  for _,e in ipairs({{0,'a'},{400,'a'},{800,'a'},{1200,'right'},{1500,'left'},{1800,'down'},{2200,'b'},{2600,'b'}}) do
   if age>=e[1] and age<e[1]+12 then input[e[2]]=true end
  end
 end
end
emu.addEventCallback(function()
 if frame==5700 then assert(enhancement,'Enhancement routine was not reached');assert(targets>0,'Spell never reached native unit target selection');local f=assert(io.open(out..'target_calls.json','w'));f:write(string.format('{"target_calls":%d}',targets));f:close() end
end,emu.eventType.endFrame)
'''
run('enhance',5800,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(500,'a'),(800,'down'),(1050,'a'),(1650,'a')])),adaptive+obs)
priest=adaptive.replace('selection==1','selection==6').replace('1850','2300').replace('5700','6500')
run('holyweapon',6600,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(500,'a'),(800,'down'),(1000,'down'),(1200,'down'),(1450,'a'),(1950,'a')])),priest+obs)
