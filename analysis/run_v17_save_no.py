"""Save confirmation No branch on a private exact-ROM checkpoint."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
state=f'analysis/{PREFIX}_field/checkpoint.mss'
seq=[(100,'x'),(300,'right'),(450,'down'),(650,'a'),(950,'a'),(1350,'down'),(1650,'a'),(1900,'b')]
run('saveno',2200,dict(load_state=state,input=[[f,f+11,1,b] for f,b in seq]),text('analysis/v15_observer.lua')+text('analysis/v16_economy.lua'))
