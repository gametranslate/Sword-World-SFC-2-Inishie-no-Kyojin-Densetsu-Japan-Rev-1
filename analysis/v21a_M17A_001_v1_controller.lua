
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 local hex='800013a113d513d413d513cd13ce138013a313d213cf13c313d513d3138013d313d513c613c613cf13c313c113d413c513d3138c138013ad13c513c413c913c313cb138013cb13c913cc13cc13d3138013d313cc13cf13d713cc13d9138c0413a613d213c513ce13c313c8138013ad13c113d213c913c713cf13cc13c4138013d013c113d213c113cc13d913da13c513d3138c138013c113ce13c4138013a213c513cc13cc13c113c413cf13ce13ce13c1138013c213d213c913ce13c713d30413cd13c113c413ce13c513d313d3138e0d0413a113cc13cc138013c113d213c5138013c413c513c113c413cc13d9138013d013cf13c913d313cf13ce13cf13d513d3138013c813c513d213c213d3138e0d0f'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 local s=emu.getState();s['cpu.k']=0x82;s['cpu.pc']=0xFAB5;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
