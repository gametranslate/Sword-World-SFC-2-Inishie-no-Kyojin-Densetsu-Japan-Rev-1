"""Current-build regressions for shared FE and modal cursor changes."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
state=f'analysis/{PREFIX}_field/checkpoint.mss'
def events(xs):return [[f,f+11,1,b] for f,b in xs]
observer=text('analysis/v09_observer.lua')
numeric=text('analysis/v09_numeric_observer.lua')+text('analysis/v10_status_observer.lua')
seq=[(100,'x'),(300,'right'),(450,'down'),(650,'a')]+[(900+130*i,'down') for i in range(4)]+[(1600,'a'),(1850,'down'),(1980,'down'),(2250,'a'),(2600,'down'),(2750,'down'),(2900,'right'),(3050,'up'),(3200,'b'),(3400,'b'),(3600,'b'),(3800,'b')]
run('helpperf',4100,dict(load_state=state,input=events(seq)),text('analysis/v11_perf_observer.lua'))
run('examinecancel',1100,dict(load_state=state,input=events([(100,'a'),(650,'b')])),observer)
run('magic',2000,dict(load_state=state,input=events([(100,'x'),(300,'down'),(500,'a'),(800,'a'),(1400,'b'),(1700,'b')])),observer)
run('equipment',3200,dict(load_state=state,input=events([(100,'x'),(300,'down'),(450,'down'),(650,'a'),(1000,'a'),(1500,'a'),(2100,'b'),(2400,'b'),(2800,'b')])),observer+numeric)
run('status',2600,dict(load_state=state,input=events([(100,'x'),(300,'right'),(500,'a'),(1100,'right'),(1600,'left'),(2100,'b'),(2350,'b')])),observer+numeric)
run('save',2900,dict(load_state=state,input=events([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(1000,'a'),(1500,'down'),(1800,'up'),(2100,'b'),(2400,'b'),(2650,'b')])),observer)
run('signed',2700,dict(load_state=state,input=events([(100,'x'),(300,'down'),(450,'down'),(650,'a'),(1100,'b'),(1400,'up'),(1550,'up'),(1700,'right'),(1900,'a'),(2400,'b')])),text('analysis/v09_signed_fixture.lua')+observer+numeric)
run('partybase',2600,dict(input=[],save_at=2500),text('analysis/v03_reload_controller.lua')+text('analysis/v07_field_stress.lua'),'analysis/creation_v03_user_report/user-save.srm')
seq=[(100,'x'),(400,'right'),(700,'a'),(1100,'down'),(1350,'down'),(1600,'down'),(1850,'down'),(2100,'down'),(2400,'right'),(2750,'up'),(3100,'left'),(3450,'b'),(3800,'b')]
run('actorsreturn',4200,dict(load_state=f'analysis/{PREFIX}_partybase/checkpoint.mss',input=events(seq)),observer+numeric)
walk=[]
for f in [100,300,500]:walk.extend([[f,f+20,1,'right'],[f+60,f+80,1,'left']])
run('walk',701,dict(load_state=state,input=walk),text('analysis/v08_movement_observer.lua'))
# All adaptive Help steps use controller input. Reuse the verified navigation
# definitions while substituting only the exact-build checkpoint path.
source=text('analysis/run_v10_complete.py')
source=source[source.index('def events(xs):'):source.index("observer=text('analysis/v09_observer.lua')")]
exec(source.replace('analysis/v10b_field',f'analysis/{PREFIX}_field'))
seq=base+[(2250,'a')]+[(2550+230*i,'down') for i in range(5)]+[(3900,'b'),(4150,'b'),(4400,'b')]
run('race',4600,dict(load_state=state,input=events(seq)),text('analysis/v10_help_observer.lua'))
run('boot',3300,dict(input=[],save_at=3000),text('analysis/v04_boot_controller.lua'))
run('dice',2800,dict(input=[],load_state=f'analysis/{PREFIX}_boot/checkpoint.mss',save_at=2500),text('analysis/creation_dice_checks.lua')+text('analysis/v09_numeric_observer.lua')+text('analysis/v06_manual_observer.lua')+text('analysis/v07_dice_background_observer.lua'))
run('skillbase',600,dict(load_state=f'analysis/{PREFIX}_dice/checkpoint.mss',input=events([(100,'a')]),save_at=400))
run('creation_skills',2100,dict(load_state=f'analysis/{PREFIX}_skillbase/checkpoint.mss',input=events([(100,'right'),(250,'right'),(400,'left'),(550,'left'),(700,'down'),(800,'right'),(950,'left'),(1100,'down'),(1200,'right'),(1350,'left'),(1500,'down'),(1600,'right'),(1750,'left')])),text('analysis/v09_numeric_observer.lua')+text('analysis/v06_skill_observer.lua'))
run('selfexamine',1100,dict(load_state=state,input=events([(100,'a'),(500,'a')])),'')
run('dialogue',1500,dict(load_state=state,input=[[100,115,1,'right'],[220,275,1,'up'],[285,296,1,'a']]))
