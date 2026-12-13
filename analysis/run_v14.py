exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
obs=text('analysis/v14_observer.lua')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
run('field',2500,dict(input=[],save_at=2300),text('analysis/v11f_field_controller.lua'),'analysis/v14_baseline/current-save.srm')
run('examine',1000,dict(load_state=state,input=[[100,111,1,'a'],[350,361,1,'a'],[700,711,1,'b']]),obs)
