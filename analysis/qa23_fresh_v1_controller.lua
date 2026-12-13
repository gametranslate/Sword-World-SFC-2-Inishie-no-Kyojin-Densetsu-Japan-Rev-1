-- Start with an unused ROM basename and empty SRAM. Controller input only.
local phase='boot'
local since=0
local registered=false
local phases=assert(io.open(out..'phases.tsv','w'))
local function enter(p)
 if phase~=p then
  phase=p;since=frame;phases:write(frame..'\t'..p..'\n');phases:flush()
 end
end
for addr,p in pairs({[0x8294EC]='main',[0x82968F]='createSlot',[0x87960C]='name',
 [0x879708]='gender',[0x8797D3]='race',[0x8798B4]='mode',[0x87A1A9]='manual',
 [0xC0DC00]='rolling',[0x87A33A]='rolled',[0x879A48]='results',
 [0x829620]='beginSlot',[0x829656]='field'}) do
 emu.addMemoryCallback(function() enter(p) end,emu.callbackType.exec,addr)
end
local function probe_input(input,f)
 local t=f-since
 if phase=='boot' then input.start=f%120==0
 elseif phase=='main' then
  if not registered then input.down=t==100 else input.up=t==100 end
  input.a=t==200
 elseif phase=='createSlot' then
  if registered then input.b=t%120==80 else input.a=t==120 end
 elseif phase=='name' then
  input.a=t==150 or t==350;input.start=t==250
 elseif phase=='gender' or phase=='race' then input.a=t==120
 elseif phase=='mode' then input.down=t==100;input.a=t==200
 elseif phase=='manual' then input.a=t==120
 elseif phase=='rolling' then input.a=t%30==15
 elseif phase=='rolled' then input.a=t==100
 elseif phase=='results' then
  input.a=t==150 or t==550 or t==1000 or t==1500
  if t==1000 then registered=true end
  input.b=t==1900 or t==2100
 elseif phase=='beginSlot' then input.a=t==200
 elseif phase=='field' then
  -- Wait for the map to finish its entry sequence before opening the menu.
  local seq={[1400]='x',[1600]='b',[1900]='x',[2150]='a',[2550]='b',[2900]='b',
    [3200]='x',[3400]='right',[3550]='down',[3750]='a',[4050]='down',[4250]='a',
    [4650]='b',[4950]='b',[5250]='b'}
  if seq[t] then input[seq[t]]=true end
 end
end
emu.addEventCallback(function()
 if phase=='field' and frame-since>=1596 and frame-since<=1650 then
  local f=assert(io.open(out..string.format('fresh-close-%05d.png',frame),'wb'))
  f:write(emu.takeScreenshot());f:close()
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
