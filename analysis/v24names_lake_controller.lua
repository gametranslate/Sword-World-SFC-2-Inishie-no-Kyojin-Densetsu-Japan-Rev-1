
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 local hex='800013ae13cf138e138013a9138013ca13d513d313d4138013ce13c513c513c4138013d913cf13d5138013d413cf138013c513d313c313cf13d213d4138013c1138013d413d213c113d613c513cc13c513d20413d213c513c313cf13d613c513d213c913ce13c7138013c613d213cf13cd138013c113ce138013c913cc13cc13ce13c513d313d3138013d413cf138013b313c813c913c1138c138013c1138013d613c913cc13cc13c113c713c5138013ce13c513c113d20413ac13c113cb13c5138013a113c913d2138e0d0f'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 local s=emu.getState();s['cpu.k']=0x82;s['cpu.pc']=0xFAB5;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
