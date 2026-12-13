local borderlog=assert(io.open(out..'border_writes.tsv','w'))
local hits=0
for _,addr in ipairs({0x7E40AA,0x7E4228,0x7E4428,0x7E4628}) do
 emu.addMemoryCallback(function(a,v)
  if frame>=0 and hits<250 then
   local s=emu.getState();hits=hits+1
   borderlog:write(string.format('%d %06X %02X %s %s\n',frame,a,v,tostring(s['cpu.k']),tostring(s['cpu.pc'])..' rect '..emu.readWord(0x20,emu.memType.snesMemory)..','..emu.readWord(0x22,emu.memType.snesMemory)..','..emu.readWord(0x24,emu.memType.snesMemory)..','..emu.readWord(0x26,emu.memType.snesMemory)..' ptr '..emu.readWord(0xA1,emu.memType.snesMemory)));borderlog:flush()
  end
 end,emu.callbackType.write,addr,addr+1)
end
