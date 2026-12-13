"""Scoped exact-ROM regression: signed Status, six actors, return and walk."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def events(xs):return [[f//2,f//2,1,b] for f,b in xs]
state=f'analysis/{PREFIX}_field/checkpoint.mss'
observer=text('analysis/v09_observer.lua')
numeric=text('analysis/v09_numeric_observer.lua')+text('analysis/v10_status_observer.lua')
run('signed',1350,dict(load_state=state,input=events([(100,'x'),(300,'down'),(450,'down'),(650,'a'),(1100,'b'),(1400,'up'),(1550,'up'),(1700,'right'),(1900,'a'),(2400,'b')])),text('analysis/v09_signed_fixture.lua')+observer+numeric)
run('partybase',2600,dict(input=[],save_at=2500),text('analysis/v03_reload_controller.lua')+text('analysis/v07_field_stress.lua'),'analysis/creation_v03_user_report/user-save.srm')
run('actors',1500,dict(load_state=f'analysis/{PREFIX}_partybase/checkpoint.mss',input=events([(100,'x'),(300,'right'),(500,'a'),(850,'down'),(1050,'down'),(1250,'down'),(1450,'down'),(1650,'down'),(1850,'right'),(2150,'up'),(2450,'left'),(2750,'b')])),observer+numeric)
walk=[]
for f in [100,300,500]:walk.extend([[f,f+20,1,'right'],[f+60,f+80,1,'left']])
run('walk',700,dict(load_state=state,input=walk),text('analysis/v08_movement_observer.lua'))
run('examinecancel',550,dict(load_state=state,input=events([(100,'a'),(650,'b')])),observer)
run('magic',1000,dict(load_state=state,input=events([(100,'x'),(300,'down'),(500,'a'),(800,'a'),(1400,'b'),(1700,'b')])),observer)
