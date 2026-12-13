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
  emu.write(base+0x10,11+11*member,emu.memType.snesMemory)
  emu.write(base+0x11,7+7*member,emu.memType.snesMemory)
 end
end,emu.callbackType.exec,0xFEB000)
emu.addEventCallback(function()
 if frame==2400 then
  assert(injected,'Six-member fixture did not execute')
  assert(emu.readWord(0x702008,emu.memType.snesMemory)==0,'Compact cache overflow')
  local last=emu.readWord(0x702022,emu.memType.snesMemory)
  assert(last<0x23E0,'HUD exhausted temporary bitmap pool')
  local f=assert(io.open(out..'stress.json','w'))
  f:write(string.format('{"members":6,"name":"44444","hp":[11,22,33,44,55,66],"mp":[7,14,21,28,35,42],"bitmap_end":%d}',last));f:close()
 end
end,emu.eventType.endFrame)

local swaps=assert(io.open(out..'party.tsv','w'))
emu.addEventCallback(function()
 if frame==1300 or frame==1800 or frame==2000 or frame==2500 then
  swaps:write(tostring(frame))
  for i=0,5 do swaps:write(string.format('\t%d/%d',emu.read(0x67F+i*50,emu.memType.snesMemory),emu.read(0x680+i*50,emu.memType.snesMemory))) end
  swaps:write('\n');swaps:flush()
 end
end,emu.eventType.endFrame)
local function capture(f) return f>=90 and f<=150 or f>=1840 and f<=1940 end
local samples=assert(io.open(out..'frames.tsv','w'))
local calls=assert(io.open(out..'calls.tsv','w'))
local function r(a) return emu.readWord(a,emu.memType.snesMemory) end
for _,a in ipairs({0x8090BF,0xFEB000,0xFEB300,0xFEB600,0xFEC800,0x82E44D,0x82E574,0x82E578,0x81F62D,0x81B6D0,0x84DF5B,0x84DF87,0x828C81,0x828D2C}) do
 emu.addMemoryCallback(function(addr)
  if load_state and not loaded then return end
  local s=emu.getState();local sp=s['cpu.sp']
  calls:write(string.format('%d\t%06X\t%04X\t%04X\t%04X\t%04X\t%04X\t%04X\t%04X\n',frame,addr,s['cpu.a'],r(0x061A),r(0x1BE5),r(0x70205C),sp,r(sp+1),r(sp+3)))
 end,emu.callbackType.exec,a)
end
emu.addEventCallback(function()
 if load_state and not loaded then return end
 local s=emu.getState()
 samples:write(string.format('%d\t%04X\t%04X\t%04X\t%04X\t%s\t%s\t%s\t%s\t%04X\t%02X:%04X\t%04X\t%04X\n',frame,r(0x061A),r(0x1BE5),r(0xA0),r(0x5c6),tostring(s['ppu.window[1].right']),tostring(s['ppu.window[1].left']),tostring(s['ppu.forcedBlank']),tostring(s['ppu.screenBrightness']),r(0x70205C),s['cpu.k'],s['cpu.pc'],r(0x702004),r(0x702060)))
 if capture and capture(frame) then
  local f=assert(io.open(out..string.format('frame-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
 if frame%30==0 then samples:flush();calls:flush() end
end,emu.eventType.endFrame)
