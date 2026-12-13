local log=assert(io.open(out..'events.tsv','w'))
for _,a in ipairs({0x81B6D0,0x81B73B,0x82DBA5,0x82DBB6,0x82DBBD,0xFEB000,0x84DC1F,0x84BF80,0x84C0A6,0x84C303,0x84C381,0x84C515,0x84C584,0x84C187,0x84C1A2,0x84C1B1,0x84C635,0x84CBE7,0x88BECA,0x82E44D}) do
 emu.addMemoryCallback(function(addr)
  if load_state and not loaded then return end
  local s=emu.getState();local sp=s['cpu.sp']
  log:write(string.format('%d\t%d\t%06X\t%04X\t%04X\t%04X\t%04X\t%06X\n',frame,s.masterClock,addr,emu.readWord(0x1BE5,emu.memType.snesMemory),emu.readWord(0x061A,emu.memType.snesMemory),emu.readWord(0x42,emu.memType.snesMemory),s['cpu.ps'],emu.readWord(sp+1,emu.memType.snesMemory)+emu.read(sp+3,emu.memType.snesMemory)*65536));log:flush()
 end,emu.callbackType.exec,a)
end
-- Isolated runtime fixture: provide XP without changing SRAM or ROM.
local seeded=false
local f=assert(io.open(out..'purchase.tsv','w'))
f:write('frame\txp\tfighter\tdex\tpage\tcursor\n')
local function r(a) return emu.read(a,emu.memType.snesMemory) end
emu.addMemoryCallback(function()
 if seeded then return end
 seeded=true
 local actor=emu.readWord(0x079F,emu.memType.snesMemory)
 local id=emu.readWord(actor+2,emu.memType.snesMemory)
 assert(id==100,'Unexpected fixture actor')
 local base=emu.readWord(0x89DB88+(id-100)*2,emu.memType.snesMemory)
 assert(base==0x07AC,'Unexpected actor mapping')
 emu.write(base+0x17,0x20,emu.memType.snesMemory)
 emu.write(base+0x18,0x4E,emu.memType.snesMemory)
 emu.write(base+0x19,0,emu.memType.snesMemory)
end,emu.callbackType.exec,0x84C0A6)
emu.addEventCallback(function()
 if seeded and frame%100==0 then
  f:write(string.format('%d\t%d\t%d\t%d\t%d\t%04X\n',frame,r(0x7C3)+256*r(0x7C4)+65536*r(0x7C5),r(0x7B8),r(0x7B0),r(0xA51),emu.readWord(0x620,emu.memType.snesMemory)));f:flush()
 end
end,emu.eventType.endFrame)
