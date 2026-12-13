local t=assert(io.open(out..'rects.tsv','w'))
local function r(a) return emu.readWord(a,emu.memType.snesMemory) end
for _,a in ipairs({0x82E9FB,0x808D28,0x82E44D}) do
 emu.addMemoryCallback(function(addr)
  if not loaded then return end
  local s=emu.getState();local sp=s['cpu.sp']
  t:write(string.format('%d\t%06X\t%04X %04X %04X %04X %04X\t%04X %04X %04X\n',frame,addr,r(0x20),r(0x22),r(0x24),r(0x26),r(0x28),r(sp+1),r(sp+3),r(sp+5)))
 end,emu.callbackType.exec,a)
end
emu.addMemoryCallback(function(addr,value)
 if not loaded or frame<1250 then return end
 local s=emu.getState()
 t:write(string.format('%d\twrite %06X=%02X pc=%02X:%04X\n',frame,addr,value,s['cpu.k'],s['cpu.pc']))
end,emu.callbackType.write,0x7E41AC,0x7E41AF)
emu.addEventCallback(function()t:flush()end,emu.eventType.endFrame)
