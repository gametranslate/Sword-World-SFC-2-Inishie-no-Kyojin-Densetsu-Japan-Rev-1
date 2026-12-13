"""Fresh exact-ROM onset capture and nonfield shared-hook regressions."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
obs=text('analysis/v15_observer.lua')
run('onset',800,dict(load_state=f'analysis/{PREFIX}_field/checkpoint.mss',input=[[100,111,1,'left'],[200,249,1,'up'],[500,511,1,'a']]),'local function capture(f) return f>=490 and f<=620 end\n'+obs)
run('sleepedge',1800,dict(load_state=f'analysis/{PREFIX}_innwalk/checkpoint.mss',input=[[f,f+11,1,b] for f,b in [(100,'a'),(350,'down'),(550,'a'),(900,'a')]]),'local function capture(f) return f>=890 and f<=1180 end\n'+obs)
run('boot',3300,dict(input=[],save_at=3000),text('analysis/v04_boot_controller.lua'))
run('dice',2800,dict(input=[],load_state=f'analysis/{PREFIX}_boot/checkpoint.mss',save_at=2500),text('analysis/creation_dice_checks.lua')+text('analysis/v09_numeric_observer.lua')+text('analysis/v06_manual_observer.lua')+text('analysis/v07_dice_background_observer.lua'))
