"""CPU-only fixture exercises the released commit code and native History UI.
No ROM byte or live save is modified. Synthetic messages are deliberately >128B.
"""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
sys.path.insert(0,str(R/'adapter'))
from codec import encode
payloads=[]
for i in range(1,34):
 body=encode(f'History record {i:02d}.[n]This message exceeds the old limit.[n]The complete final line must remain.')
 payloads.append(bytes.fromhex('8000')+body+bytes(1022-len(body)))
controller=r'''
local opening=0;local committed=0;local opened=-1;local closed=-1
local records={PAYLOADS}
local m=emu.memType.snesMemory
local lf=assert(io.open(out..'stress.tsv','w'))
local function dump(name,address,size)
 local f=assert(io.open(out..name,'wb'));local t={}
 for i=0,size-1 do t[#t+1]=string.char(emu.read(address+i,m)) end
 f:write(table.concat(t));f:close()
end
emu.addMemoryCallback(function()
 if not loaded then return end
 opening=opening+1;opened=-1;closed=-1
 if opening==1 then dump('gameplay-before.bin',0x700000,0x2000) end
 local count=opening==1 and 32 or (opening==3 and 1 or 0)
 local p=0x7FF800
 for i=1,count do
  for _,b in ipairs({0x22,0,0xF5,0xFE}) do emu.write(p,b,m);p=p+1 end
 end
 -- Continue into the native History entry with the original caller's stack.
 for _,b in ipairs({0x5C,0xB5,0xFA,0x82}) do emu.write(p,b,m);p=p+1 end
 local s=emu.getState();s['cpu.k']=0x7F;s['cpu.pc']=0xF800;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
emu.addMemoryCallback(function()
 if not loaded then return end
 committed=committed+1
 assert(committed<=33,'unexpected extra commit')
 local hex=records[committed]
 for i=1,#hex,2 do emu.write(0x704000+(i-1)/2,tonumber(hex:sub(i,i+1),16),m) end
end,emu.callbackType.exec,0xFEF500)
emu.addMemoryCallback(function()
 if not loaded then return end
 lf:write(string.format('%d\tview\t%d\t%d\t%04X\t%d\n',frame,opening,committed,emu.readWord(0xA1,m),emu.readWord(0,m)));lf:flush()
 if opened<0 then
  opened=frame
  dump('ring-'..opening..'.bin',0x710000,0x7800)
  dump('gameplay-after-'..opening..'.bin',0x700000,0x2000)
 end
end,emu.callbackType.exec,0x82FB00)
emu.addMemoryCallback(function()
 if not loaded then return end
 closed=frame;lf:write(string.format('%d\texit\t%d\n',frame,opening));lf:flush()
end,emu.callbackType.exec,0x82FB88)
local function probe_input(input,f)
 if opening==0 then
  if f==100 then input.x=true elseif f==300 then input.a=true end
 elseif closed>=0 then
  if opening<3 then
   local t=f-closed
   if t==100 then input.b=true elseif t==200 then input.x=true elseif t==400 then input.a=true end
  end
 elseif opened>=0 then
  local t=f-opened
  if opening==1 then
   if t>=200 and t<=2060 and (t-200)%60==0 then input.up=true end
   if t>=2300 and t<=4160 and (t-2300)%60==0 then input.down=true end
   if t==4500 then input.b=true end
  elseif t==500 then input.b=true end
 end
end
'''.replace('PAYLOADS',','.join(json.dumps(p.hex()) for p in payloads))
run('historystress',7600,dict(load_state=f'analysis/{PREFIX}_field/checkpoint.mss',input=[]),controller)
if not ONLY or 'historystress' in ONLY:
 folder=R/f'analysis/{PREFIX}_historystress'
 assert (folder/'ring-1.bin').read_bytes()==b''.join(payloads[2:32])
 assert (folder/'ring-2.bin').read_bytes()==b''.join(payloads[2:32])
 assert (folder/'ring-3.bin').read_bytes()==b''.join(payloads[3:33])
 before=(folder/'gameplay-before.bin').read_bytes()
 for i in range(1,4):assert (folder/f'gameplay-after-{i}.bin').read_bytes()==before
 views=[line.split('\t') for line in (folder/'stress.tsv').read_text().splitlines() if '\tview\t' in line]
 assert {int(v[5]) for v in views if v[2]=='1'}==set(range(30))
 assert sum('\texit\t' in line for line in (folder/'stress.tsv').read_text().splitlines())==3
 proof=dict(status='PASS',sha1=SHA,commits=33,retained=30,all_indices_visited=True,exit_reopen=True,append_after_review=True,gameplay_sram_unchanged=True,fixture='Synthetic 3-line English records; real released commit routine and native viewer')
 (folder/'assertions.json').write_text(json.dumps(proof,indent=2),'utf8')
 print(json.dumps(proof),flush=True)
