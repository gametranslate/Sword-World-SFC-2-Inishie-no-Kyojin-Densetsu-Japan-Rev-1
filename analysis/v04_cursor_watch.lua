local f=assert(io.open(out..'cursor_watch.tsv','w'))
local function watch(a,v)
 local s=emu.getState()
 f:write(string.format('%d\t%06X\t%02X\t%s\t%s\t%04X\t%04X\n',frame,a,v,tostring(s['cpu.k']),tostring(s['cpu.pc']),emu.readWord(0xA5,emu.memType.snesMemory),emu.readWord(0xA7,emu.memType.snesMemory)));f:flush()
end
for bank=0,255 do
 if bank<64 or bank==126 or (bank>=128 and bank<192) then
  emu.addMemoryCallback(watch,emu.callbackType.write,bank*65536+0x44,bank*65536+0x46)
 end
end
