"""Launch the same field-menu input and native message-choice fixture for each supplied ROM."""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys
root,work,out=map(Path,sys.argv[1:4])
cfg=json.loads((root/'data/project.json').read_text())
rec=next(r for r in json.loads((root/'data/records.json').read_text()) if r['id']=='M004_02B')
assert json.loads((root/'analysis/messages.json').read_text())['groups']['4']['pointers'][0x2b]==rec['offset']
controller=(work/'analysis/v11f_field_controller.lua').read_text(encoding='utf8')+r'''
local m=emu.memType.snesMemory
local opened=false
local log=assert(io.open(out..'audit.tsv','w'))
local function trace(s) log:write(frame..'\t'..s..'\n'); log:flush() end
emu.addEventCallback(function()
 if frame==2200 then
  local values={99,100,144,255}
  for i,value in ipairs(values) do
   local p=0x066F+(i-1)*0x32
   assert(emu.readWord(p,m)&0x8000~=0)
   emu.write(p+0x10,value,m);emu.write(p+0x11,value,m)
  end
 end
 if frame==2400 then
  for i=0,3 do trace(string.format('hp_mp_slot_%d\t%04X',i+1,emu.readWord(0x67F+i*0x32,m))) end
 end
end,emu.eventType.endFrame)
emu.addMemoryCallback(function()
 if frame<2950 or opened then return end
 opened=true
 emu.writeWord(0x7FF000,4,m);emu.write(0x7FF002,0x2B,m);emu.writeWord(0x7FF003,0xFFFF,m)
 emu.writeWord(0xA9,0xF000,m);emu.writeWord(0xAB,0x7F,m)
 emu.writeWord(0x20,3,m);emu.writeWord(0x22,0,m);emu.writeWord(0x1BE9,0,m)
 local s=emu.getState();s['cpu.k']=0x84;s['cpu.pc']=0x9CFA;emu.setState(s)
 trace('choice_fixture')
end,emu.callbackType.exec,0x83936D)
emu.addMemoryCallback(function()
 if opened then trace(string.format('draw_msg\t%06X',emu.readWord(0xA1,m)+65536*emu.read(0xA3,m))) end
end,emu.callbackType.exec,0x849D29)
emu.addMemoryCallback(function()
 if opened then trace('choice_return\t'..emu.readWord(0x42,m)) end
end,emu.callbackType.exec,0x849D89)
'''
fixture=work/'analysis/v18_baseline/live.srm'
for label,img,sha in [('jp',work/cfg['clean_rom'],'a90412a32828fdf02968bf7b1f2efd57453ef031'),('v21',root/'build/SW2-v22base_solo.sfc','ec2979713a93adf817500e9081d3c2e4347c0ed8'),('v22',work/cfg['build_rom'],'8645332a4992c8ae1c908e5895c8396822a8c739')]:
    assert hashlib.sha1(img.read_bytes()).hexdigest()==sha
    tag=f'recheck_{label}';path=work/'build'/f'{tag}.sfc';shutil.copyfile(img,path)
    save=work/'tools/runtime/Saves'/f'{tag}.srm';assert not save.exists();shutil.copyfile(fixture,save)
    script=work/'analysis'/f'{tag}_instrument.lua';script.write_text(controller,encoding='utf8')
    schedule=work/'analysis'/f'{tag}.json'
    buttons=[(2300,'x'),(2500,'b'),(2800,'x'),(3000,'a'),(3900,'down'),(4200,'a')]
    schedule.write_text(json.dumps({'input':[[f,f+4,1,b] for f,b in buttons],'instrument':script.as_posix()}),encoding='utf8')
    subprocess.run([sys.executable,'-X','utf8','tools/probe.py',tag,'4400',str(path),str(schedule)],cwd=work,check=True,stdout=subprocess.DEVNULL)
    d=work/'analysis'/tag;dst=out/tag;dst.mkdir(exist_ok=True)
    for n in ['run.json','metrics.json','audit.tsv','log.txt','reader_calls.tsv','02400.png','03500.png','04000.png','controller_phases.tsv']:
        if (d/n).is_file():shutil.copyfile(d/n,dst/n)
    shutil.copyfile(script,dst/'instrument.lua')
    print(label,(d/'audit.tsv').read_text(),flush=True)

