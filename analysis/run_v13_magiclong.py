"""Exercise real scrolling in a long Divine list, without the Sorcery staff gate."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
fixture=text('analysis/run_v13_magicmatrix.py').split("fixture=r'''",1)[1].split("'''",1)[0]
scroll=r'''
local scroll_log=assert(io.open(out..'scroll.tsv','w'))
local previous=nil
emu.addMemoryCallback(function()
 if load_state and not loaded then return end
 local m=emu.memType.snesMemory
 local first=emu.readWord(0x3A,m)
 local count=emu.readWord(0x3C,m)
 local rows=emu.readWord(0x3E,m)+1
 local key=string.format('%d\t%d\t%d',first,count,rows)
 if key~=previous then
  scroll_log:write(string.format('%d\t%s\n',frame,key));scroll_log:flush();previous=key
 end
end,emu.callbackType.exec,0xFED940)
'''
buttons=[(100,'x'),(300,'down'),(500,'a'),(800,'a'),(1200,'down'),(1600,'a')]
buttons += [(2000+i*140,'down') for i in range(12)]
buttons += [(3800,'up'),(4000,'up'),(4200,'b'),(4500,'b')]
run('magiclong',4800,dict(load_state=f'analysis/{PREFIX}_field/checkpoint.mss',input=[[f,f+11,1,b] for f,b in buttons]),fixture+scroll+text('analysis/v13_observer.lua'))
