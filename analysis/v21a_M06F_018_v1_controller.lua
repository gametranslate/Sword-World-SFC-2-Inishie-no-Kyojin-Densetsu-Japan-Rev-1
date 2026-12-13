
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 local hex='800013a1138013c313c113ce13d913cf13ce138013d713c813c513d213c5138013d413c813c5138013d313d513ce138013d313c513d413d3138e138e138e0413a913d3138013d413c813c513d213c5138013c1138013c313c113ce13d913cf13ce138013cc13c913cb13c5138013d413c813c113d4138013ce13c513c113d2138013c813c513d213c5139f0d0f'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 local s=emu.getState();s['cpu.k']=0x82;s['cpu.pc']=0xFAB5;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
