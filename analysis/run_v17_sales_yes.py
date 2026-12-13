"""Actual sale branches; inventory/money remain isolated from the live save."""
exec((__import__('pathlib').Path(__file__).with_name('run_v17_shops.py')).read_text().split('base=[(100,')[0])
base=[(100,'x'),(300,'a')]
run('sellitemyes',3500,dict(load_state=state,input=ev(base+[(650,'right'),(800,'down'),(1050,'a'),(1550,'a'),(1950,'right'),(2300,'left'),(2600,'a'),(3050,'a'),(3350,'b')])),invoke(0x8DEE2C)+obs)
run('sellequipyes',3100,dict(load_state=state,input=ev(base+[(650,'down'),(800,'down'),(1050,'a'),(1550,'a'),(2050,'a'),(2500,'b'),(2800,'b')])),invoke(0x84D038)+obs)
