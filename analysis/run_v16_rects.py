exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
run('rects',1500,dict(load_state='analysis/v16d_field/checkpoint.mss',input=[[100,180,1,'up']]+[[f,f+9,1,b] for f,b in [(400,'a'),(850,'a'),(1100,'down'),(1300,'a')]]),text('analysis/v16_rects.lua'))
