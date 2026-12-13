exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+11,1,b] for f,b in xs]
obs=text('analysis/v13_observer.lua')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
fixture=text('analysis/run_v13_populated.py').split("fixture=r'''",1)[1].split("'''",1)[0]
run('sixhud',3000,dict(load_state=state,input=ev([(100,'x'),(700,'b'),(1000,'a'),(1400,'b'),(1700,'x'),(2600,'b')])),text('analysis/v07_field_stress.lua')+obs)
run('magicreopen',4600,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(500,'a'),(800,'down'),(1100,'a'),(1500,'a'),(1800,'down'),(1950,'down'),(2100,'down'),(2250,'down'),(2400,'down'),(2550,'down'),(2700,'down'),(2950,'up'),(3200,'b'),(3400,'b'),(3600,'down'),(3800,'a'),(4000,'a'),(4300,'down')])),fixture+obs)
run('equipreturn',4000,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(450,'down'),(650,'a'),(900,'down'),(1100,'down'),(1400,'a'),(1800,'a'),(2200,'b'),(2500,'b'),(2800,'b'),(3100,'up'),(3400,'down')])),fixture+obs)
