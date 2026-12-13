local function capture(f) return f>=80 and f<=400 and f%5==0 end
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

local curs=assert(io.open(out..'cursors.tsv','w'))
emu.addEventCallback(function()
 if load_state and not loaded then return end
 curs:write(string.format('%d\t%04X\t%04X\t%04X\t%04X\t%04X\t%04X\t%04X\n',frame,emu.readWord(0x620,emu.memType.snesMemory),emu.readWord(0x624,emu.memType.snesMemory),emu.readWord(0x628,emu.memType.snesMemory),emu.readWord(0x62c,emu.memType.snesMemory),emu.readWord(0x7e43e8,emu.memType.snesMemory),emu.readWord(0x1ff8,emu.memType.snesMemory),emu.readWord(0x1ffa,emu.memType.snesMemory)))
 if frame%30==0 then curs:flush() end
end,emu.eventType.endFrame)
