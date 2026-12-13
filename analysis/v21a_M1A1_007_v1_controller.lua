
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 local hex='800013ad13c113ce13d9138013cf13c6138013cf13d513d2138013c613d213c913c513ce13c413d3138013c413c913c513c4138e138013a213d513d4138013d713c5138713d213c5138013c413c513d313c313c513ce13c413c113ce13d413d30413cf13c6138013b013c113cc13cd13c113d2138013d413c813c5138013a613d213c513c513cd13c113ce138e138013ae13cf13d413c813c913ce13c7138013d713c913cc13cc138013c213d213c513c113cb138013cf13d513d20413d313d013c913d213c913d413810d0f'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 local s=emu.getState();s['cpu.k']=0x82;s['cpu.pc']=0xFAB5;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
