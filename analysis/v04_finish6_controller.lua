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

emu.addEventCallback(function()
 if frame==2500 then
  local a=emu.readWord(0x7E4000+7*64+21*2,emu.memType.snesMemory)
  local b=emu.readWord(0x7E4000+8*64+21*2,emu.memType.snesMemory)
  local f=assert(io.open(out..'return_frame_checks.json','w'));f:write(string.format('{"top_right":%d,"right_edge":%d}',a,b));f:close()
  assert(a==0x2103 and b==0x2105,'Stale cursor erased native frame after Register')
 end
end,emu.eventType.endFrame)
