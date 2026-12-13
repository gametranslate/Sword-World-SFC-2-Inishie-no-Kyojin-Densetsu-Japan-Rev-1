exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs): return [[f,f+9,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')+text('analysis/v16_timing.lua')
state='analysis/v16f_field/checkpoint.mss'
run('heartdone',1800,dict(load_state='analysis/v16f_buyitems/checkpoint.mss',input=ev([(100,'a'),(500,'a'),(900,'b'),(1200,'b')]),save_at=700),obs)
run('runedone',2200,dict(load_state='analysis/v16f_buyrunes/checkpoint.mss',input=ev([(100,'a'),(450,'a'),(950,'a'),(1300,'b'),(1600,'b')]),save_at=1150),obs)
run('staffdone',2600,dict(load_state='analysis/v16f_buystaff/checkpoint.mss',input=ev([(100,'a'),(500,'a'),(900,'a'),(1300,'a'),(1750,'b'),(2100,'b')]),save_at=1500),obs)
# Real save already contains one unequipped Greataxe, no fixture inventory edits.
run('discardfull',2900,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(900,'down'),(1100,'down'),(1300,'down'),(1500,'a'),(1750,'down'),(1950,'a'),(2300,'a'),(2600,'a')]),save_at=2150),obs)
run('saveyes',2100,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(950,'a'),(1350,'a')]),save_at=1900),obs)
