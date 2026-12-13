"""Private exact-ROM reproductions for the v18 reported UI defects."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+9,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
run('field',2500,dict(input=[],save_at=2300),text('analysis/v11f_field_controller.lua')+'''\nemu.addEventCallback(function() if frame>=700 and frame<=1500 and frame%4==0 then local f=assert(io.open(out..string.format('wipe-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close() end end,emu.eventType.endFrame)\n'''+obs,'analysis/v18_baseline/live.srm')
run('history',4200,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(500,'down'),(700,'a'),(1000,'down'),(1200,'down'),(1400,'a'),(1900,'down'),(2300,'down'),(2700,'up'),(3100,'b'),(3500,'b')])),obs)
run('talk',4000,dict(load_state=state,input=[[100,200,1,'up']]+ev([(400,'a'),(1000,'a'),(1600,'a'),(2200,'a'),(2800,'down'),(3200,'a')]),save_at=3800),obs)
run('historypop',4400,dict(load_state=state,input=ev([(100,'a'),(450,'a'),(1000,'a'),(1300,'x'),(1500,'right'),(1700,'down'),(1900,'a'),(2150,'down'),(2350,'down'),(2550,'a'),(3100,'up'),(3450,'down'),(3800,'b'),(4100,'b')]),save_at=2900),obs)
for sex in [0,1]:
 controller=text('analysis/v04_boot_controller.lua')
 if sex:
  controller=controller.replace("elseif phase=='gender' or phase=='race' then if t>=100 and t<=105 then input.a=true end", "elseif phase=='gender' then if t==60 then input.right=true elseif t>=150 and t<=155 then input.a=true end\n elseif phase=='race' then if t>=100 and t<=105 then input.a=true end")
 controller+='''\nemu.addMemoryCallback(function() local f=assert(io.open(out..'creation-values.json','w'));f:write(string.format('{"sex":%d,"race":%d,"background_mode":%d,"selection":%d}',emu.readWord(0x1E34,emu.memType.snesMemory),emu.readWord(0x1E36,emu.memType.snesMemory),emu.readWord(0x1E38,emu.memType.snesMemory),emu.readWord(0x42,emu.memType.snesMemory)));f:close() end,emu.callbackType.exec,0x87A1A9)\n'''
 run('boot'+str(sex),3500,dict(input=[],save_at=3300),controller)
 run('dice'+str(sex),2800,dict(input=[],load_state=f'analysis/{PREFIX}_boot{sex}/checkpoint.mss',save_at=2500),text('analysis/creation_dice_checks.lua'))
