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
emu.addMemoryCallback(function()
 local ptr=emu.readWord(0xA1,emu.memType.snesMemory)+emu.read(0xA3,emu.memType.snesMemory)*65536
 local count=emu.read(ptr+3,emu.memType.snesMemory)
 assert(count>=1 and count<=4,'Number control exceeds native scratch buffer')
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

local anchor_checks={}
local anchor_map={
[0xC4FA35]={key="U01159F",x={3},y=2},
[0xC4FAF7]={key="U01167C",x={9},y=3},
[0xC4FB19]={key="U011725",x={9},y=3},
[0xC4FB3D]={key="U0117E0",x={9},y=2},
[0xC4FB6C]={key="U011837",x={9},y=2},
[0xC5A3A3]={key="U03A4CF",x={3},y=2},
[0xC5A59E]={key="U03AA54",x={3},y=2},
[0xC5A5DC]={key="U03AA9B",x={3},y=2},
[0xC5A94E]={key="U03AD82",x={3},y=2},
[0xC5B1DE]={key="U03B64B",x={3},y=2},
[0xC5B771]={key="U03BAB7",x={4},y=2},
[0xC5BAE1]={key="U03BCEB",x={4},y=2},
[0xC5BEF2]={key="U03BFAC",x={7},y=2},
[0xC5A685]={key="U03AB66",x={2},y=2},
[0xC5AAD0]={key="U03AE62",x={2},y=2},
[0xC5AB03]={key="U03AE82",x={2,3},y=2},
[0xC4FA5C]={key="U01159F_body",x={3},y=5},
[0xC5A3DB]={key="U03A4CF_body",x={3},y=7},
[0xC5A5C1]={key="U03AA54_body",x={3},y=7},
[0xDAEDBC]={key="U03AAFE_body",x={3},y=7},
[0xC5A981]={key="U03AD82_body",x={3},y=7},
[0xC5B208]={key="U03B64B_body",x={3},y=7},
[0xC5B795]={key="U03BAB7_body",x={4},y=7},
[0xC5BB16]={key="U03BD28_body",x={4},y=7},
[0xDAF559]={key="D03AEE0_body",x={3},y=8},
[0xC5A698]={key="U03AB80_body",x={2},y=7},
[0xC5A9AE]={key="U03ADC8_body",x={2},y=7},
[0xC5B291]={key="U03B72C_body",x={2},y=7},
[0xDAF6C1]={key="D03B3CF_body",x={2},y=7},
[0xC4FBA0]={key="U01189E",x={9},y=2},
[0xC4FBE2]={key="U0118C0",x={9},y=2},
[0xC4FC2C]={key="U0118E0",x={9},y=2},
[0x87AE82]={key="U03AE82",x={2,3},y=2},
[0x87AE62]={key="U03AE62",x={2},y=2},
[0x87AB66]={key="U03AB66",x={2},y=2},
[0x87AAFE]={key="U03AAFE_body",x={3},y=7},
[0x87BD28]={key="U03BD28_body",x={4},y=7},
[0x87AB80]={key="U03AB80_body",x={2},y=7},
[0x87ADC8]={key="U03ADC8_body",x={2},y=7},
[0x87B72C]={key="U03B72C_body",x={2},y=7},
}
emu.addMemoryCallback(function()
 local p=emu.readWord(0xA1,emu.memType.snesMemory)+emu.read(0xA3,emu.memType.snesMemory)*65536
 local e=anchor_map[p];if not e then return end
 local pos=emu.readWord(0x05C2,emu.memType.snesMemory)
 local x=(pos%64)//2;local y=pos//64
 local ok=false;for _,allowed in ipairs(e.x) do if x==allowed then ok=true end end
 assert(ok and y==e.y,string.format('Header/body anchor mismatch %s: %d,%d',e.key,x,y))
 anchor_checks[e.key..'_'..x..'_'..y]=true
 local keys={};for k,_ in pairs(anchor_checks) do keys[#keys+1]='"'..k..'"' end
 local f=assert(io.open(out..'header_checks.json','w'));f:write('['..table.concat(keys,',')..']');f:close()
end,emu.callbackType.exec,0x82E058)
