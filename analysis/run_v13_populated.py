exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+11,1,b] for f,b in xs]
state=f'analysis/{PREFIX}_field/checkpoint.mss'
obs=text('analysis/v13_observer.lua')
fixture=r'''
local injected=false
emu.addEventCallback(function()
 if not loaded or injected or frame<10 then return end
 injected=true
 local mem=emu.memType.snesMemory
 local source={}
 for i=0,49 do source[i]=emu.read(0x66F+i,mem) end
 for n,id in ipairs({131,122,128}) do
  local base=0x66F+50*n
  for i=0,49 do emu.write(base+i,source[i],mem) end
  emu.writeWord(base+2,id,mem)
  local p=emu.readWord(0x89DB88+2*(id-100),mem)
  emu.write(base+16,emu.read(p+8,mem),mem)
  emu.write(base+17,emu.read(p+9,mem),mem)
 end
end,emu.eventType.endFrame)
'''
run('party',700,dict(load_state=state,input=[],save_at=600),fixture+obs)
party=f'analysis/{PREFIX}_party/checkpoint.mss'
run('pmagic',2600,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(500,'a'),(800,'down'),(1000,'down'),(1300,'a'),(1700,'a')])),fixture+obs)
run('divine',2300,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(500,'a'),(800,'down'),(1100,'a'),(1500,'a')])),fixture+obs)
run('pequip',2300,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(450,'down'),(650,'a'),(900,'down'),(1100,'down')])),fixture+obs)
run('leveldeep',3200,dict(load_state=f'analysis/{PREFIX}_innwalk/checkpoint.mss',input=ev([(100,'a'),(400,'right'),(800,'a'),(1200,'down'),(1600,'a'),(2000,'down'),(2500,'a')])),obs)
run('destination',1800,dict(load_state=f'analysis/{PREFIX}_exit/checkpoint.mss',input=ev([(100,'down'),(400,'a')]),save_at=1700),obs)
