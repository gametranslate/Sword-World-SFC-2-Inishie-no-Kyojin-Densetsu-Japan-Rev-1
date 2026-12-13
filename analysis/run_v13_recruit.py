"""Isolated WRAM positioning near the real Gaius actor, native recruitment."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
obs=text('analysis/v13_observer.lua')
def ev(xs):return [[f,f+11,1,b] for f,b in xs]
position=r'''
local placed=false
emu.addEventCallback(function()
 if not loaded or placed or frame<10 then return end
 placed=true
 local m=emu.memType.snesMemory
 -- Same map, existing Gaius at (0x330,0xE0); do not alter party or money.
 for _,o in ipairs({4,0x1D}) do emu.writeWord(0x66F+o,0x330,m) end
 for _,o in ipairs({6,0x1F}) do emu.writeWord(0x66F+o,0xF0,m) end
 emu.writeWord(0x690,0x33,m);emu.writeWord(0x692,0x0F,m)
 emu.write(0x677,0,m)
end,emu.eventType.endFrame)
'''
money=r'''
local tiny=0
emu.addMemoryCallback(function() tiny=tiny+1 end,emu.callbackType.exec,0x84E305)
emu.addEventCallback(function()
 if not loaded then return end
 local m=emu.memType.snesMemory
 if frame>=800 and frame<=950 and frame%5==0 then
  local f=assert(io.open(out..string.format('funds-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
 if frame%5==0 then
  local f=assert(io.open(out..'money.tsv','a'));f:write(string.format('%d\t%d\t%d\t%d\n',frame,emu.readWord(0x7A1,m)+emu.read(0x7A3,m)*65536,emu.readWord(0x1BE9,m),tiny));f:close()
 end
end,emu.eventType.endFrame)
'''
run('gaius',1500,dict(load_state=f'analysis/{PREFIX}_field/checkpoint.mss',input=ev([(100,'up'),(300,'a'),(700,'a'),(1000,'a')]),save_at=1400),position+obs+money)
run('recruitprompt',1000,dict(load_state=f'analysis/{PREFIX}_gaius/checkpoint.mss',input=ev([(100,'down'),(300,'a')]),save_at=900),obs+money)
run('reject',1600,dict(load_state=f'analysis/{PREFIX}_recruitprompt/checkpoint.mss',input=ev([(100,'down'),(300,'a')]),save_at=1500),obs+money)
run('accept',2400,dict(load_state=f'analysis/{PREFIX}_recruitprompt/checkpoint.mss',input=ev([(300,'a'),(800,'a')]),save_at=2300),obs+money)
