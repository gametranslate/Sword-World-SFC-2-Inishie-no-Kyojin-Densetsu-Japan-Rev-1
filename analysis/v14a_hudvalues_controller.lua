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

local setvalues=false
emu.addEventCallback(function()
 if not loaded or setvalues or frame<25 then return end
 setvalues=true
 local values={{44,44},{99,99},{14,18},{24,22},{0,0},{11,7}}
 for i,v in ipairs(values) do
  emu.write(0x66F+(i-1)*0x32+0x10,v[1],emu.memType.snesMemory)
  emu.write(0x66F+(i-1)*0x32+0x11,v[2],emu.memType.snesMemory)
 end
end,emu.eventType.endFrame)
local samples=assert(io.open(out..'frames.tsv','w'))
local writes=assert(io.open(out..'window_writes.tsv','w'))
local function r(a) return emu.readWord(a,emu.memType.snesMemory) end
local calls=assert(io.open(out..'dialogue_calls.tsv','w'))
for _,a in ipairs({0x81F66A,0x81F717,0x81F62D,0x8090BF,0xFEB700}) do
 emu.addMemoryCallback(function(addr)
  if load_state and not loaded then return end
  if addr~=0xFEB700 then calls:write(string.format('%d\t%06X\t%04X\t%04X\n',frame,addr,r(0x061A),r(0x70205C)));calls:flush() end
 end,emu.callbackType.exec,a)
end
for _,a in ipairs({0x2129,0x061A,0x1BE5}) do
 emu.addMemoryCallback(function(addr,value)
  if load_state and not loaded then return end
  local s=emu.getState()
  writes:write(string.format('%d\t%06X\t%04X\t%02X:%04X\t%04X\t%04X\n',frame,addr,value,s['cpu.k'],s['cpu.pc'],r(0x061A),r(0x1BE5)))
 end,emu.callbackType.write,a,a,emu.memType.snesMemory)
end
emu.addEventCallback(function()
 if load_state and not loaded then return end
 local s=emu.getState()
 samples:write(string.format('%d\t%04X\t%04X\t%04X\t%04X\t%s\t%s\t%s\t%s\t%04X\t%04X\n',frame,r(0x061A),r(0x1BE5),r(0xA0),r(0x5c6),tostring(s['ppu.window[1].right']),tostring(s['ppu.window[1].left']),tostring(s['ppu.forcedBlank']),tostring(s['ppu.screenBrightness']),r(0x70205C),r(0x70205E)))
 if (frame>=95 and frame<=210) or (frame>=345 and frame<=500) or (frame>=695 and frame<=730) then
  local f=assert(io.open(out..string.format('frame-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
 if frame%30==0 then samples:flush();writes:flush() end
end,emu.eventType.endFrame)
