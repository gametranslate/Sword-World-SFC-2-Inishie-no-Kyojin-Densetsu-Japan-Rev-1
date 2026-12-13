exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+9,1,b] for f,b in xs]
state=f'analysis/{PREFIX}_field/checkpoint.mss'
# Explicit CPU fixture: enter the native dialogue-choice routine with its real
# M000_000 message source, two branches, no event-side quest mutation.
controller='''
local done=false
local choices=assert(io.open(out..'choices.tsv','w'))
emu.addMemoryCallback(function()
 if not loaded then return end
 choices:write(string.format('%d\\treturn\\t%d\\n',frame,emu.readWord(0x42,emu.memType.snesMemory)));choices:flush()
end,emu.callbackType.exec,0x849D89)
emu.addEventCallback(function()
 if loaded and (frame==1200 or frame==1500 or frame==1800) then
  choices:write(string.format('%d\\tselection\\t%d\\n',frame,emu.readWord(0x42,emu.memType.snesMemory)));choices:flush()
 end
end,emu.eventType.endFrame)
emu.addMemoryCallback(function()
 if done or not loaded then return end
 done=true
 local m=emu.memType.snesMemory
 -- Native routine renders message group 0/entry 0, then reaches FFFF sentinel.
 emu.writeWord(0x7FF000,0,m);emu.write(0x7FF002,0,m);emu.writeWord(0x7FF003,0xFFFF,m)
 emu.writeWord(0xA9,0xF000,m);emu.writeWord(0xAB,0x7F,m)
 emu.writeWord(0x20,2,m);emu.writeWord(0x22,0,m);emu.writeWord(0x1BE9,0,m)
 local s=emu.getState();s['cpu.k']=0x84;s['cpu.pc']=0x9CFA;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
'''
for choice in [0,1]:
 seq=[(100,'x'),(300,'a')]+([(1300,'down')] if choice else [])+[(1600,'b'),(1900,'a'),(2300,'b')]
 run('choice'+str(choice),2600,dict(load_state=state,input=ev(seq)),controller+text('analysis/v15_observer.lua'))
