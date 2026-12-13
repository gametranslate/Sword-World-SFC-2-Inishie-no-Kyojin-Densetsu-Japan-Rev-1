
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 local hex='800013b413c813c113d4138013cd13d513d313d4138013c213c5138013c913d41381138013a913c6138013c913d4138713d3138013c1138013c313c113ce13d913cf13ce138013d713c813c513d213c5138013d413c813c5138013d313d513ce0413d313c513d413d3138c138013c913d4138013cd13d513d313d4138013c213c5138013d413cf138013d413c813c5138013d713c513d313d4138e0d0f'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 local s=emu.getState();s['cpu.k']=0x82;s['cpu.pc']=0xFAB5;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
