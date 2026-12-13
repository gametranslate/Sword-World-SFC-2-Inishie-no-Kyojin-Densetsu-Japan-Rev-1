
local message=0
local sources={9672148,9693722}
emu.addMemoryCallback(function()
 if not loaded then return end
 local m=emu.memType.snesMemory
 if emu.readWord(0xA1,m)==0xB8F6 and emu.readWord(0xA3,m)==0x88 then
  message=message+1;local p=sources[math.min(message,#sources)]
  emu.writeWord(0xA1,p&65535,m);emu.writeWord(0xA3,p>>16,m)
 end
end,emu.callbackType.exec,0x82E058)

local hf=assert(io.open(out..'history.tsv','w'))
emu.addMemoryCallback(function()
 if not loaded then return end
 local m=emu.memType.snesMemory
 emu.writeWord(0x5C6,emu.readWord(0x5C6,m)|0x100,m)
 hf:write(string.format('%d\tlog-enabled\t%04X\n',frame,emu.readWord(0xA5,m)));hf:flush()
end,emu.callbackType.exec,0x82E3F0)
emu.addMemoryCallback(function()
 if not loaded then return end
 hf:write(string.format('%d\tcopy-history\n',frame));hf:flush()
end,emu.callbackType.exec,0x82E42B)
emu.addMemoryCallback(function()
 if not loaded then return end
 local m=emu.memType.snesMemory
 hf:write(string.format('%d\tview\t%02X:%04X\tindex=%d\n',frame,emu.readWord(0xA3,m),emu.readWord(0xA1,m),emu.readWord(0,m)));hf:flush()
end,emu.callbackType.exec,0x82FB00)
emu.addEventCallback(function()
 if not loaded then return end
 if frame%100==0 then
  local f=assert(io.open(out..'history.bin','wb'));local t={}
  for i=0,0x77FF do t[#t+1]=string.char(emu.read(0x710000+i,emu.memType.snesMemory)) end
  f:write(table.concat(t));f:close()
 end
end,emu.eventType.endFrame)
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
