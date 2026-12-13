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
