
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 local hex='800013b413c813c5138013d713cf13d213c413d3138013c513ce13d413d213d513d313d413c513c4138013d413cf138013cd13c5138013c113d213c5138013d413c813c513d313c5139a1380138213a913ce138013d413c813c50413c313c113ce13d913cf13ce138013d713c813c513d213c5138013d413c813c5138013d313d513ce138013d313c513d413d3138c138013c113ce138013c913cc13cc13d513d313c913cf13ce138013d313c513c113cc13d3138013c913d40413c113d713c113d9138e13820d0f'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 local s=emu.getState();s['cpu.k']=0x82;s['cpu.pc']=0xFAB5;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
