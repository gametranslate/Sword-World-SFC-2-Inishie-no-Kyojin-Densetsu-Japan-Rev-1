"""Native level-up negative choices, with XP seeded in isolated WRAM."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
state=f'analysis/{PREFIX}_innwalk/checkpoint.mss'
base=[(100,'a'),(400,'right'),(800,'a'),(1200,'a')]
for tag,tail in [
 ('skillno',[(1600,'a'),(1900,'a'),(2200,'down'),(2400,'a'),(2700,'b'),(2900,'b')]),
 ('abilitycancel',[(1450,'down'),(1700,'a'),(2000,'a'),(2300,'b'),(2700,'b'),(2900,'b')]),
]:
 run(tag,3100,dict(load_state=state,input=[[f,f+11,1,b] for f,b in base+tail]),text('analysis/v12_observer.lua')+text('analysis/v12_purchase_observer.lua')+text('analysis/v12_gutter_observer.lua')+text('analysis/v12_confirm_observer.lua'))
