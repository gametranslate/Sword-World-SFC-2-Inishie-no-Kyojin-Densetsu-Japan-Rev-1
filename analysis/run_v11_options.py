"""Native Options interaction, endpoint/persistence checks and transition frames."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def events(xs):return [[f,f+11,1,b] for f,b in xs]
state=f'analysis/{PREFIX}_field/checkpoint.mss'
run('field',2500,dict(input=[],save_at=2300),text('analysis/v03_reload_controller.lua'),'analysis/creation_v03_user_report/user-save.srm')
base=events([(100,'x'),(300,'right'),(450,'down'),(600,'down'),(800,'a')])
obs=text('analysis/v11_perf_observer.lua').split('emu.addEventCallback(function()')[0]+r'''
local settings=assert(io.open(out..'settings.tsv','w'))
settings:write('frame\tselection\ttable\tspeeds_mode\tcolor\tcursor\n')
emu.addEventCallback(function()
 if load_state and not loaded then return end
 settings:write(string.format('%d\t%d\t%04X\t%04X\t%04X\t%04X\n',frame,emu.readWord(0x42,emu.memType.snesMemory),emu.readWord(0x44,emu.memType.snesMemory),emu.readWord(0x1C11,emu.memType.snesMemory),emu.readWord(0x1C13,emu.memType.snesMemory),emu.readWord(0x620,emu.memType.snesMemory)))
 if frame%100==0 then settings:flush() end
 local capture=frame>=90 and frame<=130
 for _,event in ipairs(schedule) do if (event[4]=='a' or event[4]=='b') and frame>=event[1] and frame<=event[1]+40 then capture=true end end
 if capture then local f=assert(io.open(out..string.format('transition-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close() end
end,emu.eventType.endFrame)
'''
seq=base+events([(1100,'a'),(1850,'right'),(2000,'down'),(2700,'right'),(2850,'down'),(3550,'right'),(3700,'b'),(4000,'a'),(4300,'b'),(4500,'b'),(4700,'b')])
for f,b in [(1300,'right'),(1600,'left'),(2150,'right'),(2450,'left'),(3000,'right'),(3300,'left')]:seq.append([f,f+199,1,b])
run('speed',4900,dict(load_state=state,input=seq),obs)
seq=base+events([(1100,'down'),(1250,'down'),(1400,'a'),(2200,'right'),(2350,'down'),(3300,'right'),(3450,'down'),(4400,'right'),(4550,'down'),(5500,'right'),(5650,'down'),(5800,'left'),(6000,'right'),(6200,'left'),(6450,'b'),(6700,'a'),(7000,'b'),(7200,'b'),(7400,'b')])
for f,b,n in [(1600,'right',200),(1900,'left',200),(2500,'right',300),(2900,'left',300),(3600,'right',300),(4000,'left',300),(4700,'right',300),(5100,'left',300)]:seq.append([f,f+n-1,1,b])
run('display',7600,dict(load_state=state,input=seq),obs)
# The first three rows commit the mode and return; guide is row three and
# appears for Action Battle. Reenter to exercise each native description.
seq=base+events([(1100,'down'),(1300,'a'),(1550,'up'),(1700,'a'),(1950,'a'),(2200,'down'),(2400,'a'),(2650,'a'),(2900,'down'),(3100,'a'),(3350,'a'),(3600,'down'),(3800,'a')]+[(4100+180*i,'down') for i in range(6)]+[(5400,'b'),(5650,'b'),(5900,'b'),(6150,'b')])
run('battleoptions',6400,dict(load_state=state,input=seq),obs)
