
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 local hex='800013b013c113cc13cd13c113d2138013d413c813c5138013a613d213c513c513cd13c113ce1381138013a9138713cd138013b013c113d213cd13c913c1138c138013c613d213cf13cd138013b013c113cc13cd13c113d2138713d30413d613c913cc13cc13c113c713c5138e0d0f'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 local s=emu.getState();s['cpu.k']=0x82;s['cpu.pc']=0xFAB5;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
