"""Equipment drill-down with enough time for native opening animations."""
exec((__import__('pathlib').Path(__file__).with_name('run_v19_controls.py')).read_text().split("run('temple'")[0])
state=f'analysis/{PREFIX}_field/checkpoint.mss'
for name,select in [('armsdetail',[]),('shielddetail',[(2850,'down')]),('armordetail',[(2850,'down'),(3100,'down')])]:
 actions=[(650,'down'),(950,'a'),(2450,'a')]+select+[(3500,'a'),(4100,'a'),(4600,'down'),(5000,'b'),(5300,'b')]
 run(name,5500,dict(load_state=state,input=ev(base+actions)),invoke(0x84D038)+obs)
