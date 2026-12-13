exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+9,1,b] for f,b in xs]
run('staff',2450,dict(load_state='analysis/v16f_field/checkpoint.mss',input=[[100,180,1,'up']]+ev([(400,'a'),(850,'a'),(1100,'down'),(1250,'down'),(1450,'a'),(1850,'a'),(2150,'down')])),text('analysis/v16_border.lua'))
