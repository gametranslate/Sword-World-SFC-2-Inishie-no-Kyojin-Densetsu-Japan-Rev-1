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
