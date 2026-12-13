local positions={}
local log=assert(io.open(out..'small_positions.tsv','w'))
emu.addMemoryCallback(function()
 local pos=emu.readWord(0x05C2,emu.memType.snesMemory)
 if not positions[pos] then
  positions[pos]=true
  log:write(string.format('%d\t%04X\n',frame,pos));log:flush()
 end
end,emu.callbackType.exec,0xC09080)
