
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 local hex='800013a113d513d413d513cd13ce138013a313d213cf13c313d513d3138c138013ad13c513c413c913c313cb138c138013a613d213c513ce13c313c8138013ad13c113d213c913c713cf13cc13c4138c0413a213c513cc13cc13c113c413cf13ce13ce13c1138e138e138e139f0d0f'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 local s=emu.getState();s['cpu.k']=0x82;s['cpu.pc']=0xFAB5;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
