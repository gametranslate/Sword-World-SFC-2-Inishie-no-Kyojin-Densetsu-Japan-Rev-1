-- Controller-only route; phases come from executed screen loops. No RAM writes.
local phase='boot'
local since=0
local events={}
local function enter(s)
 if phase~=s then
  phase=s;since=frame
  events[#events+1]=string.format('%d\t%s',frame,s)
 end
end
for addr,s in pairs({[0x8294EC]='main',[0x82968F]='slot',[0x87960C]='name',
 [0x879708]='gender',[0x8797D3]='race',[0x8798B4]='mode',[0x87A1A9]='manual'}) do
 emu.addMemoryCallback(function() enter(s) end,emu.callbackType.exec,addr)
end
local function probe_input(input,f)
 local t=f-since
 if phase=='boot' then if f%120==0 then input.start=true end
 elseif phase=='main' then
  if t==100 then input.down=true elseif t==200 then input.a=true end
 elseif phase=='slot' then if (t>=200 and t<=230) or (t>=500 and t<=530) then input.down=true elseif t>=800 and t<=830 then input.up=true end
 elseif phase=='name' then
  if t==50 or t==650 then input.start=true end
  if t>=150 and t<=550 and t%100==50 then input.a=true end
 elseif phase=='gender' or phase=='race' then if t==100 then input.a=true end
 elseif phase=='mode' then
  if t==100 then input.down=true elseif t==200 then input.a=true end
 end
end
emu.addEventCallback(function()
 if frame%100==0 then
  local f=assert(io.open(out..'controller_phases.tsv','w'))
  f:write(table.concat(events,'\n'));f:close()
 end
end,emu.eventType.endFrame)
-- Synthetic rendering stress only: six members in each of three copied slots.
-- Never used for gameplay or shipped SRAM. Original ROM remains unchanged.
local allocations={}
emu.addMemoryCallback(function()
 local source={}
 for i=0,49 do source[i]=emu.read(0x66F+i,emu.memType.snesMemory) end
 for i=0,4 do
  emu.write(0x664+i*2,0x13,emu.memType.snesMemory)
  emu.write(0x665+i*2,0x99,emu.memType.snesMemory)
 end
 emu.write(0x66E,0x0F,emu.memType.snesMemory)
 for member=0,5 do
  local base=0x66F+50*member
  for i=0,49 do emu.write(base+i,source[i],emu.memType.snesMemory) end
  emu.write(base+0x10,99,emu.memType.snesMemory)
  emu.write(base+0x11,99,emu.memType.snesMemory)
 end
end,emu.callbackType.exec,0xFE8200)
emu.addMemoryCallback(function()
 local tile=emu.readWord(0x702016,emu.memType.snesMemory)
 assert(tile<0x23E0,'HUD bitmap allocation exceeded large FE buffer')
 allocations[#allocations+1]=tile
 local f=assert(io.open(out..'hud_allocations.json','w'))
 f:write('['..table.concat(allocations,',')..']');f:close()
end,emu.callbackType.exec,0x829968)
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
