-- Fresh boot with copied SRAM; controller-only Begin Adventure route.
local phase='boot'
local since=0
local events={}
local function enter(s)
 if phase~=s then phase=s;since=frame;events[#events+1]=string.format('%d\t%s',frame,s) end
end
emu.addMemoryCallback(function() enter('main') end,emu.callbackType.exec,0x8294EC)
emu.addMemoryCallback(function() enter('slot') end,emu.callbackType.exec,0x829620)
emu.addMemoryCallback(function() enter('field') end,emu.callbackType.exec,0x829656)
local function probe_input(input,f)
 local t=f-since
 if phase=='boot' and f%120==0 then input.start=true
 elseif (phase=='main' or phase=='slot') and t>=150 and t<=165 then input.a=true end
end
emu.addEventCallback(function()
 if frame%100==0 then
  local f=assert(io.open(out..'controller_phases.tsv','w'));f:write(table.concat(events,'\n'));f:close()
 end
end,emu.eventType.endFrame)

local m=emu.memType.snesMemory
local opened=false
local log=assert(io.open(out..'audit.tsv','w'))
local function trace(s) log:write(frame..'\t'..s..'\n'); log:flush() end
emu.addEventCallback(function()
 if frame==2200 then
  local values={99,100,144,255}
  for i,value in ipairs(values) do
   local p=0x066F+(i-1)*0x32
   assert(emu.readWord(p,m)&0x8000~=0)
   emu.write(p+0x10,value,m);emu.write(p+0x11,value,m)
  end
 end
 if frame==2400 then
  for i=0,3 do trace(string.format('hp_mp_slot_%d\t%04X',i+1,emu.readWord(0x67F+i*0x32,m))) end
 end
end,emu.eventType.endFrame)
emu.addMemoryCallback(function()
 if frame<2950 or opened then return end
 opened=true
 emu.writeWord(0x7FF000,4,m);emu.write(0x7FF002,0x2B,m);emu.writeWord(0x7FF003,0xFFFF,m)
 emu.writeWord(0xA9,0xF000,m);emu.writeWord(0xAB,0x7F,m)
 emu.writeWord(0x20,3,m);emu.writeWord(0x22,0,m);emu.writeWord(0x1BE9,0,m)
 local s=emu.getState();s['cpu.k']=0x84;s['cpu.pc']=0x9CFA;emu.setState(s)
 trace('choice_fixture')
end,emu.callbackType.exec,0x83936D)
emu.addMemoryCallback(function()
 if opened then trace(string.format('draw_msg\t%06X',emu.readWord(0xA1,m)+65536*emu.read(0xA3,m))) end
end,emu.callbackType.exec,0x849D29)
emu.addMemoryCallback(function()
 if opened then trace('choice_return\t'..emu.readWord(0x42,m)) end
end,emu.callbackType.exec,0x849D89)
