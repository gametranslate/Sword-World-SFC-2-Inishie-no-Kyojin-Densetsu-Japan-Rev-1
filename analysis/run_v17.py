"""Serialized isolated regression routes. Never use live SRAM or mismatched states."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+9,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')+text('analysis/v16_economy.lua')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
run('field',2500,dict(input=[],save_at=2300),text('analysis/v11f_field_controller.lua'),'analysis/v17_baseline/live.srm')
run('items',2100,dict(load_state=state,input=ev([(100,'x'),(300,'a'),(600,'right'),(900,'a'),(1200,'b'),(1500,'b'),(1800,'b')]),save_at=500),obs)
for name,downs in [('save',0),('formation',1),('history',2),('discard',3),('help',4)]:
    seq=[(100,'x'),(200,'right'),(300,'down'),(400,'a')]+[(500+100*i,'down') for i in range(downs)]
    t=500+100*downs
    seq += [(t,'a'),(t+400,'a'),(t+700,'b'),(t+900,'b')]
    run(name,t+1200,dict(load_state=state,input=ev(seq),save_at=t+250),obs)
run('exit',1800,dict(load_state=state,input=[[100,350,1,'down']],save_at=1600),obs)
