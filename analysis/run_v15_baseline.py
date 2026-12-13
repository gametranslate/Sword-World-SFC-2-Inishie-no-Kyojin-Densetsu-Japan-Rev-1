exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+11,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')
state='analysis/v14a_field/checkpoint.mss'
inn='analysis/v14a_innwalk/checkpoint.mss'
capture="local function capture(f) return (f>=100 and f<=220) or (f>=350 and f<=550) or (f>=700 and f<=1000) end\n"
run('innsleep',2400,dict(load_state=inn,input=ev([(100,'a'),(350,'down'),(550,'a'),(900,'a'),(1700,'a'),(2100,'b')])),capture+obs)
stress=text('analysis/v07_field_stress.lua')
capture="local function capture(f) return (f>=650 and f<=850) or (f>=1100 and f<=1350) or (f>=1400 and f<=1600) end\n"
run('formation',2600,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(900,'down'),(1100,'a'),(1400,'a'),(1650,'down'),(1850,'a'),(2200,'b'),(2400,'b')])),stress+capture+obs)
