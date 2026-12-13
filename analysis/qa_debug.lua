local triggered=false
emu.addMemoryCallback(function()
 if frame>=100 and not triggered then
  triggered=true
  emu.write(0x4A,0x00,emu.memType.snesMemory)
  emu.write(0x4B,0x20,emu.memType.snesMemory)
  local f=io.open(out.."debug_trigger.txt","w");f:write(tostring(frame));f:close()
 end
end,emu.callbackType.exec,0x84B032)
