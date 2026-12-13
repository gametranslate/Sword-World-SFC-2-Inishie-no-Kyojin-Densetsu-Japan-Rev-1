"""Final exact-build teardown/confirmation/map regressions on isolated saves."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs): return [[f,f+9,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')+text('analysis/v16_economy.lua')
state='analysis/v16j_field/checkpoint.mss'
run('examine',1600,dict(load_state=state,input=ev([(100,'a'),(450,'a'),(1000,'a'),(1250,'b')])),obs)
run('savecancel',2200,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(950,'a'),(1250,'down'),(1450,'a'),(1750,'b'),(1950,'b')])),obs)
run('onset',1200,dict(load_state=state,input=[[100,180,1,'up']]+ev([(400,'a'),(850,'a')])),"local function capture(f) return f>=398 and f<=460 end\n"+obs)
run('innentry',1600,dict(load_state='analysis/v16j_world/checkpoint.mss',input=ev([(100,'up'),(300,'a')]),save_at=1400),obs)
