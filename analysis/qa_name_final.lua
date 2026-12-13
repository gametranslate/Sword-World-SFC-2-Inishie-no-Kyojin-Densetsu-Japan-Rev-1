-- Test-only accelerated registration: inject the same five lowercase letters
-- already tested through the name-entry UI, then use the real save writer.
local seeded=false
emu.addMemoryCallback(function()
 if frame>=3300 and not seeded then
  seeded=true
  for i=0,4 do
   emu.write(0x1E00+i*2,0x82,emu.memType.snesMemory)
   emu.write(0x1E01+i*2,0x81,emu.memType.snesMemory)
  end
  emu.write(0x1E0A,0x0F,emu.memType.snesMemory)
  emu.write(0x1E0B,0,emu.memType.snesMemory)
  emu.write(0x1E30,5,emu.memType.snesMemory)
  emu.write(0x1E31,0,emu.memType.snesMemory)
  emu.write(0x1E32,10,emu.memType.snesMemory)
  emu.write(0x1E33,0,emu.memType.snesMemory)
  emu.write(0x42,117,emu.memType.snesMemory)
  emu.write(0x43,0,emu.memType.snesMemory)
  local f=io.open(out..'injected_name.txt','w');f:write('aaaaa at '..frame);f:close()
 end
end,emu.callbackType.exec,0x87966E)

-- Guard the original adjacent character data while the patched writer runs.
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
