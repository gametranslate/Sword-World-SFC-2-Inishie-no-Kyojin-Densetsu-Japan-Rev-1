local bt=assert(io.open(out..'border.tsv','w'))
for _,a in ipairs({0x7E4302,0x7E4342,0x7E432A,0x7E436A,0x7E41AC}) do
 emu.addMemoryCallback(function(addr,value)
  if not loaded or frame<1800 then return end
  local s=emu.getState()
  bt:write(string.format('%d\t%06X\t%02X\t%02X:%04X\t%04X\t%04X\n',frame,addr,value,s['cpu.k'],s['cpu.pc'],s['cpu.x'],s['cpu.y']))
 end,emu.callbackType.write,a,a+1)
end
emu.addEventCallback(function()bt:flush()end,emu.eventType.endFrame)
