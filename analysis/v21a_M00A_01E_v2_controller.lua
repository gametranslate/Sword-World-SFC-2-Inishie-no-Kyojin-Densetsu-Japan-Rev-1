
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 local hex='800013b713c113c913d4138013c1138013cd13cf13cd13c513ce13d4138e0413b913cf13d5138713d213c5138013d413d513d213ce13c913ce13c7138013c413cf13d713ce138013c1138013ca13cf13c2139f0413b413c813c113d4138713cc13cc138013d213d513c913ce138013cf13d513d2138013ce13c113cd13c5138013c113d3138013c113c413d613c513ce13d413d513d213c513d213d313810d0f'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 local s=emu.getState();s['cpu.k']=0x82;s['cpu.pc']=0xFAB5;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
