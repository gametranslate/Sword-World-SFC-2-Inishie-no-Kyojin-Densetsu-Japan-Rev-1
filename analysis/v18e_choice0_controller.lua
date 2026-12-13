
local done=false
local choices=assert(io.open(out..'choices.tsv','w'))
emu.addMemoryCallback(function()
 if not loaded then return end
 choices:write(string.format('%d\treturn\t%d\n',frame,emu.readWord(0x42,emu.memType.snesMemory)));choices:flush()
end,emu.callbackType.exec,0x849D89)
emu.addEventCallback(function()
 if loaded and (frame==1200 or frame==1500 or frame==1800) then
  choices:write(string.format('%d\tselection\t%d\n',frame,emu.readWord(0x42,emu.memType.snesMemory)));choices:flush()
 end
end,emu.eventType.endFrame)
emu.addMemoryCallback(function()
 if done or not loaded then return end
 done=true
 local m=emu.memType.snesMemory
 -- Native routine renders message group 0/entry 0, then reaches FFFF sentinel.
 emu.writeWord(0x7FF000,0,m);emu.write(0x7FF002,0,m);emu.writeWord(0x7FF003,0xFFFF,m)
 emu.writeWord(0xA9,0xF000,m);emu.writeWord(0xAB,0x7F,m)
 emu.writeWord(0x20,2,m);emu.writeWord(0x22,0,m);emu.writeWord(0x1BE9,0,m)
 local s=emu.getState();s['cpu.k']=0x84;s['cpu.pc']=0x9CFA;emu.setState(s)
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
