exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+9,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')+text('analysis/v16_economy.lua')
cap="local function capture(f) return (f>=1398 and f<=1430) or (f>=1898 and f<=1930) or (f>=2298 and f<=2330) or (f>=2698 and f<=2730) end\n"
state=f'analysis/{PREFIX}_field/checkpoint.mss'
run('heartdone',1800,dict(load_state=f'analysis/{PREFIX}_buyitems/checkpoint.mss',input=ev([(100,'a'),(500,'a'),(900,'b'),(1200,'b')]),save_at=700),obs)
run('runedone',2200,dict(load_state=f'analysis/{PREFIX}_buyrunes/checkpoint.mss',input=ev([(100,'a'),(450,'a'),(950,'a'),(1300,'b'),(1600,'b')]),save_at=1150),obs)
run('staffdone',2600,dict(load_state=f'analysis/{PREFIX}_buystaff/checkpoint.mss',input=ev([(100,'a'),(500,'a'),(900,'a'),(1300,'a'),(1750,'b'),(2100,'b')]),save_at=2500),obs)
run('discardfull',2900,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(900,'down'),(1100,'down'),(1300,'down'),(1500,'a'),(1750,'down'),(1950,'a'),(2300,'a'),(2600,'a')]),save_at=2150),obs)
run('discardcancel',2900,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(900,'down'),(1100,'down'),(1300,'down'),(1500,'a'),(1750,'down'),(1950,'a'),(2300,'b'),(2600,'b')])),obs)
run('guildcancel',1500,dict(load_state=f'analysis/{PREFIX}_buyitems/checkpoint.mss',input=ev([(100,'down'),(400,'a'),(800,'b'),(1100,'b')])),obs)
run('savepersist',2800,dict(load_state=f'analysis/{PREFIX}_discardfull/checkpoint.mss',input=ev([(100,'a'),(400,'a'),(700,'b'),(900,'b'),(1100,'x'),(1350,'right'),(1500,'down'),(1700,'a'),(1950,'a'),(2300,'a')])),obs)
run('magic',2800,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(500,'a'),(800,'down'),(1000,'down'),(1250,'a'),(1600,'a'),(1900,'down'),(2100,'down'),(2300,'b'),(2500,'b')])),obs)
run('formation',2600,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(900,'down'),(1100,'a'),(1400,'a'),(1650,'down'),(1850,'a'),(2200,'b'),(2400,'b')])),obs)
run('equipdense',3300,dict(load_state=state,input=ev([(100,'x'),(300,'down'),(450,'down'),(650,'a'),(1000,'a'),(1400,'a'),(1900,'down'),(2300,'up'),(2700,'down')])),cap+obs+text('analysis/v16_timing.lua'))
