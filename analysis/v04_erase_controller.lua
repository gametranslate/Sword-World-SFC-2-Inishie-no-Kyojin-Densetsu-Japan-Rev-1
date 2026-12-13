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
for addr,s in pairs({[0x8294EC]='main',[0x82968F]='slot',[0x829771]='slot',[0xFE9800]='confirm',[0x87960C]='name',
 [0x879708]='gender',[0x8797D3]='race',[0x8798B4]='mode',[0x87A1A9]='manual'}) do
 emu.addMemoryCallback(function() enter(s) end,emu.callbackType.exec,addr)
end
local function probe_input(input,f)
 local t=f-since
 if phase=='boot' then if f%120==0 then input.start=true end
 elseif phase=='main' then
  if t==100 or t==180 then input.down=true elseif t==280 then input.a=true end
 elseif phase=='slot' then if (t>=200 and t<=230) or (t>=500 and t<=530) then input.down=true elseif t>=800 and t<=830 then input.up=true elseif t==1100 then input.a=true end
 elseif phase=='confirm' then
 if t==400 then input.down=true elseif t==600 then input.a=true end
 elseif phase=='name' then
  if t==50 or t==650 then input.start=true end
  if t>=150 and t<=550 and t%100==50 then input.a=true end
 elseif phase=='gender' or phase=='race' then if t==100 then input.a=true end
 elseif phase=='mode' then
  if t==100 or t==180 then input.down=true elseif t==280 then input.a=true end
 end
end
emu.addEventCallback(function()
 if frame%100==0 then
  local f=assert(io.open(out..'controller_phases.tsv','w'))
  f:write(table.concat(events,'\n'));f:close()
 end
end,emu.eventType.endFrame)
