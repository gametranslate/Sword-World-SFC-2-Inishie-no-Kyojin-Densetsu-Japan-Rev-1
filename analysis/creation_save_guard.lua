-- Observe the real name writer without injecting or modifying data.
local adjacent_before=nil
local function bytes_hex(start,count)
 local t={}
 for i=0,count-1 do t[#t+1]=string.format('%02x',emu.read(start+i,emu.memType.snesMemory)) end
 return table.concat(t)
end
emu.addMemoryCallback(function()
 adjacent_before=bytes_hex(0x066F,16)
end,emu.callbackType.exec,0xC0D400)
emu.addMemoryCallback(function()
 if adjacent_before then
  local after=bytes_hex(0x066F,16)
  local f=assert(io.open(out..'name_writer_guard.json','w'))
  f:write('{"name_hex":"'..bytes_hex(0x0664,11)..'","adjacent_before":"'..adjacent_before..'","adjacent_after":"'..after..'"}');f:close()
  assert(adjacent_before==after,'Name writer changed adjacent character data')
 end
end,emu.callbackType.exec,0x87A05D)
