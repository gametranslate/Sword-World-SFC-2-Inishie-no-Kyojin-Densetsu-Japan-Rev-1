
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 emu.writeWord(208,1647,emu.memType.snesMemory)
emu.writeWord(210,1947,emu.memType.snesMemory)
emu.writeWord(1947,32768,emu.memType.snesMemory)
emu.writeWord(1949,253,emu.memType.snesMemory)
emu.writeWord(7185,3072,emu.memType.snesMemory)
emu.writeWord(7847,17,emu.memType.snesMemory)
emu.writeWord(7856,0,emu.memType.snesMemory)
emu.writeWord(7348316,0,emu.memType.snesMemory)
emu.writeWord(7412,32768,emu.memType.snesMemory)

 local s=emu.getState();s['cpu.k']=143;s['cpu.pc']=50669;emu.setState(s)
 local f=assert(io.open(out..'fixture.txt','w'));f:write('Private CPU entry fixture 0x8fc5ed; ROM unchanged, copied SRAM only.');f:close()
end,emu.callbackType.exec,0x83936D)
emu.addMemoryCallback(function() local s=emu.getState();s['cpu.pc']=50981;emu.setState(s) end,emu.callbackType.exec,0x8FC5F1)
local message_ready=false
emu.addMemoryCallback(function()
 message_ready=true
 emu.writeWord(0x4A,0,emu.memType.snesMemory);emu.writeWord(0x4C,0,emu.memType.snesMemory)
 local f=assert(io.open(out..'message.png','wb'));f:write(emu.takeScreenshot());f:close()
end,emu.callbackType.exec,0x8FCB5B)
function probe_input(input,f) if message_ready and f<1300 then input.a=false end end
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
