"""Four-category/scroll stress: isolated player class levels, no save writes."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
fixture=r'''
local injected=false
local pending=nil
local calls=assert(io.open(out..'preview.tsv','w'))
emu.addEventCallback(function()
 if not loaded or injected or frame<10 then return end
 injected=true
 local m=emu.memType.snesMemory
 -- Player record 89:DB88 points to WRAM $07AC; class fields $10..$13.
 for a=0x7BC,0x7BF do emu.write(a,5,m) end
 emu.write(0x7C1,0x7F,m)
end,emu.eventType.endFrame)
emu.addMemoryCallback(function()
 local m=emu.memType.snesMemory
 if emu.readWord(0x42,m)~=emu.readWord(0x702058,m) then
  pending={frame,emu.readWord(0x42,m)}
 end
end,emu.callbackType.exec,0xFEDC40)
emu.addMemoryCallback(function()
 if pending then
  calls:write(string.format('%d\t%d\t%d\n',pending[1],frame,pending[2]));calls:flush();pending=nil
 end
end,emu.callbackType.exec,0x83BF16)
'''
def ev(xs):return [[f,f+11,1,b] for f,b in xs]
run('magicmatrix',6500,dict(load_state=f'analysis/{PREFIX}_field/checkpoint.mss',input=ev(
 [(100,'x'),(300,'down'),(500,'a'),(800,'a'),(1200,'right'),(1600,'down'),(2000,'left'),(2400,'up'),(2800,'a')]
 +[(3200+i*140,'down') for i in range(12)]
 +[(5100,'b'),(5500,'right'),(5900,'a'),(6200,'b')])),fixture+text('analysis/v13_observer.lua'))
