-- Controller-only attempt to open an empty record; never writes game RAM.
local phase='boot'
local since=0
local events={}
local function enter(s)
 if phase~=s then phase=s;since=frame;events[#events+1]=string.format('%d\t%s',frame,s) end
end
for addr,s in pairs({[0x8294EC]='main',[0x829620]='slot',[0x829658]='empty_error'}) do
 emu.addMemoryCallback(function() enter(s) end,emu.callbackType.exec,addr)
end
local function probe_input(input,f)
 local t=f-since
 if phase=='boot' then if f%120==0 then input.start=true end
 elseif phase=='main' then if t==150 then input.a=true end
 elseif phase=='slot' then
  if t==150 or t==300 then input.down=true elseif t==450 then input.a=true end
 end
end
emu.addEventCallback(function()
 if frame%100==0 then
  local f=assert(io.open(out..'controller_phases.tsv','w'));f:write(table.concat(events,'\n'));f:close()
 end
end,emu.eventType.endFrame)
