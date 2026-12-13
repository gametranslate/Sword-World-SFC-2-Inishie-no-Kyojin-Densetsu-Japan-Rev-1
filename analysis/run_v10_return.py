"""Six-member Status round trip, including the final main-menu cancellation."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
seq=[(100,'x'),(400,'right'),(700,'a'),(1100,'down'),(1350,'down'),(1600,'down'),(1850,'down'),(2100,'down'),(2400,'right'),(2750,'up'),(3100,'left'),(3450,'b'),(3800,'b')]
run('actorsreturn',4200,dict(load_state='analysis/v10b_partybase/checkpoint.mss',input=[[f,f+11,1,b] for f,b in seq]),text('analysis/v09_observer.lua')+text('analysis/v10_status_observer.lua'))
walk=[]
for f in [100,300,500]:walk.extend([[f,f+20,1,'right'],[f+60,f+80,1,'left']])
# endFrame observers see 0..frames-1; include frame700 for 651 samples50..700.
run('walk',701,dict(load_state='analysis/v10b_field/checkpoint.mss',input=walk),text('analysis/v08_movement_observer.lua'))
