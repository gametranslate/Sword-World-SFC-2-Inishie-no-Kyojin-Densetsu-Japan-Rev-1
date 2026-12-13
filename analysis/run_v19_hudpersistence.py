"""Private CPU-entry fixtures; production ROM is unchanged during a probe."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+9,1,b] for f,b in xs]
obs=text('analysis/v15_observer.lua')+text('analysis/v16_economy.lua')
state=f'analysis/{PREFIX}_field/checkpoint.mss'
base=[(100,'x'),(300,'a')]
def invoke(address,prepare='',extra=''):
 return '''
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 PREPARE
 local s=emu.getState();s['cpu.k']=BANK;s['cpu.pc']=PC;emu.setState(s)
 local f=assert(io.open(out..'fixture.txt','w'));f:write('Private CPU entry fixture ADDRESS; ROM unchanged, copied SRAM only.');f:close()
end,emu.callbackType.exec,0x83936D)
'''.replace('PREPARE',prepare).replace('BANK',str(address>>16)).replace('PC',str(address&65535)).replace('ADDRESS',hex(address))+extra
def write(a,v):return f'emu.writeWord({a},{v},emu.memType.snesMemory)\n'

controller=r"""
local m=emu.memType.snesMemory
local function r(a) return emu.readWord(a,m) end
local function w(a,v) emu.writeWord(a,v,m) end
local armed=false;local helper=nil;local compared=0;local published=0;local snapshots={};local phase=0
local function bytes(a,n) local t={} for i=0,n-1 do t[#t+1]=emu.read(a+i,m) end return table.concat(t,',') end
local function save(name) local f=assert(io.open(out..name..'.png','wb'));f:write(emu.takeScreenshot());f:close() end
emu.addMemoryCallback(function()
 if not loaded or armed then return end
 armed=true
 -- Private RAM-only loop uses production clear, log composition, and publish.
 local code={0x22,0x52,0x91,0x80,0x22,0x00,0xFC,0xFE,0x22,0x40,0xF9,0xFE,0x22,0x4D,0xE4,0x82,0x5C,0x00,0xF8,0x7F}
 for i,b in ipairs(code) do emu.write(0x7FF7FF+i,b,m) end
 w(0xD0,0x066F);w(0xD2,0x0E78);w(0x0E7A,0xFD)
 w(0x1CF4,0x8000);w(0x061A,0);w(0x70205C,0);w(0x702068,1)
 local s=emu.getState();s['cpu.k']=0x7F;s['cpu.pc']=0xF800;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
emu.addMemoryCallback(function()
 if not armed then return end
 local nextPhase=frame<800 and 1 or frame<1100 and 2 or frame<1400 and 3 or frame<1800 and 4 or frame<2100 and 5 or 6
 if phase==nextPhase then return end
 phase=nextPhase
 if phase==2 then w(0x067F,0x0609) end
 if phase==3 then w(0x1CF4,0);w(0x702068,0) end
 if phase==4 then
  w(0x1CF4,0x8000)
  for i=0,0x31 do emu.write(0x0737+i,emu.read(0x06A1+i,m),m);emu.write(0x0769+i,emu.read(0x0705+i,m),m) end
 end
 if phase==5 then w(0x0747,0x6363);w(0x0779,0x0000) end
 if phase==6 then w(0x1CF4,0);w(0x702068,0) end
end,emu.callbackType.exec,0x7FF800)
emu.addMemoryCallback(function()
 if not armed then return end
 helper={state=emu.getState(),dp=bytes(0x20,24),ptr=bytes(0xA1,4),party=bytes(0x66F,300),renderer={}}
 for _,a in ipairs({0x702000,0x702002,0x70200A,0x70200C,0x702010,0x70201E,0x70205E,0x05E6,0x05E8,0x05C2,0x05C4}) do helper.renderer[a]=r(a) end
end,emu.callbackType.exec,0xFEFA00)
emu.addMemoryCallback(function()
 if not helper then return end
 local s=emu.getState()
 for _,k in ipairs({'cpu.a','cpu.x','cpu.y','cpu.ps','cpu.d','cpu.dbr'}) do assert(s[k]==helper.state[k],k..' changed') end
 assert(s['cpu.sp']==helper.state['cpu.sp']+3,'stack not balanced')
 assert(bytes(0x20,24)==helper.dp and bytes(0xA1,4)==helper.ptr,'caller scratch damaged')
 assert(bytes(0x66F,300)==helper.party,'gameplay data changed by HUD')
 for a,v in pairs(helper.renderer) do assert(r(a)==v,string.format('renderer %06X changed',a)) end
 compared=compared+1;helper=nil
end,emu.callbackType.exec,0xFECA44)
emu.addMemoryCallback(function()
 if not armed then return end
 published=published+1
 if phase==1 or phase==2 or phase==4 or phase==5 then
  assert(r(0x70206C)==1 and r(0x702060)==1,'battle HUD not published')
  assert(r(0x717B04)==r(0x067F),'stale HP/MP snapshot')
  assert(emu.readWord(0x206C,emu.memType.snesVideoRam)==r(0x7E406C),'HUD corner not transferred')
 elseif phase>=3 then assert(r(0x70206C)==0 and r(0x702060)==0,'HUD stuck after battle exit') end
end,emu.callbackType.exec,0x82E574)
emu.addEventCallback(function()
 if not armed then return end
 for _,f in ipairs({700,1000,1300,1700,2000,2400}) do if frame==f then save('phase-'..phase);snapshots[#snapshots+1]=phase end end
 if frame==2450 then
  assert(compared>100 and published>100 and #snapshots==6,'fixture incomplete')
  local f=assert(io.open(out..'hud_assertions.json','w'));f:write(string.format('{"status":"PASS","helper_preservation_checks":%d,"publications":%d,"phases":6,"four_and_six_members":true,"hp_mp_refresh":true,"exit_hides_hud":true}',compared,published));f:close()
 end
end,emu.eventType.endFrame)
"""
run('hudpersistence',2500,dict(load_state=state,input=ev(base)),controller)
