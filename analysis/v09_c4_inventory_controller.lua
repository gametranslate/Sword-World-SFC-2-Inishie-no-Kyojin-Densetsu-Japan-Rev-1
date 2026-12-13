emu.addEventCallback(function()
 if frame==50 then
  for i=0,39 do emu.writeWord(0x1B95+i*2,0,emu.memType.snesMemory) end
  for i,id in ipairs({1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20}) do emu.writeWord(0x1B95+(i-1)*2,id,emu.memType.snesMemory) end
 end
end,emu.eventType.endFrame)
-- Read-only capture of rendered cursor phases and native rectangles.
local rectlog=assert(io.open(out..'rectangles.tsv','w'))
for _,a in ipairs({0x808D28,0x82E9FB,0x82EA3B}) do
 emu.addMemoryCallback(function(addr)
  if load_state and not loaded then return end
  local function r(x)return emu.readWord(x,emu.memType.snesMemory)end
  rectlog:write(string.format('%d\t%06X\t%d\t%d\t%d\t%d\t%04X\t%04X\n',frame,addr,r(0x20),r(0x22),r(0x24),r(0x26),r(0x28),r(0x2A)));rectlog:flush()
 end,emu.callbackType.exec,a)
end
emu.addEventCallback(function()
 if load_state and not loaded then return end
 if (frame>=200 and frame<264) or (frame>=1100 and frame<1164) then
  local f=assert(io.open(out..string.format('blink-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
end,emu.eventType.endFrame)
