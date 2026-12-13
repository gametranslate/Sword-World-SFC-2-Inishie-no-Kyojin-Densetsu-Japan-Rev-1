
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 local hex='800013af13d513d2138013c713cf13c4138013b013c813c113cc13c113d213c913d3138c138013c713cf13c4138013cf13c6138013c613d213c513c513c413cf13cd138c138013c913d3138013cd13cf13d313d40413c713c513ce13c513d213cf13d513d3138e0d0f'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 local s=emu.getState();s['cpu.k']=0x82;s['cpu.pc']=0xFAB5;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
