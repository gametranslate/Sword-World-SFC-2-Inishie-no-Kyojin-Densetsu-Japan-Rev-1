"""Sequential, fresh-ROM user-save UI regressions. Never writes the live save."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+9,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
run('field',2500,dict(input=[],save_at=2300),text('analysis/v11f_field_controller.lua'),'analysis/v16_baseline/live.srm')
run('save',2000,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(950,'a'),(1550,'b')])),obs)
run('discard',2300,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(900,'down'),(1100,'down'),(1300,'down'),(1500,'a'),(1800,'a')])),obs)
run('equip',2800,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(450,'down'),(650,'a'),(900,'down'),(1150,'down'),(1400,'up'),(1700,'a'),(2000,'a'),(2300,'down')])),obs)
run('exit',1800,dict(load_state=state,input=[[100,350,1,'down']],save_at=1600),obs)

run('saveyes',2100,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(950,'a'),(1350,'a')])),obs)
run('guild',2200,dict(load_state=state,input=[[100,180,1,'up']]+ev([(400,'a'),(850,'a'),(1300,'a'),(1750,'a')]),save_at=2050),obs)
run('world',2000,dict(load_state=f'analysis/{PREFIX}_exit/checkpoint.mss',input=[[100,130,1,'right'],[250,440,1,'down']],save_at=1800),obs)
