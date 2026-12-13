emu.addEventCallback(function()
 if frame==50 then
  for i=0,39 do emu.writeWord(0x1B95+i*2,0,emu.memType.snesMemory) end
  for i,id in ipairs({1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,38,39,50,51,56,57,58,59,60,61,67,70,74,83,84,86}) do
   emu.writeWord(0x1B95+(i-1)*2,id+0x0A00,emu.memType.snesMemory)
  end
 end
end,emu.eventType.endFrame)
