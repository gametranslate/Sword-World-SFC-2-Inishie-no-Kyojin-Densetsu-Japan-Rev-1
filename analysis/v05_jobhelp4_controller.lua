-- Controller-only navigation with a passive branch witness; no RAM writes.
local entered=false;local returned=false;local entered_at=0;local ready_at=nil
local function proof()
 local f=assert(io.open(out..'jobhelp_checks.json','w'))
 f:write(string.format('{"entered":%s,"returned":%s,"entered_at":%d,"frame":%d}',tostring(entered),tostring(returned),entered_at,frame));f:close()
end
emu.addMemoryCallback(function()
 assert(emu.readWord(0x42,emu.memType.snesMemory)==8,'Wrong skill-menu selection')
 entered=true;entered_at=frame;proof()
end,emu.callbackType.exec,0x879C73)
emu.addMemoryCallback(function() returned=true;proof() end,emu.callbackType.exec,0x879C7A)
local function probe_input(input,f)
 if f<100 or returned then return end
 if not entered then
  if emu.readWord(0x42,emu.memType.snesMemory)==8 then
   if not ready_at then ready_at=f end
   if f-ready_at>=60 and (f-ready_at)%60<3 then input.a=true end
  elseif f%60<3 then input.down=true end
 elseif f-entered_at>=300 and (f-entered_at)%300<3 then input.a=true end
end

local anchor_checks={}
local anchor_map={
[0xC4FA35]={key="U01159F",x={3},y=2},
[0xC4FAFE]={key="U01167C",x={9},y=3},
[0xC4FB27]={key="U011725",x={9},y=3},
[0xC4FB52]={key="U0117E0",x={9},y=2},
[0xC4FB88]={key="U011837",x={9},y=2},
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
[0xC4FBBC]={key="U01189E",x={9},y=2},
[0xC4FBFE]={key="U0118C0",x={9},y=2},
[0xC4FC48]={key="U0118E0",x={9},y=2},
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
