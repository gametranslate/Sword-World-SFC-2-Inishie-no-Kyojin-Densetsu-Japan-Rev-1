exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
obs=text('analysis/v13_observer.lua')
run('innnorth',900,dict(load_state=f'analysis/{PREFIX}_destination/checkpoint.mss',input=[[100,240,1,'up']],save_at=800),obs)
run('templenorth',900,dict(load_state=f'analysis/{PREFIX}_temple/checkpoint.mss',input=[[100,240,1,'up'],[400,411,1,'a']],save_at=800),obs)
