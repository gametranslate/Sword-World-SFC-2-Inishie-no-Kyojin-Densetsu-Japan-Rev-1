
local selection=nil
local selectedAt=nil
local triggered=nil
local enhancement=false
local targets=0
emu.addMemoryCallback(function() targets=targets+1 end,emu.callbackType.exec,0x808C74)
emu.addMemoryCallback(function() selection=emu.readWord(0x42,emu.memType.snesMemory) end,emu.callbackType.exec,0x83C1D1)
emu.addMemoryCallback(function() enhancement=true end,emu.callbackType.exec,0xFEED00)
function probe_input(input,f)
 if f<2300 then return end
 if not triggered then
  if selection==6 then
   if not selectedAt then selectedAt=f end
   if f-selectedAt>=100 then input.a=true;triggered=f end
  elseif selection~=nil and (f-2300)%48<12 then input.down=true end
 else
  local age=f-triggered
  for _,e in ipairs({{0,'a'},{400,'a'},{800,'a'},{1200,'right'},{1500,'left'},{1800,'down'},{2200,'b'},{2600,'b'}}) do
   if age>=e[1] and age<e[1]+12 then input[e[2]]=true end
  end
 end
end
emu.addEventCallback(function()
 if frame==6500 then assert(enhancement,'Enhancement routine was not reached');assert(targets>0,'Spell never reached native unit target selection');local f=assert(io.open(out..'target_calls.json','w'));f:write(string.format('{"target_calls":%d}',targets));f:close() end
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
