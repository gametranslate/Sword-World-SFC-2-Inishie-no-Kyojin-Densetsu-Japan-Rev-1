local mode=''
local modeAt=0
local lastSeen=-100
local moveStart=0
local aimAt=0
local turn=0
local actionPreferred=false
local studied={}
local inspect=0
local sinceInspect=0
local function mark(name)
 if mode~=name or frame-lastSeen>30 then
  modeAt=frame
  if name=='move' then moveStart=frame end
  if name=='aim' then aimAt=frame end
  if name=='cmd' then say('actor menu '..emu.readWord(0xcc,m)) end
 end
 lastSeen=frame; mode=name
end
for addr,kind in pairs({[0x8F86D6]='move',[0x8DCCC3]='cmd',[0x8F914D]='aim',[0x8F8FCB]='wait'}) do
 emu.addMemoryCallback(function() mark(kind) end,emu.callbackType.exec,addr)
end
if style==30 then
 for addr,sel in pairs({[0x8F9CC0]=4,[0x8F9DF0]=5,[0x8F9CB0]=3,[0x8F904B]=1}) do
  emu.addMemoryCallback(function() inspect=sel;sinceInspect=frame;say('open command '..sel) end,emu.callbackType.exec,addr)
 end
end
emu.addMemoryCallback(function() turn=turn+1;actionPreferred=true end,emu.callbackType.exec,0x8F85BA)
local function pos(actor) return emu.readWord(actor+4,m),emu.readWord(actor+6,m) end
local function targets(actor)
 local x,y=pos(actor);local best=99999;local goal=nil
 for i=6,13 do
  local p=emu.readWord(0x1d00+i*2,m)
  if p>=0xe78 and p<0x1800 and emu.readWord(p,m)&0x8000~=0 and emu.read(p+0x10,m)>0 then
   local gx,gy=pos(p);local d=math.abs(x-gx)+math.abs(y-gy)
   if d<best then best=d;goal=p end
  end
 end
 return goal,best
end
local function keyFor(dx,dy,vertical)
 if dy~=0 and (vertical or dx==0) then return dy>0 and 'down' or 'up' end
 if dx~=0 then return dx>0 and 'right' or 'left' end
 return nil
end
local function tactical(input)
 if not invoked then return end
 local n=frame-modeAt
 local idx=emu.readWord(0x1d98,m)
 local actor=idx<=26 and emu.readWord(0x1d00+idx,m) or 0
 if inspect>0 then
  local age=frame-sinceInspect
  if age<30 then return end
  if (frame-lastSeen<4 and mode=='cmd') or age>640 then inspect=0
  else
   if age%60==0 then
    if age<=180 then input.down=true
    elseif age<450 and inspect==4 then input.a=true
    else input.b=true end
   end
   return
  end
 end
 if frame-lastSeen>4 or actor<0x66f or actor>0x1400 then
  input.a=frame%46==0;return
 end
 local goal,dist=targets(actor)
 local x,y=pos(actor)
 local gx,gy=x,y;if goal then gx,gy=pos(goal) end
 if n%23~=6 then return end
 local key=nil
 if mode=='move' then
  if n<35 then return end
  if dist>16 and n<180 and goal then
   key=keyFor(gx-x,gy-y,(n//46)%2==0)
  else key='a' end
 elseif mode=='cmd' then
  if n<58 then return end
  local cur=emu.readWord(0x42,m)
  local want=2
  if dist>24 or not actionPreferred then want=0 end
  if style==30 and not studied[actor] then
   want=({[0x66f]=3,[0x6a1]=4,[0x6d3]=5,[0x705]=1})[actor] or want
  end
  if cur%2~=want%2 then key=want%2==1 and 'right' or 'left'
  elseif cur<want then key='down'
  elseif cur>want then key='up'
  else key='a';if want~=2 and want~=0 then studied[actor]=true end end
  if n==75 then say(string.format('cmd %d want %d dist %d actor %x target %x',cur,want,dist,actor,goal or 0)) end
 elseif mode=='wait' then
  if n<45 then return end
  key='a'
 elseif mode=='aim' then
  if n<38 then return end
  local cx,cy=emu.readWord(0x1d8e,m),emu.readWord(0x1d90,m)
  if n>230 or not goal then actionPreferred=false;key='b'
  else key=keyFor(gx-cx,gy-cy,(n//23)%2==0) or 'a' end
 end
 if key then input[key]=true end
end

