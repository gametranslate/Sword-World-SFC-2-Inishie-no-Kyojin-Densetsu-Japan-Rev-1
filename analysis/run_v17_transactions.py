"""Shop branch tests with explicit CPU/economy fixtures; original SRAM untouched."""
exec((__import__('pathlib').Path(__file__).with_name('run_v17_shops.py')).read_text().split('base=[(100,')[0])
def fixture(body,label):
 return "\nemu.addEventCallback(function() if loaded and frame==20 then\n"+body+"\nlocal f=assert(io.open(out..'economy_fixture.txt','w'));f:write("+json.dumps(label)+");f:close()\nend end,emu.eventType.endFrame)\n"
poor=fixture('emu.writeWord(0x7A1,0,emu.memType.snesMemory);emu.write(0x7A3,0,emu.memType.snesMemory)','Isolated money set to zero; no live-save writes')
full=fixture('for i=0,39 do emu.writeWord(0x1B95+i*2,0x1411,emu.memType.snesMemory) end','Isolated equipment inventory filled with 40 Greataxe(20) entries')
base=[(100,'x'),(300,'a')]
for name,extra in [('goodsbuy',''),('goodspoor',poor)]:
 run(name,3300,dict(load_state=state,input=ev(base+[(650,'right'),(950,'a'),(1450,'a'),(1900,'a'),(2350,'a'),(2800,'b')])),invoke(0x8DEE2C)+extra+obs)
run('instrumentfull',3300,dict(load_state=state,input=ev(base+[(650,'down'),(950,'a'),(1450,'a'),(1900,'a'),(2350,'a'),(2800,'b')])),invoke(0x8DEE2C)+full+obs)
run('sellitems',4200,dict(load_state=state,input=ev(base+[(650,'right'),(800,'down'),(1050,'a'),(1550,'a'),(1950,'right'),(2300,'left'),(2600,'a'),(3050,'down'),(3350,'a'),(3750,'b')])),invoke(0x8DEE2C)+obs)
run('sellequipment',3900,dict(load_state=state,input=ev(base+[(650,'down'),(800,'down'),(1050,'a'),(1550,'a'),(2050,'down'),(2450,'a'),(2900,'b'),(3350,'b')])),invoke(0x84D038)+obs)
run('historyfilled',4300,dict(load_state=state,input=[[100,180,1,'up']]+ev([(400,'a'),(850,'a'),(1200,'b'),(1500,'b'),(1800,'b'),(2100,'x'),(2300,'right'),(2500,'down'),(2700,'a'),(2900,'down'),(3100,'down'),(3300,'a'),(3700,'up'),(4000,'b')])),obs)
run('saveback',2200,dict(load_state=state,input=ev([(100,'x'),(300,'right'),(450,'down'),(650,'a'),(950,'a'),(1350,'b'),(1650,'b'),(1900,'b')])),obs)
