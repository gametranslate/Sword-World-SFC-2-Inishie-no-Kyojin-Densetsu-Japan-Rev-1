
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 emu.writeWord(7412,32768,emu.memType.snesMemory)
emu.writeWord(3708,160,emu.memType.snesMemory)
emu.writeWord(3710,240,emu.memType.snesMemory)
emu.writeWord(3741,160,emu.memType.snesMemory)
emu.writeWord(3743,240,emu.memType.snesMemory)
emu.writeWord(3733,160,emu.memType.snesMemory)
emu.writeWord(3735,240,emu.memType.snesMemory)
emu.writeWord(3754,0,emu.memType.snesMemory)

 local s=emu.getState();s['cpu.k']=141;s['cpu.pc']=52673;emu.setState(s)
 local f=assert(io.open(out..'fixture.txt','w'));f:write('Private CPU entry fixture 0x8dcdc1; ROM unchanged, copied SRAM only.');f:close()
end,emu.callbackType.exec,0x83936D)

local events=assert(io.open(out..'battle.tsv','w'))
local commandAt=nil
local commandCount=0
for _,addr in ipairs({0x8F8000,0x8DCC3A,0x8F85BA,0x8FC5BD,0x8FC779,0x8FC725,0x8F8237,0x8F826C}) do
 emu.addMemoryCallback(function(a)
  if a==0x8DCC3A then commandAt=frame;commandCount=commandCount+1 end
  events:write(string.format('%d\t%06X\t%04X\t%04X\n',frame,a,emu.readWord(0x1CF4,emu.memType.snesMemory),emu.readWord(0x067F,emu.memType.snesMemory)));events:flush()
  local f=assert(io.open(out..string.format('battle-%05d-%06X.png',frame,a),'wb'));f:write(emu.takeScreenshot());f:close()
 end,emu.callbackType.exec,addr)
end
function probe_input(input,f)
 if f>=560 and f<572 then input.right=true;return end
 if f<600 then return end
 if f>=2600 then
  emu.writeWord(0x1CF4,emu.readWord(0x1CF4,emu.memType.snesMemory)|4,emu.memType.snesMemory)
  if f<2612 then input.b=true
  elseif commandAt and f-commandAt<250 then
   local age=f-commandAt
   if age>=60 and age<72 then input.up=true end
   if age>=160 and age<172 then input.a=true end
  else input.a=(f%90<12) end
  return
 end
 if commandAt and f-commandAt<600 then
  local age=f-commandAt
  if age>=60 and age<72 then input.down=true end
  if age>=160 and age<172 then input.a=true end
  if age>=400 and age<412 then input.down=true end
  if age>=500 and age<512 then input.a=true end
 elseif f%90<12 then input.a=true end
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
