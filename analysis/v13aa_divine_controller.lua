
local injected=false
emu.addEventCallback(function()
 if not loaded or injected or frame<10 then return end
 injected=true
 local mem=emu.memType.snesMemory
 local source={}
 for i=0,49 do source[i]=emu.read(0x66F+i,mem) end
 for n,id in ipairs({131,122,128}) do
  local base=0x66F+50*n
  for i=0,49 do emu.write(base+i,source[i],mem) end
  emu.writeWord(base+2,id,mem)
  local p=emu.readWord(0x89DB88+2*(id-100),mem)
  emu.write(base+16,emu.read(p+8,mem),mem)
  emu.write(base+17,emu.read(p+9,mem),mem)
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
