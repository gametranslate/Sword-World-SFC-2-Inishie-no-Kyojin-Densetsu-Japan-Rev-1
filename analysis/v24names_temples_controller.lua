
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 local hex='800013b413c513cd13d013cc13c5138013cf13c6138013b013c813c113d213c913d30413b413c513cd13d013cc13c5138013cf13c6138013b213c113c813c413c10413b213c113c813c413c1138713d3138013b413c513c113c313c813c913ce13c713d30d0f'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 local s=emu.getState();s['cpu.k']=0x82;s['cpu.pc']=0xFAB5;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
