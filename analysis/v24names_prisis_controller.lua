
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 local hex='800013b913c513d3138e138013af13d513d2138013ce13c513c913c713c813c213cf13d2138013b013cc13d913d313c913d3138013c913d3138013c213c513c913ce13c7138013c913ce13d613c113c413c513c4138013c213d90413b213cf13c413cf13d213c913cc138e138013b713c5138013c813cf13d013c513c4138013d413cf138013c113c913c4138013b013cc13d913d313c913d3138013d713c813c913cc13c5138013d213c513cd13c113c913ce13c913ce13c70413ce13c513d513d413d213c113cc138013c913c6138013d013cf13d313d313c913c213cc13c5138e0d0f'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 local s=emu.getState();s['cpu.k']=0x82;s['cpu.pc']=0xFAB5;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
