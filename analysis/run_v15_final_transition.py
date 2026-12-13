exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
obs=text('analysis/v15_observer.lua')
run('transition',600,dict(load_state=f'analysis/{PREFIX}_exit/checkpoint.mss',input=[[100,111,1,'a']]),'local function capture(f) return f>=80 and f<=400 and f%5==0 end\n'+obs)
