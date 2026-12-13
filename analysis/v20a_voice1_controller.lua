
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 
 local s=emu.getState();s['cpu.k']=131;s['cpu.pc']=37878;emu.setState(s)
 local f=assert(io.open(out..'fixture.txt','w'));f:write('Private CPU entry fixture 0x8393f6; ROM unchanged, copied SRAM only.');f:close()
end,emu.callbackType.exec,0x83936D)

local replaced=false
emu.addMemoryCallback(function()
 if not loaded or replaced then return end
 local p=emu.readWord(0xA1,emu.memType.snesMemory)+65536*emu.read(0xA3,emu.memType.snesMemory)
 if p~=0x839439 then return end
 replaced=true
 local hex='000002021c0a030000000100020801011e0c0e0180151813ae13cf138013c713cf13cf13c4138e138013a813c5138013c413cf13c513d313ce138713d4138013d713c113ce13d4138013d413cf138013c313c813c113ce13c713c5138e138013b713c5138013c313c113ce138713d40413d713c113d313d413c5138013cd13cf13d213c5138013d413c913cd13c5138e1613a913d4138713d3138013ce13cf138013d513d313c5138e138013a813c5138013c813c113d3138013ce13cf138013c913ce13d413c513ce13d413c913cf13ce138013cf13c6138013c313c813c113ce13c713c913ce13c7138013c813c913d30413cd13c913ce13c4138e138013b713c5138013c313c113ce138713d4138013d313d013c513ce13c4138013c113ce13d9138013cd13cf13d213c5138013d413c913cd13c5138013cf13ce138013d413c813c913d3138e1713b413c813c913d3138013c913d3138013c613d513d413c913cc13c5138e138013a813c5138013c813c113d3138013ce13cf138013c413c513d313c913d213c5138013d413cf138013c313c813c113ce13c713c5138e138013b713c50413c313c113ce13ce13cf13d4138013d013c513d213d313c913d313d4138013c613cf13d213c513d613c513d2138e140d0f'
 for i=1,#hex,2 do emu.write(0x7FE000+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 emu.writeWord(0xA1,0xE000,emu.memType.snesMemory);emu.writeWord(0xA3,0x7F,emu.memType.snesMemory)
 local f=assert(io.open(out..'fixture.txt','w'));f:write('Private RAM wrapper with exact built bytes for M01E_029; not a natural story route.');f:close()
end,emu.callbackType.exec,0x82DFF8)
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
