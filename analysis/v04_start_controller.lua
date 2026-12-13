-- Controller-only Start -> END checks. No ROM/RAM injection.
local phase='boot';local since=0;local checks={}
local function enter(s) if phase~=s then phase=s;since=frame end end
for a,s in pairs({[0x8294EC]='main',[0x82968F]='slot',[0x87960C]='name',[0x879708]='gender'}) do
 emu.addMemoryCallback(function() enter(s) end,emu.callbackType.exec,a)
end
local function probe_input(input,f)
 local t=f-since
 if phase=='boot' and f%120==0 then input.start=true
 elseif phase=='main' then if t==100 then input.down=true elseif t==200 then input.a=true end
 elseif phase=='slot' and t==100 then input.a=true
 elseif phase=='name' then
  if t==100 or t==500 then input.start=true
  elseif t==200 or t==400 or t==600 then input.a=true
  elseif t==300 then input.up=true end
 end
end
emu.addEventCallback(function()
 local t=frame-since
 if phase=='name' and (t==150 or t==250 or t==550) then
  local index=emu.readWord(0x42,emu.memType.snesMemory)
  assert(index==0x75,'Start failed to move to END, or empty A escaped')
  checks[#checks+1]=string.format('{"phase":"name","elapsed":%d,"index":%d}',t,index)
  local f=assert(io.open(out..'start-'..t..'.png','wb'));f:write(emu.takeScreenshot());f:close()
 elseif phase=='gender' and t==50 then
  checks[#checks+1]='{"phase":"gender","native_a_confirmation":true}'
 end
 if frame%100==0 then
  local f=assert(io.open(out..'start_checks.json','w'));f:write('['..table.concat(checks,',')..']');f:close()
 end
end,emu.eventType.endFrame)
