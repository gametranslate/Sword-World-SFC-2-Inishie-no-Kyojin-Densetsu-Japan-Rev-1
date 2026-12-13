"""Sequential exact-SHA field transition and animated currency probes."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+11,1,b] for f,b in xs]
obs=text('analysis/v13_observer.lua')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
inn=f'analysis/{PREFIX}_innwalk/checkpoint.mss'
world=f'analysis/{PREFIX}_exit/checkpoint.mss'
money=r'''
local samples={}
local tiny=0
emu.addMemoryCallback(function() tiny=tiny+1 end,emu.callbackType.exec,0x84E305)
emu.addEventCallback(function()
 if not loaded then return end
 local m=emu.memType.snesMemory
 local total=emu.readWord(0x7A1,m)+emu.read(0x7A3,m)*65536
 if frame>=440 and frame<=950 then
  local f=assert(io.open(out..string.format('money-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
 if frame%10==0 then
  local f=assert(io.open(out..'money.tsv','a'));f:write(string.format('%d\t%d\t%d\t%d\n',frame,total,emu.readWord(0x1BE9,m),tiny));f:close()
 end
end,emu.eventType.endFrame)
'''
run('stayframes',1700,dict(load_state=inn,input=ev([(100,'a'),(300,'down'),(450,'a'),(750,'a')])),obs+money)
run('destination',1900,dict(load_state=world,input=ev([(100,'down'),(400,'a'),(1000,'x'),(1300,'b')]),save_at=1800),obs)
run('temple',1900,dict(load_state=world,input=ev([(100,'down'),(250,'down'),(400,'down'),(550,'down'),(800,'a')]),save_at=1800),obs)
run('destscroll',2500,dict(load_state=world,input=ev([(100+i*130,'down') for i in range(12)]+[(1800+i*130,'up') for i in range(5)])),obs)
run('fieldclose',2000,dict(load_state=state,input=ev([(100,'a'),(500,'b'),(800,'x'),(1100,'b'),(1500,'a'),(1800,'b')])),obs)
