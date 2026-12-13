exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+9,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')+text('analysis/v16_timing.lua')
state='analysis/v16e_field/checkpoint.mss'
run('heartdone',1800,dict(load_state='analysis/v16e_buyitems/checkpoint.mss',input=ev([(100,'a'),(500,'a'),(900,'b'),(1200,'b')]),save_at=1600),obs)
run('runedone',2200,dict(load_state='analysis/v16e_buyrunes/checkpoint.mss',input=ev([(100,'a'),(450,'a'),(950,'a'),(1300,'b'),(1600,'b')]),save_at=2000),obs)
run('staffdone',2900,dict(load_state='analysis/v16e_buystaff/checkpoint.mss',input=ev([(100,'a'),(500,'a'),(900,'a'),(1300,'a'),(1750,'a'),(2100,'b'),(2450,'b')]),save_at=2700),obs)
# Existing real equipment is taken off, then discarded; no synthetic items.
run('discardfull',4500,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(450,'down'),(650,'a'),(900,'down'),(1100,'down'),(1300,'up'),(1500,'a'),(1800,'a'),(2100,'a'),(2400,'b'),(2650,'b'),(2900,'x'),(3100,'right'),(3300,'down'),(3500,'a'),(3700,'down'),(3900,'down'),(4100,'down'),(4300,'a')]),save_at=4400),obs)
run('magic',2500,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(500,'a'),(750,'down'),(950,'down'),(1200,'a'),(1500,'down'),(1750,'down'),(2050,'b'),(2300,'b')]),save_at=1900),obs)
run('formation',2400,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(900,'down'),(1100,'a'),(1400,'a'),(1650,'down'),(1850,'a'),(2200,'b')])),obs)
run('loadmenu',2800,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(950,'a'),(1350,'down'),(1550,'a'),(1900,'down'),(2150,'a'),(2500,'a')]),save_at=2650),obs)
