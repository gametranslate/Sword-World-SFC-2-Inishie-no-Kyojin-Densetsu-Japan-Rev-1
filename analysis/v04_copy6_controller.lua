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
for addr,s in pairs({[0x8294EC]='main',[0x82968F]='slot',[0x829771]='slot',[0x8297F7]='slot',[0x829856]='destination',[0x87960C]='name',
 [0x879708]='gender',[0x8797D3]='race',[0x8798B4]='mode',[0x87A1A9]='manual'}) do
 emu.addMemoryCallback(function() enter(s) end,emu.callbackType.exec,addr)
end
local function probe_input(input,f)
 local t=f-since
 if phase=='boot' then if f%120==0 then input.start=true end
 elseif phase=='main' then
  if t==100 or t==180 or t==260 then input.down=true elseif t==360 then input.a=true end
 elseif phase=='slot' then if t==1100 then input.a=true end
 elseif phase=='destination' then
  if t==200 or t==350 then input.down=true elseif t==500 then input.a=true end
 elseif phase=='name' then
  if t==50 or t==650 then input.start=true end
  if t>=150 and t<=550 and t%100==50 then input.a=true end
 elseif phase=='gender' or phase=='race' then if t==100 then input.a=true end
 elseif phase=='mode' then
  if t==100 or t==180 or t==260 then input.down=true elseif t==360 then input.a=true end
 end
end
emu.addEventCallback(function()
 if frame%100==0 then
  local f=assert(io.open(out..'controller_phases.tsv','w'))
  f:write(table.concat(events,'\n'));f:close()
 end
end,emu.eventType.endFrame)

emu.addEventCallback(function() if frame>=1500 and frame<1620 then local f=assert(io.open(out..string.format('consecutive-%05d.png',frame),'wb')); f:write(emu.takeScreenshot()); f:close() end end,emu.eventType.endFrame)

local copies=0
emu.addMemoryCallback(function() copies=copies+1;local f=assert(io.open(out..'copy_checks.json','w'));f:write('{"copies":'..copies..'}');f:close() end,emu.callbackType.exec,0x82D86A)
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
