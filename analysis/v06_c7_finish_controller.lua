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
-- Passive observer: verify all record-table commits run in VBlank.
local commits=0
local unsafe=0
local scans={}
emu.addMemoryCallback(function()
 local s=emu.getState();local line=s['ppu.scanline']
 commits=commits+1;scans[#scans+1]=line
 if line<225 then unsafe=unsafe+1 end
 local f=assert(io.open(out..'hdma_checks.json','w'))
 f:write(string.format('{"commits":%d,"outside_vblank":%d,"scanlines":[%s]}',commits,unsafe,table.concat(scans,',')));f:close()
 assert(line>=225,'Record HDMA table changed during visible scanlines')
end,emu.callbackType.exec,0xFE9200)
local ending={}
emu.addMemoryCallback(function()
 local s=emu.getState();local line=s['ppu.scanline']
 assert(line>=225 or s['ppu.forcedBlank'],'Record table commit ended during visible drawing')
 if line<225 then local f=assert(io.open(out..'early_commit_state.json','w'));f:write(string.format('{"frame":%d,"line":%d,"forced_blank":%s,"brightness":%s}',frame,line,tostring(s['ppu.forcedBlank']),tostring(s['ppu.screenBrightness'])));f:close() end
 ending[line]=(ending[line] or 0)+1
 local parts={};for k,v in pairs(ending) do parts[#parts+1]=string.format('"%d":%d',k,v) end
 local f=assert(io.open(out..'hdma_end_scanlines.json','w'));f:write('{'..table.concat(parts,',')..'}');f:close()
end,emu.callbackType.exec,0xFE92B2)
-- Sample every frame of two resting intervals, retaining native cursor blink.
emu.addEventCallback(function()
 if (frame>=1500 and frame<1620) or (frame>=2500 and frame<2620) then
  local f=assert(io.open(out..string.format('consecutive-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
end,emu.eventType.endFrame)
