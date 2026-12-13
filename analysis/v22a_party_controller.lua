-- Fresh boot with copied SRAM; controller-only Begin Adventure route.
local phase='boot'
local since=0
local events={}
local function enter(s)
 if phase~=s then phase=s;since=frame;events[#events+1]=string.format('%d\t%s',frame,s) end
end
emu.addMemoryCallback(function() enter('main') end,emu.callbackType.exec,0x8294EC)
emu.addMemoryCallback(function() enter('slot') end,emu.callbackType.exec,0x829620)
emu.addMemoryCallback(function() enter('field') end,emu.callbackType.exec,0x829656)
local function probe_input(input,f)
 local t=f-since
 if phase=='boot' and f%120==0 then input.start=true
 elseif (phase=='main' or phase=='slot') and t>=150 and t<=165 then input.a=true end
end
emu.addEventCallback(function()
 if frame%100==0 then
  local f=assert(io.open(out..'controller_phases.tsv','w'));f:write(table.concat(events,'\n'));f:close()
 end
end,emu.eventType.endFrame)

local m=emu.memType.snesMemory
local function rw(a) return emu.readWord(a,m) end
local samples=assert(io.open(out..'menu.tsv','w'))
local calls=assert(io.open(out..'menu_calls.tsv','w'))
for _,addr in ipairs({0x83941B,0x82DDE3,0x82FAD2,0x82DDCB,0x82DBA5,0xFEE100,0xFEE180,0x82E44D,0x8090BF,0x81F62D}) do
 emu.addMemoryCallback(function()
  if frame<2000 then return end
  local s=emu.getState();local sp=s['cpu.sp']
  calls:write(string.format('%d %06X %04X %04X %04X %04X %04X %04X %04X\n',frame,addr,rw(0x061A),rw(0x70205C),rw(0x702060),rw(sp+1),rw(sp+3),rw(sp+5),rw(sp+7)))
 end,emu.callbackType.exec,addr)
end
emu.addEventCallback(function()
 local s=emu.getState()
 samples:write(string.format('%d %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %s %s %s %s\n',frame,rw(0x061A),rw(0x70205C),rw(0x702060),rw(0x1BE5),rw(0x066F),rw(0x06A1),rw(0x1B95),rw(0xA0),rw(0x4372),rw(0x7E4042),tostring(s['ppu.window[1].left']),tostring(s['ppu.window[1].right']),tostring(s['ppu.forcedBlank']),tostring(s['ppu.screenBrightness'])))
 if (frame>=2496 and frame<=2570) or (frame>=3748 and frame<=3790) or (frame>=6748 and frame<=6790) then
  local f=assert(io.open(out..string.format('close-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
 if frame%50==0 then samples:flush();calls:flush() end
end,emu.eventType.endFrame)
