"""Fresh-build purchase fixture with native confirmation and XP writes."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
state=f'analysis/{PREFIX}_innwalk/checkpoint.mss'
seq=[(100,'a'),(400,'right'),(800,'a'),(1200,'a'),(1600,'a'),(1900,'a'),(2300,'a'),(2700,'b'),(3000,'down'),(3300,'a'),(3600,'a'),(3900,'a'),(4300,'b'),(4600,'b'),(4800,'b')]
run('purchase',5000,dict(load_state=state,input=[[f,f+11,1,b] for f,b in seq]),text('analysis/v12_observer.lua')+text('analysis/v12_purchase_observer.lua')+text('analysis/v12_gutter_observer.lua')+text('analysis/v12_confirm_observer.lua'))
