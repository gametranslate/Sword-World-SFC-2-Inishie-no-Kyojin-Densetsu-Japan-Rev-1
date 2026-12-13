-- Read-only capture of rendered cursor phases and native rectangles.
local rectlog=assert(io.open(out..'rectangles.tsv','w'))
local cursors=assert(io.open(out..'cursor_state.tsv','w'))
cursors:write('frame\tactor_index\tactor_ptr\tcursor\tactor_cursor\tpage\n')
for _,a in ipairs({0x808D28,0x82E9FB,0x82EA3B}) do
 emu.addMemoryCallback(function(addr)
  if load_state and not loaded then return end
  local function r(x)return emu.readWord(x,emu.memType.snesMemory)end
  rectlog:write(string.format('%d\t%06X\t%d\t%d\t%d\t%d\t%04X\t%04X\n',frame,addr,r(0x20),r(0x22),r(0x24),r(0x26),r(0x28),r(0x2A)));rectlog:flush()
 end,emu.callbackType.exec,a)
end
emu.addEventCallback(function()
 if load_state and not loaded then return end
 if frame%100==0 then
  local function r(a)return emu.readWord(a,emu.memType.snesMemory)end
  cursors:write(string.format('%d\t%d\t%04X\t%04X\t%04X\t%d\n',frame,r(0xA4D),r(0xCC),r(0x620),r(0x62C),r(0xA4F)));cursors:flush()
 end
 if (frame>=200 and frame<264) or (frame>=1100 and frame<1164) then
  local f=assert(io.open(out..string.format('blink-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
end,emu.eventType.endFrame)
