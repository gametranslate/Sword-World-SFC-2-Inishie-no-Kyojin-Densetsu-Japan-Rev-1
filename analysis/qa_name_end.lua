-- Test-only: select the END cell after aaaaa was entered through actual keys.
local selected_end=false
emu.addMemoryCallback(function()
 if loaded and frame>=100 and not selected_end then
  selected_end=true
  emu.write(0x42,117,emu.memType.snesMemory)
  emu.write(0x43,0,emu.memType.snesMemory)
  local f=io.open(out..'end_cell_selected.txt','w');f:write(tostring(frame));f:close()
 end
end,emu.callbackType.exec,0x879610)
