"""Current SHA only, sequential isolated emulator routes; never touch live saves."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def events(xs):return [[f,f+11,1,b] for f,b in xs]
state=f'analysis/{PREFIX}_field/checkpoint.mss'
inn=f'analysis/{PREFIX}_innwalk/checkpoint.mss'
obs=text('analysis/v12_observer.lua')+text('analysis/v12_gutter_observer.lua')+text('analysis/v12_confirm_observer.lua')
run('status',2300,dict(load_state=state,input=events([(100,'x'),(300,'right'),(500,'a'),(1100,'right'),(1500,'left'),(1900,'b'),(2100,'b')])),obs)
base=[(100,'x'),(300,'right'),(450,'down'),(650,'a'),(900,'down'),(1050,'down'),(1200,'down'),(1350,'down'),(1550,'a')]
run('help',3900,dict(load_state=state,input=events(base+[(1850,'right'),(2100,'a'),(2400,'right')]+[(2600+120*i,'down') for i in range(7)]+[(3550,'b'),(3700,'b')])),obs+text('analysis/v10_help_observer.lua'))
run('helpother',4100,dict(load_state=state,input=events(base+[(1850,'down'),(2100,'a'),(2600,'b'),(2850,'up'),(3100,'a'),(3600,'b'),(3800,'b')])),obs)
run('sound',2600,dict(load_state=state,input=events([(100,'x'),(300,'right'),(450,'down'),(600,'down'),(800,'a'),(1050,'down'),(1200,'down'),(1400,'a')]+[(1600+120*i,'down') for i in range(5)]+[(2250,'left'),(2400,'right')])),obs)
for choice,buttons in [('stayno',[(650,'down'),(850,'a')]),('stayyes',[(650,'a')]),('staycancel',[(650,'b')])]:
 run(choice,1600,dict(load_state=inn,input=events([(100,'a'),(300,'down'),(450,'a')]+buttons)),obs)
run('levelbuy',4300,dict(load_state=inn,input=events([(100,'a'),(400,'right'),(800,'a'),(1200,'a'),(1600,'a'),(2000,'a'),(2400,'a'),(2750,'b'),(3000,'down'),(3300,'a'),(3600,'a'),(3900,'a')])),obs)
run('partybase',2600,dict(input=[],save_at=2500),text('analysis/v03_reload_controller.lua')+text('analysis/v07_field_stress.lua'),'analysis/creation_v03_user_report/user-save.srm')
run('partymenu',2100,dict(load_state=f'analysis/{PREFIX}_partybase/checkpoint.mss',input=events([(100,'x'),(350,'right'),(550,'a'),(900,'down'),(1050,'down'),(1200,'down'),(1350,'down'),(1500,'down'),(1750,'b'),(1950,'b')])),obs)
