
local injected=false
emu.addEventCallback(function()
 if load_state and not loaded then return end
 if frame==20 and not injected then
  injected=true
  for i,v in ipairs({0x11,0x14,0x2A,0x01,0,0}) do emu.write(0x1B94+i,v,emu.memType.snesMemory) end
  local f=assert(io.open(out..'fixture.txt','w'));f:write('Synthetic isolated inventory: Greataxe(20), Mage Staff(1). Four original members unchanged.');f:close()
 end
end,emu.eventType.endFrame)
local function capture(f)
 return (f>=1898 and f<=2070) or (f>=2298 and f<=2470) or (f>=2698 and f<=2870) or (f>=3098 and f<=3270)
end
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
local tm=assert(io.open(out..'timing.tsv','w'))
local function r(a) return emu.readWord(a,emu.memType.snesMemory) end
for _,a in ipairs({0x83EB64,0x83EB76,0xFEC300,0xFEC020,0x82E44D,0x82E607,0x84E305,0x82CAE0,0x839D64}) do
 emu.addMemoryCallback(function(addr)
  if load_state and not loaded then return end
  local s=emu.getState()
  tm:write(string.format('%d\t%06X\t%s\t%04X\t%04X\t%04X\t%04X\t%04X\t%04X\n',frame,addr,tostring(s['masterClock'] or s['memoryManager.masterClock']),s['cpu.a'],r(0x40),r(0x42),r(0x3A),r(0x05C4),r(0x1BE9)))
 end,emu.callbackType.exec,a)
end
emu.addEventCallback(function() if frame%60==0 then tm:flush() end end,emu.eventType.endFrame)
