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
 elseif phase=='slot' then if (t>=200 and t<=230) or (t>=500 and t<=530) then input.down=true elseif t>=800 and t<=830 then input.up=true elseif t==1100 then input.a=true end
 elseif phase=='destination' then
  if t==200 then input.down=true elseif t==400 then input.b=true end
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

local anchor_checks={}
local anchor_map={
[0xC4FA35]={key="U01159F",x={3},y=2},
[0xC4FAF7]={key="U01167C",x={9},y=3},
[0xC4FB19]={key="U011725",x={9},y=3},
[0xC4FB3D]={key="U0117E0",x={9},y=2},
[0xC4FB6C]={key="U011837",x={9},y=2},
[0xC5A3A3]={key="U03A4CF",x={3},y=2},
[0xC5A59E]={key="U03AA54",x={3},y=2},
[0xC5A5DC]={key="U03AA9B",x={3},y=2},
[0xC5A94E]={key="U03AD82",x={3},y=2},
[0xC5B1DE]={key="U03B64B",x={3},y=2},
[0xC5B771]={key="U03BAB7",x={4},y=2},
[0xC5BAE1]={key="U03BCEB",x={4},y=2},
[0xC5BEF2]={key="U03BFAC",x={7},y=2},
[0xC5A685]={key="U03AB66",x={2},y=2},
[0xC5AAD0]={key="U03AE62",x={2},y=2},
[0xC5AB03]={key="U03AE82",x={2,3},y=2},
[0xC4FA5C]={key="U01159F_body",x={3},y=5},
[0xC5A3DB]={key="U03A4CF_body",x={3},y=7},
[0xC5A5C1]={key="U03AA54_body",x={3},y=7},
[0xDAEDBC]={key="U03AAFE_body",x={3},y=7},
[0xC5A981]={key="U03AD82_body",x={3},y=7},
[0xC5B208]={key="U03B64B_body",x={3},y=7},
[0xC5B795]={key="U03BAB7_body",x={4},y=7},
[0xC5BB16]={key="U03BD28_body",x={4},y=7},
[0xDAF559]={key="D03AEE0_body",x={3},y=8},
[0xC5A698]={key="U03AB80_body",x={2},y=7},
[0xC5A9AE]={key="U03ADC8_body",x={2},y=7},
[0xC5B291]={key="U03B72C_body",x={2},y=7},
[0xDAF6C1]={key="D03B3CF_body",x={2},y=7},
[0xC4FBA0]={key="U01189E",x={9},y=2},
[0xC4FBE2]={key="U0118C0",x={9},y=2},
[0xC4FC2C]={key="U0118E0",x={9},y=2},
[0x87AE82]={key="U03AE82",x={2,3},y=2},
[0x87AE62]={key="U03AE62",x={2},y=2},
[0x87AB66]={key="U03AB66",x={2},y=2},
[0x87AAFE]={key="U03AAFE_body",x={3},y=7},
[0x87BD28]={key="U03BD28_body",x={4},y=7},
[0x87AB80]={key="U03AB80_body",x={2},y=7},
[0x87ADC8]={key="U03ADC8_body",x={2},y=7},
[0x87B72C]={key="U03B72C_body",x={2},y=7},
}
emu.addMemoryCallback(function()
 local p=emu.readWord(0xA1,emu.memType.snesMemory)+emu.read(0xA3,emu.memType.snesMemory)*65536
 local e=anchor_map[p];if not e then return end
 local pos=emu.readWord(0x05C2,emu.memType.snesMemory)
 local x=(pos%64)//2;local y=pos//64
 local ok=false;for _,allowed in ipairs(e.x) do if x==allowed then ok=true end end
 assert(ok and y==e.y,string.format('Header/body anchor mismatch %s: %d,%d',e.key,x,y))
 anchor_checks[e.key..'_'..x..'_'..y]=true
 local keys={};for k,_ in pairs(anchor_checks) do keys[#keys+1]='"'..k..'"' end
 local f=assert(io.open(out..'header_checks.json','w'));f:write('['..table.concat(keys,',')..']');f:close()
end,emu.callbackType.exec,0x82E058)
