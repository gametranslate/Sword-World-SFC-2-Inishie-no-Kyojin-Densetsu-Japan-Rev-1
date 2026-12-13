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
