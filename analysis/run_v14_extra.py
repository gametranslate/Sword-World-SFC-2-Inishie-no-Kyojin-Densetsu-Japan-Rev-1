"""Sequential scoped regression, exact candidate checkpoint and private WRAM fixtures."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+11,1,b] for f,b in xs]
obs=text('analysis/v14_observer.lua')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
run('repeated',3200,dict(load_state=state,input=ev([(100,'a'),(350,'a'),(700,'b'),(900,'a'),(1150,'b'),(1400,'a'),(1650,'a'),(2050,'b'),(2300,'x'),(2600,'b'),(2800,'down')])),obs)
stress=text('analysis/v07_field_stress.lua')
run('sixhud',2200,dict(load_state=state,input=ev([(100,'x'),(700,'b'),(900,'a'),(1150,'a'),(1700,'b'),(1900,'x')])),stress+obs)
worst=stress+'''
emu.addMemoryCallback(function()
 local values={{44,44},{99,99},{14,18},{24,22},{0,0},{11,7}}
 for i,v in ipairs(values) do
  emu.write(0x66F+(i-1)*0x32+0x10,v[1],emu.memType.snesMemory)
  emu.write(0x66F+(i-1)*0x32+0x11,v[2],emu.memType.snesMemory)
 end
end,emu.callbackType.exec,0xFEB000)
'''
run('hudvalues',1000,dict(load_state=state,input=ev([(100,'x'),(750,'b')])),worst+obs)
run('innwalk',1300,dict(load_state=state,input=[[100,111,1,'left'],[200,249,1,'up'],[500,511,1,'a']],save_at=1200),obs)
inn=f'analysis/{PREFIX}_innwalk/checkpoint.mss'
run('inntalk',2300,dict(load_state=inn,input=ev([(100,'a'),(350,'a'),(1400,'b'),(1700,'b'),(1950,'x'),(2150,'b')])),obs)
run('exit',2100,dict(load_state=state,input=[[100,350,1,'down']],save_at=2000),obs)
run('nomagic',2000,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(500,'a'),(800,'a'),(1400,'b'),(1700,'b')])),obs)
