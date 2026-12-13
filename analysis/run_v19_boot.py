"""Private exact-ROM reproductions for the v18 reported UI defects."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+9,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
run('field',2500,dict(input=[],save_at=2300),text('analysis/v11f_field_controller.lua')+'''\nemu.addEventCallback(function() if frame>=700 and frame<=1500 and frame%4==0 then local f=assert(io.open(out..string.format('wipe-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close() end end,emu.eventType.endFrame)\n'''+obs,'analysis/v19_baseline/live.srm')
