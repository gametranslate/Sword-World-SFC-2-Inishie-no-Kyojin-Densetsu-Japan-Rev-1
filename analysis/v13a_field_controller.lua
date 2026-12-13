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
local log=assert(io.open(out..'ui_events.tsv','w'))
local function r(a) return emu.readWord(a,emu.memType.snesMemory) end
for _,a in ipairs({0x81D110,0x81D12C,0x81F717,0x81F7C5,0xFEB000,0x84E305,0x84E357,0x84E2A1,0x84DF5B,0x84C635,0x84CBE7,0x82DB69,0x83E2B8}) do
 emu.addMemoryCallback(function(addr)
  if load_state and not loaded then return end
  local s=emu.getState();local sp=s['cpu.sp']
  log:write(string.format('%d\t%06X\t%04X\t%04X\t%04X\t%04X\t%04X\t%04X\t%04X\t%04X\t%06X\n',frame,addr,r(0x061A),r(0x1BE5),r(0x0620),r(0x0624),r(0x5C2),r(0x5C4),r(0x20),r(0x22),r(sp+1)+emu.read(sp+3,emu.memType.snesMemory)*65536));log:flush()
 end,emu.callbackType.exec,a)
end
emu.addEventCallback(function()
 if frame%30==0 then
  local f=assert(io.open(out..'flags.tsv','a'));f:write(string.format('%d\t%04X\t%04X\t%04X\t%04X\n',frame,r(0x061A),r(0x1BE5),r(0x0620),r(0x0624)));f:close()
 end
end,emu.eventType.endFrame)
