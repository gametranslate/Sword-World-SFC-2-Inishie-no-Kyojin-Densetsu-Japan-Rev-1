"""Native navigation into Enchant Weapon; exact candidate SHA state only."""
exec((__import__('pathlib').Path(__file__).with_name('run_v17_shops.py')).read_text().split('base=[(100,')[0])
adaptive=r'''
local selection=nil
local selectedAt=nil
local triggered=nil
local enhancement=false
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
  for _,e in ipairs({{0,'a'},{400,'right'},{800,'left'},{1100,'down'},{1400,'right'},{1800,'b'},{2100,'b'}}) do
   if age>=e[1] and age<e[1]+12 then input[e[2]]=true end
  end
 end
end
emu.addEventCallback(function()
 if frame==5100 then assert(enhancement,'Enchant Weapon enhancement routine was not reached') end
end,emu.eventType.endFrame)
'''
run('enhance',5200,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(500,'a'),(800,'down'),(1050,'a'),(1650,'a')])),adaptive+obs)
