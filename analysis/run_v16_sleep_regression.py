"""Exact-candidate inn regression; isolated state and SRAM only."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
obs=text('analysis/v15_observer.lua')+text('analysis/v16_economy.lua')
run('innwalk',1400,dict(load_state='analysis/v16k_innentry/checkpoint.mss',input=[[100,190,1,'up'],[500,509,1,'a'],[1000,1009,1,'a']],save_at=1300),obs)
run('inntalk',1400,dict(load_state='analysis/v16l_innwalk/checkpoint.mss',input=[[100,109,1,'a'],[350,390,1,'up'],[650,659,1,'a'],[1100,1109,1,'a']],save_at=1300),obs)
run('innsleep',2300,dict(load_state='analysis/v16l_inntalk/checkpoint.mss',input=[[100,109,1,'down'],[300,309,1,'a'],[800,809,1,'a'],[1800,1809,1,'a']],save_at=2200),"local function capture(f) return f>=790 and f<=950 end\n"+obs)
run('innreturn',2000,dict(load_state='analysis/v16l_innsleep/checkpoint.mss',input=[[100,109,1,'a'],[400,409,1,'a'],[700,709,1,'a'],[1000,1009,1,'a'],[1300,1309,1,'b'],[1600,1609,1,'b']]),obs)
