-- Synthetic WRAM fixture. The release ROM and live SRAM are never modified.
local injected=false
emu.addMemoryCallback(function()
 if injected then return end
 injected=true
 local source={}
 for i=0,49 do source[i]=emu.read(0x66F+i,emu.memType.snesMemory) end
 for i=0,4 do
  emu.write(0x664+i*2,0x13,emu.memType.snesMemory)
  emu.write(0x665+i*2,0x94,emu.memType.snesMemory) -- 4: widest selectable glyph
 end
 emu.write(0x66E,0x0F,emu.memType.snesMemory)
 for member=0,5 do
  local base=0x66F+50*member
  for i=0,49 do emu.write(base+i,source[i],emu.memType.snesMemory) end
  emu.write(base+0x10,44,emu.memType.snesMemory)
  emu.write(base+0x11,44,emu.memType.snesMemory)
 end
end,emu.callbackType.exec,0xFEB000)
emu.addEventCallback(function()
 if frame==2400 then
  assert(injected,'Six-member fixture did not execute')
  assert(emu.readWord(0x702008,emu.memType.snesMemory)==0,'Compact cache overflow')
  local last=emu.readWord(0x702022,emu.memType.snesMemory)
  assert(last<0x23E0,'HUD exhausted temporary bitmap pool')
  local f=assert(io.open(out..'stress.json','w'))
  f:write(string.format('{"members":6,"name":"44444","hp":44,"mp":44,"bitmap_end":%d}',last));f:close()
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
