"""Exact-ROM Help navigation; retry button pulses until the native selection changes."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])

def events(xs):return [[f,f+11,1,b] for f,b in xs]
state='analysis/v10b_field/checkpoint.mss'
base=[(100,'x'),(300,'right'),(450,'down'),(650,'a')]+[(900+130*i,'down') for i in range(4)]+[(1600,'a')]
plans={
 'stats':(2,0x82B3C9,[(0,'')]+[(i,'down') for i in range(2,16,2)]+[(15,'right')]+[(i,'up') for i in range(13,0,-2)]),
 'skills':(1,0x82B975,[(0,''),(3,'down'),(6,'down'),(9,'down'),(12,'down'),(13,'right'),(14,'right'),(11,'up'),(10,'left'),(7,'up'),(4,'up'),(1,'up'),(4,'down'),(7,'down'),(10,'down'),(13,'down'),(16,'down')])}
for name,(category,addr,steps) in plans.items():
 seq=base+[(1850+120*i,'down') for i in range(category)]+[(2250,'a')]
 plan='{'+','.join('{'+str(i)+','+json.dumps(b)+'}' for i,b in steps)+'}'
 controller=text('analysis/v10_help_observer.lua')+r'''
local steps=PLAN
local observed=-1;local step=1;local started=2250;local matched=nil;local done=nil
local proof=assert(io.open(out..'navigation.tsv','w'));proof:write('frame\tindex\timage\n')
emu.addMemoryCallback(function()
 observed=emu.readWord(0x42,emu.memType.snesMemory)
end,emu.callbackType.exec,ADDRESS)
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
'''.replace('PLAN',plan).replace('ADDRESS',str(addr))
 run(name,6000,dict(load_state=state,input=events(seq)),controller)
observer=text('analysis/v09_observer.lua')
numeric=text('analysis/v09_numeric_observer.lua')+text('analysis/v10_status_observer.lua')
run('actors',3800,dict(load_state='analysis/v10b_partybase/checkpoint.mss',input=events([(100,'x'),(400,'right'),(700,'a'),(1100,'down'),(1350,'down'),(1600,'down'),(1850,'down'),(2100,'down'),(2400,'right'),(2750,'up'),(3100,'left'),(3450,'b')])),observer+numeric)
