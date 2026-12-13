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
 elseif phase=='slot' then if t>=100 and t<=105 then input.a=true end
 elseif phase=='name' then
  if t==650 then input.start=true elseif t==850 then input.a=true end
  if t>=150 and t<=550 and t%100==50 then input.a=true end
 elseif phase=='gender' then
   if 0==1 and t==60 then input.right=true elseif t>=150 and t<=155 then input.a=true end
  elseif phase=='race' then
   if t>=60 and t<60+0*130 and (t-60)%130==0 then input.down=true end
   if t>=150+0*130 and t<=155+0*130 then input.a=true end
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

local checks=assert(io.open(out..'creation.tsv','w'))
for _,addr in ipairs({0x87A1A9,0xC0DC00,0x87A269,0x87A2C0,0x87A32C,0x87A33A,0x879A48}) do
 emu.addMemoryCallback(function(a)
  if load_state and not loaded then return end
  local m=emu.memType.snesMemory
  checks:write(string.format('%d\t%06X\t%d\t%d\t%d\t%d\t%04X\t%04X\n',frame,a,emu.readWord(0x1E34,m),emu.readWord(0x1E36,m),emu.readWord(0x1E38,m),emu.readWord(0x1E6C,m),emu.readWord(0x1E68,m),emu.readWord(0x5C9,m)));checks:flush()
 end,emu.callbackType.exec,addr)
end
