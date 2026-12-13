"""Sequential exact-build field regression; copied SRAM only."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def events(xs):return [[f,f+11,1,b] for f,b in xs]
obs=text('analysis/v13_observer.lua')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
run('field',2500,dict(input=[],save_at=2300),text('analysis/v11f_field_controller.lua')+obs,'analysis/v13_baseline/current-save.srm')
run('menu',1800,dict(load_state=state,input=events([(100,'x'),(400,'b'),(800,'a'),(1300,'b')])),obs)
run('magic',2600,dict(load_state=state,input=events([(100,'x'),(300,'down'),(500,'a'),(800,'down'),(1000,'down'),(1200,'a'),(1600,'a'),(2200,'b')])),obs)
run('equip',2200,dict(load_state=state,input=events([(100,'x'),(300,'down'),(450,'down'),(650,'a'),(900,'down'),(1100,'down'),(1600,'a')])),obs)
run('innwalk',1300,dict(load_state=state,input=[[100,111,1,'left'],[200,249,1,'up'],[500,511,1,'a']],save_at=1200),obs)
inn=f'analysis/{PREFIX}_innwalk/checkpoint.mss'
run('stay',1900,dict(load_state=inn,input=events([(100,'a'),(300,'down'),(450,'a'),(750,'a')])),obs)
run('level',2400,dict(load_state=inn,input=events([(100,'a'),(400,'right'),(800,'a'),(1200,'down'),(1600,'a'),(2000,'down')])),obs)
run('exit',2100,dict(load_state=state,input=[[100,350,1,'down']],save_at=2000),obs)
