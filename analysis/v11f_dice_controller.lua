-- Test-only controller automation, no RAM writes or RNG forcing.
local phase='create'
local since=0
local rolls=0
local rounds=0
local palette_samples=0
local palette_errors=0
local active_samples=0
local active_errors=0
local palette_log=assert(io.open(out..'palette_samples.tsv','w'))
palette_log:write('frame\tphase\tblack\twhite\n')
local milestones={}
local function enter(value)
 if phase~=value then
  phase=value;since=frame
  milestones[#milestones+1]={phase=value,frame=frame,rolls=rolls,rounds=rounds}
 end
end
emu.addMemoryCallback(function() enter('create') end,emu.callbackType.exec,0x87A1A9)
emu.addMemoryCallback(function()
 rolls=rolls+1;enter('dice');since=frame
end,emu.callbackType.exec,0xC0DC00)
emu.addMemoryCallback(function() rounds=rounds+1;enter('rolled') end,emu.callbackType.exec,0x87A33A)
emu.addMemoryCallback(function() enter('results') end,emu.callbackType.exec,0x879A48)
local function probe_input(input,f)
 local elapsed=f-since
 if phase=='create' and elapsed==100 then input.a=true
 elseif phase=='dice' and elapsed>0 and elapsed%30==0 then input.a=true
 elseif phase=='rolled' and elapsed==100 then input.a=true
 elseif phase=='results' and rounds<2 then
  if elapsed==100 then input.right=true end
  if elapsed==200 then input.a=true end
 end
end
emu.addEventCallback(function()
 if not loaded then return end
 if frame>10 and frame%30==0 then
  palette_samples=palette_samples+1
  local black=emu.readWord(60,emu.memType.snesCgRam)
  local white=emu.readWord(62,emu.memType.snesCgRam)
  if black~=0 or white~=0x7FFF then palette_errors=palette_errors+1 end
  palette_log:write(string.format('%d\t%s\t%04X\t%04X\n',frame,phase,black,white));palette_log:flush()
  if phase=='dice' then
   active_samples=active_samples+1
   if black~=0 or white~=0x7FFF then active_errors=active_errors+1 end
  end
 end
 if phase=='results' and frame-since==50 then
  local f=assert(io.open(out..'result-round-'..rounds..'.png','wb'));f:write(emu.takeScreenshot());f:close()
 end
 if phase=='results' and rounds==1 and frame-since==150 then
  local f=assert(io.open(out..'choice-no.png','wb'));f:write(emu.takeScreenshot());f:close()
 end
 if frame%100==0 then
  local f=assert(io.open(out..'dice_checks.json','w'))
  f:write(string.format('{"rounds":%d,"rolls":%d,"phase":"%s","palette_samples":%d,"palette_errors":%d,"dice_palette_samples":%d,"dice_palette_errors":%d}',rounds,rolls,phase,palette_samples,palette_errors,active_samples,active_errors));f:close()
  local m=assert(io.open(out..'milestones.tsv','w'));m:write('phase\tframe\trolls\trounds\n')
  for _,v in ipairs(milestones) do m:write(string.format('%s\t%d\t%d\t%d\n',v.phase,v.frame,v.rolls,v.rounds)) end
  m:close()
 end
end,emu.eventType.endFrame)
-- Passive runtime assertion of padding emitted by the 65816 FE formatter.
local pending=nil
local samples=0;local errors=0;local centered=0;local right=0
local source_reads=0
local source_value=nil
emu.addMemoryCallback(function()
 local ptr=emu.readWord(0xA1,emu.memType.snesMemory)+emu.read(0xA3,emu.memType.snesMemory)*65536
 local count=emu.read(ptr+3,emu.memType.snesMemory)
 assert(count>=1 and count<=4,'Number control exceeds native scratch buffer')
 local address=emu.readWord(ptr,emu.memType.snesMemory)+emu.read(ptr+2,emu.memType.snesMemory)*65536
 local fmt=emu.read(ptr+4,emu.memType.snesMemory)
 local value=0
 for i=0,count-1 do value=value+emu.read(address+i,emu.memType.snesMemory)*256^i end
 if (fmt&128)~=0 and value>=256^count/2 then value=value-256^count end
 source_value=value
 source_reads=source_reads+1
end,emu.callbackType.exec,0x82F8AC)
local indices={}
emu.addMemoryCallback(function()
 assert(emu.readWord(0x44,emu.memType.snesMemory)==0xB6FA,'Skill cursor table pointer corrupted')
 local idx=emu.readWord(0x42,emu.memType.snesMemory);indices[idx]=true
 local items={};for i=0,8 do if indices[i] then items[#items+1]=tostring(i) end end
 local f=assert(io.open(out..'skill_cursor_checks.json','w'));f:write('{"observed_indices":['..table.concat(items,',')..']}');f:close()
end,emu.callbackType.exec,0x879B7C)
local widths={[48]=7,[49]=7,[50]=7,[51]=7,[52]=8,[53]=7,[54]=7,[55]=7,[56]=7,[57]=7}
local nf=assert(io.open(out..'numeric_samples.tsv','w'))
nf:write('frame\tformat\tdigits\twidth\texpected_padding\tactual_padding\n')
local function pixel_cursor()
 return ((emu.readWord(0x05C2,emu.memType.snesMemory)%64)//2)*8+(emu.readWord(0x702000,emu.memType.snesMemory)%8)
end
emu.addMemoryCallback(function()
 pending=nil
 local ptr=emu.readWord(0xA1,emu.memType.snesMemory)+emu.read(0xA3,emu.memType.snesMemory)*65536
 local fmt=emu.read(ptr,emu.memType.snesMemory)
 if (fmt&0x60)~=0x20 then return end
 local x=emu.getState()['cpu.x'];local w=0;local digits={}
 for i=0,10 do
  local d=emu.read(0x05D7+x+i,emu.memType.snesMemory)
  if d==15 then break end
  d=d+15;assert(widths[d],'Unexpected digit encoding')
  w=w+widths[d];digits[#digits+1]=string.char(d)
 end
 if (fmt&128)~=0 then
  local sp=emu.getState()['cpu.sp']
  -- JML reaches this hook without pushing a return address.
  local neg=(emu.read(sp+1,emu.memType.snesMemory)&1)~=0
  assert(neg==(source_value<0),'Native sign flag disagrees with original source value')
  w=w+(neg and 4 or 6)
  table.insert(digits,1,neg and '-' or '+')
 end
 assert(tonumber(table.concat(digits))==source_value,'Rendered digits disagree with original source value')
 local pad=math.max(0,(fmt&15)*8-w)
 if (fmt&16)~=0 then pad=pad//2;centered=centered+1 else right=right+1 end
 pending={fmt=fmt,start=pixel_cursor(),pad=pad,width=w,digits=table.concat(digits)}
end,emu.callbackType.exec,0xFE9500)
emu.addMemoryCallback(function()
 if not pending then return end
 local p=pending;pending=nil;local actual=pixel_cursor()-p.start
 samples=samples+1;if actual~=p.pad then errors=errors+1 end
 nf:write(string.format('%d\t%02X\t%s\t%d\t%d\t%d\n',frame,p.fmt,p.digits,p.width,p.pad,actual));nf:flush()
 local f=assert(io.open(out..'numeric_checks.json','w'))
 f:write(string.format('{"samples":%d,"errors":%d,"centered":%d,"right_aligned":%d,"source_reads":%d}',samples,errors,centered,right,source_reads));f:close()
 assert(actual==p.pad,'FE measured numeric padding disagrees with runtime cursor')
end,emu.callbackType.exec,0x82F92B)
local ready_since=nil
local ready_round=0
local die_samples=0
emu.addMemoryCallback(function() ready_since=frame;ready_round=ready_round+1 end,emu.callbackType.exec,0xFE9C40)
emu.addMemoryCallback(function()
 die_samples=die_samples+1
 local f=assert(io.open(out..'dice-position.tsv','a'))
 f:write(string.format('%d\t%d\t%04X\n',frame,emu.readWord(0x1E6C,emu.memType.snesMemory),emu.readWord(0x1E68,emu.memType.snesMemory)));f:close()
end,emu.callbackType.exec,0xC0DC00)
emu.addEventCallback(function()
 if ready_since and frame-ready_since>=5 and frame-ready_since<95 then
  assert(emu.readWord(0x061A,emu.memType.snesMemory)==1,'Ready cursor disabled')
  assert(emu.readWord(0x0620,emu.memType.snesMemory)==0x061C,'Ready cursor not at Create')
  local f=assert(io.open(out..string.format('ready-%d-%03d.png',ready_round,frame-ready_since),'wb'));f:write(emu.takeScreenshot());f:close()
 end
end,emu.eventType.endFrame)
-- Test-only: the native dice's opaque background color must equal the window.
local background_samples=0
local active_rolls=0
local in_roll=false
emu.addMemoryCallback(function() in_roll=true;active_rolls=active_rolls+1 end,emu.callbackType.exec,0xC0DC00)
emu.addMemoryCallback(function() in_roll=false end,emu.callbackType.exec,0x87A33A)
emu.addEventCallback(function()
 if loaded and in_roll and frame%10==0 then
  local native=emu.readWord(2,emu.memType.snesCgRam)
  local dice=emu.readWord(42,emu.memType.snesCgRam)
  assert(native==dice and native~=0,'Dice backdrop differs from native window')
  background_samples=background_samples+1
 end
 if frame%100==0 then
  local f=assert(io.open(out..'dice_background_checks.json','w'))
  f:write(string.format('{"active_rolls":%d,"samples":%d,"background_matches":true}',active_rolls,background_samples));f:close()
 end
end,emu.eventType.endFrame)
