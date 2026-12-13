"""UI latency/transition probes; native controller input and exact-SHA states."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+11,1,b] for f,b in xs]
state='analysis/v10b_field/checkpoint.mss' if PREFIX.startswith('v11base') else f'analysis/{PREFIX}_field/checkpoint.mss'
run('field',2500,dict(input=[],save_at=2300),text('analysis/v03_reload_controller.lua'),'analysis/creation_v03_user_report/user-save.srm')
obs=text('analysis/v11_perf_observer.lua')
seq=[(100,'x'),(300,'right'),(450,'down'),(650,'a')]+[(900+130*i,'down') for i in range(4)]+[(1600,'a'),(1850,'down'),(1980,'down'),(2250,'a'),(2600,'down'),(2750,'down'),(2900,'right'),(3050,'up'),(3200,'b'),(3400,'b'),(3600,'b'),(3800,'b')]
run('help',4100,dict(load_state=state,input=ev(seq)),obs+text('analysis/v10_help_observer.lua'))
seq=[(100,'x'),(300,'right'),(450,'down'),(600,'down'),(800,'a'),(1100,'a'),(1450,'right'),(1650,'down'),(1850,'right'),(2050,'down'),(2250,'right'),(2500,'b'),(2800,'down'),(3000,'right'),(3200,'down'),(3400,'a')]
run('options',3700,dict(load_state=state,input=ev(seq),save_at=3600),obs)
