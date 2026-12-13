local phase='boot'
local since=0
local field=nil
local command=nil
local round=0
local invoked=false
local bouts=0
local party={}
local m=emu.memType.snesMemory
local function say(s) emu.log(frame..' '..s) end
local function enter(s)
 if s~=phase then phase=s;since=frame;say(s);if s=='field' and not field then field=frame end end
end
for addr,name in pairs({[0x8294EC]='main',[0x829620]='slot',[0x829656]='field'}) do
 emu.addMemoryCallback(function() enter(name) end,emu.callbackType.exec,addr)
end
if scene=='battle' then
 emu.addMemoryCallback(function()
  if invoked or not field or frame-field<400 then return end
  invoked=true
  if style>=2 then
   if style>=20 and style<40 then
    local choice=style%2==0 and 0x0800 or 0x0200
    emu.writeWord(0x1c11,(emu.readWord(0x1c11,m)&0xf1ff)|choice,m)
   end
   for i=0,0x12b do party[i]=emu.read(0x66f+i,m) end
   local s=emu.getState();s['cpu.k']=0x8D;s['cpu.pc']=0x9837;emu.setState(s);say('arena entry');return
  end
  for a,v in pairs({[0x1CF4]=0x8000,[0xE7C]=160,[0xE7E]=240,[0xE9D]=160,[0xE9F]=240,[0xE95]=160,[0xE97]=240,[0xEAA]=0}) do emu.writeWord(a,v,m) end
  local s=emu.getState();s['cpu.k']=0x8D;s['cpu.pc']=0xCDC1;emu.setState(s);say('encounter')
 end,emu.callbackType.exec,0x83936D)
 if style>=2 then
  emu.addMemoryCallback(function()
   bouts=bouts+1
   local stage=style>=40 and (style-35+bouts-1)%9 or (bouts+style-3)%5
   emu.writeWord(0x7f607e,stage,m)
   say('arena opponent tier '..stage)
  end,emu.callbackType.exec,0x8D986A)
  emu.addMemoryCallback(function()
   say('arena result '..emu.readWord(0x7f7108,m))
   for i=0,0x12b do emu.write(0x66f+i,party[i],m) end
   command=nil
   local s=emu.getState();s['cpu.pc']=0x9837;emu.setState(s)
  end,emu.callbackType.exec,0x8D98F4)
 end
 for addr,name in pairs({[0x8F8000]='start battle',[0x8DCC3A]='command',[0x8F85BA]='round',[0x8FC5BD]='attack',[0x8FC779]='dodge',[0x8FC725]='damage',[0x8F8237]='endA',[0x8F826C]='endB'}) do
  emu.addMemoryCallback(function()
   say(name)
   if name=='command' then command=frame;round=round+1 end
  end,emu.callbackType.exec,addr)
 end
end
if scene=='prices' then
 emu.addEventCallback(function()
  if field and frame==field+420 then
   for i,v in ipairs({99,100,144,255}) do
    local a=0x66f+(i-1)*0x32;emu.write(a+16,v,m);emu.write(a+17,v,m)
   end
  end
 end,emu.eventType.endFrame)
 emu.addMemoryCallback(function()
  if not field or frame-field<1100 or invoked then return end;invoked=true
  emu.writeWord(0x7ff000,4,m);emu.write(0x7ff002,0x2b,m);emu.writeWord(0x7ff003,0xffff,m)
  emu.writeWord(0xa9,0xf000,m);emu.writeWord(0xab,0x7f,m)
  emu.writeWord(0x20,3,m);emu.writeWord(0x22,0,m);emu.writeWord(0x1be9,0,m)
  local s=emu.getState();s['cpu.k']=0x84;s['cpu.pc']=0x9cfa;emu.setState(s);say('art selector')
 end,emu.callbackType.exec,0x83936D)
end
-- TACTICAL_DRIVER
emu.addEventCallback(function()
 local input={}
 local function tap(f,key,t) if t>=f and t<f+7 then input[key]=true end end
 if not field then
  if phase=='boot' and frame%120==0 then input.start=true end
  if phase=='main' or phase=='slot' then tap(150,'a',frame-since) end
 else
  local t=frame-field
  if scene=='battle' then
   tap(600,'x',t);tap(800,'a',t)
   if invoked then
    local age=command and frame-command or -1
    if style>=10 then
     tactical(input)
    elseif style>=2 then
     -- Open a command, select a target and let the game resolve the turn.
     -- Periodically return from a free cursor or browse status/magic.
     local choice=(round+style)%7
     if age>=0 and age<430 then
      if choice==0 or choice==4 then tap(38,'up',age)
      elseif choice==2 and style%2==1 then tap(40,'right',age);tap(85,'up',age)
      else tap(40,'down',age) end
      tap(135,'a',age);tap(220,'a',age);tap(320,'a',age)
     else
      local tick=(math.max(0,age-430))%470
      if age<0 then input.a=(frame%76<7)
      else
       tap(20,'b',tick);tap(75,'up',tick);tap(125,'left',tick);tap(185,'a',tick)
       tap(240,'down',tick);tap(325,'a',tick);tap(385,'a',tick);tap(435,'a',tick)
      end
     end
    elseif age>=0 and age<600 then
     tap(60,'down',age);tap(160,'a',age);tap(400,'down',age);tap(500,'a',age)
    else input.a=(frame%(75+style*7)<8) end
   end
  elseif scene=='prices' then
   for i,p in ipairs({{500,'x'},{960,'b'},{1100,'x'},{1300,'a'},{1680,'down'},{1930,'down'},{2230,'up'},{2460,'a'}}) do tap(p[1],p[2],t) end
  elseif scene=='options' then
   local times={600,790,910,1030,1180,1370,1520,1690,1860,2050,2250,2420,2600,2780,2940,3110,3290,3460,3640,3820,4000,4180,4360,4540,4720,4920,5110,5300}
   local keys={'x','right','down','down','a','down','a','up','a','a','down','a','a','down','a','a','down','a','down','down','down','down','down','down','b','b','b','b'}
   for i,f in ipairs(times) do tap(f,keys[i],t) end
  else
   if t>=700 and t<=800 then input.up=true end
   local delta=scene=='guild' and 340 or 420
   for i=0,9 do tap(980+i*delta,'a',t) end
   tap(2350,'down',t);tap(2690,'a',t)
  end
 end
 emu.setInput(input,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 frame=frame+1
 if frame==finish then say('complete');emu.stop(0) end
end,emu.eventType.endFrame)

