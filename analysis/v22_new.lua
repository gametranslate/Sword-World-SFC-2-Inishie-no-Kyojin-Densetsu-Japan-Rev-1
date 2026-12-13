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
