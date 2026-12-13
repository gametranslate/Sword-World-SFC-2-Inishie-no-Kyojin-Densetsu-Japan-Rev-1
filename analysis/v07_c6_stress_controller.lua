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
