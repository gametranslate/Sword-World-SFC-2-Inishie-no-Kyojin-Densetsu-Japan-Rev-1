from pathlib import Path
import sys, json, hashlib, shutil, subprocess
R=Path.cwd()
obs=(R/'analysis/v15_observer.lua').read_text('utf8')
extra=r'''
local curs=assert(io.open(out..'cursors.tsv','w'))
emu.addEventCallback(function()
 if load_state and not loaded then return end
 curs:write(string.format('%d\t%04X\t%04X\t%04X\t%04X\t%04X\t%04X\t%04X\n',frame,emu.readWord(0x620,emu.memType.snesMemory),emu.readWord(0x624,emu.memType.snesMemory),emu.readWord(0x628,emu.memType.snesMemory),emu.readWord(0x62c,emu.memType.snesMemory),emu.readWord(0x7e43e8,emu.memType.snesMemory),emu.readWord(0x1ff8,emu.memType.snesMemory),emu.readWord(0x1ffa,emu.memType.snesMemory)))
 if frame%30==0 then curs:flush() end
end,emu.eventType.endFrame)
'''
for label,source,checkpoint in [('old','SwordWorld2-English.sfc','v14a_exit'),('current','build/SwordWorld2-English.sfc','v15c_exit')]:
 tag='v15e_'+label
 rom=R/'build'/('SW2-'+tag+'.sfc');assert not rom.exists();shutil.copyfile(R/source,rom)
 controller=R/f'analysis/{tag}_controller.lua';controller.write_text('local function capture(f) return f>=80 and f<=400 and f%5==0 end\n'+obs+extra,'utf8')
 spec=R/f'analysis/{tag}_schedule.json';spec.write_text(json.dumps(dict(load_state=f'analysis/{checkpoint}/checkpoint.mss',input=[[100,111,1,'a']],instrument=str(controller))),'utf8')
 subprocess.run([sys.executable,'-X','utf8','tools/probe.py',tag,'600',str(rom),str(spec)],check=True)
 print(tag,flush=True)
