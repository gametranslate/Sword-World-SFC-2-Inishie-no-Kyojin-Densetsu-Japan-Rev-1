local tm=assert(io.open(out..'timing.tsv','w'))
local function r(a) return emu.readWord(a,emu.memType.snesMemory) end
for _,a in ipairs({0x83EB64,0x83EB76,0xFEC300,0xFEC020,0x82E44D,0x82E607,0x84E305,0x82CAE0,0x839D64}) do
 emu.addMemoryCallback(function(addr)
  if load_state and not loaded then return end
  local s=emu.getState()
  tm:write(string.format('%d\t%06X\t%s\t%04X\t%04X\t%04X\t%04X\t%04X\t%04X\n',frame,addr,tostring(s['masterClock'] or s['memoryManager.masterClock']),s['cpu.a'],r(0x40),r(0x42),r(0x3A),r(0x05C4),r(0x1BE9)))
 end,emu.callbackType.exec,a)
end
emu.addEventCallback(function() if frame%60==0 then tm:flush() end end,emu.eventType.endFrame)
