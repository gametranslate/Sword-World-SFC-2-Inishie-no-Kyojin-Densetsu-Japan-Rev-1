
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 
 local hex='800013a9138713cd138013d313cf13d213d213d9138013a9138013c413c513c313c513c913d613c513c4138013d913cf13d5138e138013a113d3138013c613cf13d2138013a713cf13d213c413cf13ce138013c113ce13c4138013d413c813c50413a313c113d213d413c513d213d31387138013a713d513c913cc13c4138e138e138e0d0413a9138713c4138013d313d513d313d013c513c313d413c513c4138013c613cf13d2138013d313cf13cd13c5138013d413c913cd13c5138013d413c813c113d4138013d413c813c513d9138013d713c513d213c50413d713cf13d213cb13c913ce13c7138013d413cf13c713c513d413c813c513d2138e0d0413a213d513d4138013a9138013c313cf13d513cc13c413ce138713d4138013c913ce13d613c513d313d413c913c713c113d413c5138013cf13d013c513ce13cc13d9138c138013d313cf138013a9138013c313cf13ce13c313c513c113cc13c513c40413cd13d9138013c913c413c513ce13d413c913d413d9138e0d0413b413c813c113ce13cb138013d913cf13d5138013c613cf13d2138013c113cc13cc138013d913cf13d513d2138013c813c513cc13d0138c13801900138013c113ce13c40413c613d213c913c513ce13c413d3138e0d0413ae13cf13d7138013d413c813c5138013d213c513d013d513d413c113d413c913cf13ce138013cf13c6138013a513cc13c513cd13c913c1138713d3138013a113d213d413c913d313c113ce13d31387138013a713d513c913cc13c40413d313c813cf13d513cc13c4138013d213c513c313cf13d613c513d2138e0d0f'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 
 local s=emu.getState();s['cpu.k']=130;s['cpu.pc']=64181;emu.setState(s)
 local f=assert(io.open(out..'fixture.txt','w'));f:write('Private CPU entry fixture 0x82fab5; ROM unchanged, copied SRAM only.');f:close()
end,emu.callbackType.exec,0x83936D)
local samples=assert(io.open(out..'frames.tsv','w'))
local calls=assert(io.open(out..'calls.tsv','w'))
local function r(a) return emu.readWord(a,emu.memType.snesMemory) end
for _,a in ipairs({0x8090BF,0xFEB000,0xFEB300,0xFEB600,0xFEC800,0x82E44D,0x82E574,0x82E578,0x81F62D,0x81B6D0,0x84DF5B,0x84DF87,0x828C81,0x828D2C}) do
 emu.addMemoryCallback(function(addr)
  if load_state and not loaded then return end
  local s=emu.getState();local sp=s['cpu.sp']
  calls:write(string.format('%d\t%06X\t%04X\t%04X\t%04X\t%04X\t%04X\t%04X\t%04X\n',frame,addr,s['cpu.a'],r(0x061A),r(0x1BE5),r(0x70205C),sp,r(sp+1),r(sp+3)))
 end,emu.callbackType.exec,a)
end
emu.addEventCallback(function()
 if load_state and not loaded then return end
 local s=emu.getState()
 samples:write(string.format('%d\t%04X\t%04X\t%04X\t%04X\t%s\t%s\t%s\t%s\t%04X\t%02X:%04X\t%04X\t%04X\n',frame,r(0x061A),r(0x1BE5),r(0xA0),r(0x5c6),tostring(s['ppu.window[1].right']),tostring(s['ppu.window[1].left']),tostring(s['ppu.forcedBlank']),tostring(s['ppu.screenBrightness']),r(0x70205C),s['cpu.k'],s['cpu.pc'],r(0x702004),r(0x702060)))
 if capture and capture(frame) then
  local f=assert(io.open(out..string.format('frame-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
 if frame%30==0 then samples:flush();calls:flush() end
end,emu.eventType.endFrame)
local economy=assert(io.open(out..'economy.tsv','w'))
local last_economy=''
emu.addEventCallback(function()
 if load_state and not loaded then return end
 local function r(a) return emu.readWord(a,emu.memType.snesMemory) end
 local values={tostring(r(0x07A1)+65536*emu.read(0x07A3,emu.memType.snesMemory))}
 for a=0x1B95,0x1BE3,2 do values[#values+1]=string.format('%04X',r(a)) end
 for a=0x066F,0x0705,0x32 do values[#values+1]=string.format('%04X',r(a)) end
 local line=table.concat(values,'\t')
 if line~=last_economy then economy:write(tostring(frame)..'\t'..line..'\n');economy:flush();last_economy=line end
end,emu.eventType.endFrame)
