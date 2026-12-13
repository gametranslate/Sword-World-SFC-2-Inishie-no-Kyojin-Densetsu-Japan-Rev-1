-- Read-only observer: movement counters, window registers and rendered frames.
local move_log=assert(io.open(out..'movement.tsv','w'))
move_log:write('frame\tphase\tmove_idle\tstop_idle\twindow\thdma_enable\ttextmode\tplayerx\tplayery\n')
local calls=assert(io.open(out..'window_calls.tsv','w'))
for _,a in ipairs({0x81B676,0xFEB700,0x81B6D0,0x81B73B,0x81B757,0xFEB000,0x82E9FB}) do
 emu.addMemoryCallback(function(addr)
  if load_state and not loaded then return end
  local s=emu.getState()
  calls:write(string.format('%d\t%06X\t%s\t%04X\t%04X\t%04X\n',frame,addr,tostring(s['ppu.scanline']),emu.readWord(0x1BE5,emu.memType.snesMemory),emu.readWord(0x698,emu.memType.snesMemory),emu.readWord(0x20,emu.memType.snesMemory)))
  calls:flush()
 end,emu.callbackType.exec,a)
end
emu.addEventCallback(function()
 if load_state and not loaded then return end
 local function r(a)return emu.readWord(a,emu.memType.snesMemory)end
 move_log:write(string.format('%d\t%04X\t%d\t%d\t%04X\t%04X\t%04X\t%d\t%d\n',frame,r(0x1BE5),r(0x698)&255,r(0x699)&255,r(0x4372),r(0xA0),r(0x5C6),r(0x68C),r(0x68E)))
 move_log:flush()
 if frame>=50 and frame<=2000 then
  local f=assert(io.open(out..string.format('walk-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
end,emu.eventType.endFrame)
