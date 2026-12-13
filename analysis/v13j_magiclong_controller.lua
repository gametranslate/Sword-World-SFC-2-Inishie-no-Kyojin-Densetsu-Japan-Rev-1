
local injected=false
local pending=nil
local calls=assert(io.open(out..'preview.tsv','w'))
emu.addEventCallback(function()
 if not loaded or injected or frame<10 then return end
 injected=true
 local m=emu.memType.snesMemory
 -- Player record 89:DB88 points to WRAM $07AC; class fields $10..$13.
 for a=0x7BC,0x7BF do emu.write(a,5,m) end
 emu.write(0x7C1,0x7F,m)
end,emu.eventType.endFrame)
emu.addMemoryCallback(function()
 local m=emu.memType.snesMemory
 if emu.readWord(0x42,m)~=emu.readWord(0x702058,m) then
  pending={frame,emu.readWord(0x42,m)}
 end
end,emu.callbackType.exec,0xFEDC40)
emu.addMemoryCallback(function()
 if pending then
  calls:write(string.format('%d\t%d\t%d\n',pending[1],frame,pending[2]));calls:flush();pending=nil
 end
end,emu.callbackType.exec,0x83BF16)

local scroll_log=assert(io.open(out..'scroll.tsv','w'))
local previous=nil
emu.addMemoryCallback(function()
 if load_state and not loaded then return end
 local m=emu.memType.snesMemory
 local first=emu.readWord(0x3A,m)
 local count=emu.readWord(0x3C,m)
 local rows=emu.readWord(0x3E,m)+1
 local key=string.format('%d\t%d\t%d',first,count,rows)
 if key~=previous then
  scroll_log:write(string.format('%d\t%s\n',frame,key));scroll_log:flush();previous=key
 end
end,emu.callbackType.exec,0xFED940)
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
