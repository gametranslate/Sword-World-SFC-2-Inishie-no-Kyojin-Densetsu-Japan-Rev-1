-- Synthetic rendering stress only: six members in each of three copied slots.
-- Never used for gameplay or shipped SRAM. Original ROM remains unchanged.
local allocations={}
emu.addMemoryCallback(function()
 local source={}
 for i=0,49 do source[i]=emu.read(0x66F+i,emu.memType.snesMemory) end
 for i=0,4 do
  emu.write(0x664+i*2,0x13,emu.memType.snesMemory)
  emu.write(0x665+i*2,0x99,emu.memType.snesMemory)
 end
 emu.write(0x66E,0x0F,emu.memType.snesMemory)
 for member=0,5 do
  local base=0x66F+50*member
  for i=0,49 do emu.write(base+i,source[i],emu.memType.snesMemory) end
  emu.write(base+0x10,99,emu.memType.snesMemory)
  emu.write(base+0x11,99,emu.memType.snesMemory)
 end
end,emu.callbackType.exec,0xFE8200)
emu.addMemoryCallback(function()
 local tile=emu.readWord(0x702016,emu.memType.snesMemory)
 assert(tile<0x23E0,'HUD bitmap allocation exceeded large FE buffer')
 allocations[#allocations+1]=tile
 local f=assert(io.open(out..'hud_allocations.json','w'))
 f:write('['..table.concat(allocations,',')..']');f:close()
end,emu.callbackType.exec,0x829968)
