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

local samples={}
local tiny=0
emu.addMemoryCallback(function() tiny=tiny+1 end,emu.callbackType.exec,0x84E305)
emu.addEventCallback(function()
 if not loaded then return end
 local m=emu.memType.snesMemory
 local total=emu.readWord(0x7A1,m)+emu.read(0x7A3,m)*65536
 if frame>=440 and frame<=950 then
  local f=assert(io.open(out..string.format('money-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
 if frame%10==0 then
  local f=assert(io.open(out..'money.tsv','a'));f:write(string.format('%d\t%d\t%d\t%d\n',frame,total,emu.readWord(0x1BE9,m),tiny));f:close()
 end
end,emu.eventType.endFrame)
