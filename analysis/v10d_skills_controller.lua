local help=assert(io.open(out..'help_selection.tsv','w'))
help:write('frame\tfunction\tindex\tcursor\n')
for _,addr in ipairs({0x82B3C9,0x82B727,0x82B975}) do
 emu.addMemoryCallback(function(a)
  help:write(string.format('%d\t%06X\t%d\t%04X\n',frame,a,emu.readWord(0x42,emu.memType.snesMemory),emu.readWord(0x620,emu.memType.snesMemory)));help:flush()
 end,emu.callbackType.exec,addr)
end

local steps={{0,""},{3,"down"},{6,"down"},{9,"down"},{12,"down"},{13,"right"},{14,"right"},{11,"up"},{10,"left"},{7,"up"},{4,"up"},{1,"up"},{4,"down"},{7,"down"},{10,"down"},{13,"down"},{16,"down"}}
local observed=-1;local step=1;local started=2250;local matched=nil;local done=nil
local proof=assert(io.open(out..'navigation.tsv','w'));proof:write('frame\tindex\timage\n')
emu.addMemoryCallback(function()
 observed=emu.readWord(0x42,emu.memType.snesMemory)
end,emu.callbackType.exec,8567157)
function probe_input(input,f)
 if f<2250 then return end
 if step>#steps then
  if not done then done=f end
  local age=f-done
  for _,t in ipairs({120,320,520,720}) do if age>=t and age<t+12 then input.b=true end end
  return
 end
 local target=steps[step]
 if observed==target[1] then
  if not matched then matched=f end
  if f-matched>=80 then
   local name=string.format('selected-%02d',target[1])
   local file=assert(io.open(out..name..'.png','wb'));file:write(emu.takeScreenshot());file:close()
   proof:write(string.format('%d\t%d\t%s\n',f,target[1],name));proof:flush()
   step=step+1;started=f;matched=nil
  end
 else
  assert(f-started<650,'Native Help selection did not reach requested adjacent item')
  if target[2]~='' and (f-started)%48<12 then input[target[2]]=true end
 end
end
emu.addEventCallback(function()
 if frame==5900 then assert(step>#steps,'Incomplete Help navigation') end
end,emu.eventType.endFrame)
