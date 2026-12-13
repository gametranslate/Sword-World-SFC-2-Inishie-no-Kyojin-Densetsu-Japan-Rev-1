-- Test-only: the native dice's opaque background color must equal the window.
local background_samples=0
local active_rolls=0
local in_roll=false
emu.addMemoryCallback(function() in_roll=true;active_rolls=active_rolls+1 end,emu.callbackType.exec,0xC0DC00)
emu.addMemoryCallback(function() in_roll=false end,emu.callbackType.exec,0x87A33A)
emu.addEventCallback(function()
 if loaded and in_roll and frame%10==0 then
  local native=emu.readWord(2,emu.memType.snesCgRam)
  local dice=emu.readWord(42,emu.memType.snesCgRam)
  assert(native==dice and native~=0,'Dice backdrop differs from native window')
  background_samples=background_samples+1
 end
 if frame%100==0 then
  local f=assert(io.open(out..'dice_background_checks.json','w'))
  f:write(string.format('{"active_rolls":%d,"samples":%d,"background_matches":true}',active_rolls,background_samples));f:close()
 end
end,emu.eventType.endFrame)
