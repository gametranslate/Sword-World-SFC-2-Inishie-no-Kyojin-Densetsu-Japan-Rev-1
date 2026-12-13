exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+11,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')
capture="local function capture(f) return (f>=90 and f<=230) or (f>=340 and f<=440) or (f>=640 and f<=730) or (f>=1090 and f<=1160) or (f>=1840 and f<=2070) end\n"
state=f'analysis/{PREFIX}_field/checkpoint.mss'
run('field',2500,dict(input=[],save_at=2300),text('analysis/v11f_field_controller.lua'),'analysis/v15_baseline/current-save.srm')
run('examine',1000,dict(load_state=state,input=ev([(100,'a'),(350,'a'),(700,'b')])),capture+obs)
run('innwalk',1300,dict(load_state=state,input=[[100,111,1,'left'],[200,249,1,'up'],[500,511,1,'a']],save_at=1200),capture+obs)
inn=f'analysis/{PREFIX}_innwalk/checkpoint.mss'
run('innsleep',2400,dict(load_state=inn,input=ev([(100,'a'),(350,'down'),(550,'a'),(900,'a'),(1700,'a'),(2100,'b')])),capture+obs)
stress=text('analysis/v07_field_stress.lua')
run('formation',2600,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(900,'down'),(1100,'a'),(1400,'a'),(1650,'down'),(1850,'a'),(2200,'b'),(2400,'b')])),stress+capture+obs)
