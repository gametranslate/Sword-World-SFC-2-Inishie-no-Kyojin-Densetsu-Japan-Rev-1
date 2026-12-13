"""Sequential exact-ROM regression of shared publishing and real party swaps."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+11,1,b] for f,b in xs]
state=f'analysis/{PREFIX}_field/checkpoint.mss'
obs="local function capture(f) return f>=90 and f<=150 or f>=1840 and f<=1940 end\n"+text('analysis/v15_observer.lua')
run('repeated',3200,dict(load_state=state,input=ev([(100,'a'),(350,'a'),(700,'b'),(900,'a'),(1150,'b'),(1400,'a'),(1650,'a'),(2050,'b'),(2300,'x'),(2600,'b'),(2800,'down')])),obs)
stress=text('analysis/v07_field_stress.lua')
distinct=stress.replace('base+0x10,44','base+0x10,11+11*member').replace('base+0x11,44','base+0x11,7+7*member')
distinct=distinct.replace('"hp":44,"mp":44', '"hp":[11,22,33,44,55,66],"mp":[7,14,21,28,35,42]')
distinct+=r'''
local swaps=assert(io.open(out..'party.tsv','w'))
emu.addEventCallback(function()
 if frame==1300 or frame==1800 or frame==2000 or frame==2500 then
  swaps:write(tostring(frame))
  for i=0,5 do swaps:write(string.format('\t%d/%d',emu.read(0x67F+i*50,emu.memType.snesMemory),emu.read(0x680+i*50,emu.memType.snesMemory))) end
  swaps:write('\n');swaps:flush()
 end
end,emu.eventType.endFrame)
'''
run('distinct',2700,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(900,'down'),(1100,'a'),(1400,'a'),(1650,'down'),(1850,'a'),(2200,'b'),(2400,'b'),(2550,'b')])),distinct+obs)
run('sixhud',2200,dict(load_state=state,input=ev([(100,'x'),(700,'b'),(900,'a'),(1150,'a'),(1700,'b'),(1900,'x')])),stress+obs)
run('inntalk',2300,dict(load_state=f'analysis/{PREFIX}_innwalk/checkpoint.mss',input=ev([(100,'a'),(350,'a'),(1400,'b'),(1700,'b'),(1950,'x'),(2150,'b')])),obs)
run('exit',2100,dict(load_state=state,input=[[100,350,1,'down']],save_at=2000),obs)
run('mapreturn',1500,dict(load_state=f'analysis/{PREFIX}_exit/checkpoint.mss',input=ev([(100,'a'),(700,'x'),(1000,'b')])),obs)
run('nomagic',2000,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(500,'a'),(800,'a'),(1400,'b'),(1700,'b')])),obs)
run('equipment',2400,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(450,'down'),(650,'a'),(1000,'a'),(1500,'b'),(1800,'b'),(2100,'b')])),obs)
