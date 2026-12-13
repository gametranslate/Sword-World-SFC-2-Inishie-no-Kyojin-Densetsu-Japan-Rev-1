exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+9,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')+text('analysis/v16_timing.lua')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
run('buyitems',2600,dict(load_state=state,input=[[100,180,1,'up']]+ev([(400,'a'),(850,'a'),(1100,'down'),(1300,'a'),(1700,'right'),(2000,'right'),(2300,'a')]),save_at=2400),obs)
run('buystaff',2600,dict(load_state=state,input=[[100,180,1,'up']]+ev([(400,'a'),(850,'a'),(1100,'down'),(1250,'down'),(1450,'a'),(1850,'a'),(2150,'down')]),save_at=2400),obs)
run('buyrunes',2600,dict(load_state=state,input=[[100,180,1,'up']]+ev([(400,'a'),(850,'a'),(1100,'down'),(1250,'down'),(1400,'down'),(1600,'a'),(2000,'right'),(2300,'right')]),save_at=2400),obs)
run('timing',3300,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(450,'down'),(650,'a'),(1000,'a'),(1400,'a'),(1900,'down'),(2300,'up'),(2700,'down')])),obs)
