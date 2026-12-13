local borderlog=assert(io.open(out..'border_writes.tsv','w'))
local hits=0
for _,addr in ipairs({0x7E40AA,0x7E4228,0x7E4428,0x7E4628}) do
 emu.addMemoryCallback(function(a,v)
  if frame>=850 and hits<150 then
   local s=emu.getState();hits=hits+1
   borderlog:write(string.format('%d %06X %02X %s %s\n',frame,a,v,tostring(s['cpu.k']),tostring(s['cpu.pc'])));borderlog:flush()
  end
 end,emu.callbackType.write,addr,addr+1)
end
