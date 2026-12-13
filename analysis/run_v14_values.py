"""Mixed HUD values injected after the shared six-member fixture, at draw entry."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
stress=text('analysis/v07_field_stress.lua')
values='''
emu.addMemoryCallback(function()
 local values={{44,44},{99,99},{14,18},{24,22},{0,0},{11,7}}
 for i,v in ipairs(values) do
  emu.write(0x66F+(i-1)*0x32+0x10,v[1],emu.memType.snesMemory)
  emu.write(0x66F+(i-1)*0x32+0x11,v[2],emu.memType.snesMemory)
 end
end,emu.callbackType.exec,0xFEB000)
'''
run('values',1000,dict(load_state='analysis/v14a_field/checkpoint.mss',input=[[100,111,1,'x'],[750,761,1,'b']]),stress+values+text('analysis/v14_observer.lua'))
run('mapreturn',1500,dict(load_state='analysis/v14a_exit/checkpoint.mss',input=[[100,111,1,'a'],[700,711,1,'x'],[1000,1011,1,'b']]),text('analysis/v14_observer.lua'))
