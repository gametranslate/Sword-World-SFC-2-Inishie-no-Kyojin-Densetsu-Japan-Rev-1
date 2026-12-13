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

prep=write(0x1CF4,0x8000)+write(0x0E7C,0xA0)+write(0x0E7E,0xF0)+write(0x0E9D,0xA0)+write(0x0E9F,0xF0)+write(0x0E95,0xA0)+write(0x0E97,0xF0)+write(0x0EAA,0)
controller=r"""
local events=assert(io.open(out..'battle.tsv','w'))
local commandAt=nil
local commandCount=0
for _,addr in ipairs({0x8F8000,0x8DCC3A,0x8F85BA,0x8FC5BD,0x8FC779,0x8FC725,0x8F8237,0x8F826C}) do
 emu.addMemoryCallback(function(a)
  if a==0x8DCC3A then commandAt=frame;commandCount=commandCount+1 end
  events:write(string.format('%d\t%06X\t%04X\t%04X\n',frame,a,emu.readWord(0x1CF4,emu.memType.snesMemory),emu.readWord(0x067F,emu.memType.snesMemory)));events:flush()
  local f=assert(io.open(out..string.format('battle-%05d-%06X.png',frame,a),'wb'));f:write(emu.takeScreenshot());f:close()
 end,emu.callbackType.exec,addr)
end
function probe_input(input,f)
 if f>=560 and f<572 then input.right=true;return end
 if f<600 then return end
 if f>=2600 then
  emu.writeWord(0x1CF4,emu.readWord(0x1CF4,emu.memType.snesMemory)|4,emu.memType.snesMemory)
  if f<2612 then input.b=true
  elseif commandAt and f-commandAt<250 then
   local age=f-commandAt
   if age>=60 and age<72 then input.up=true end
   if age>=160 and age<172 then input.a=true end
  else input.a=(f%90<12) end
  return
 end
 if commandAt and f-commandAt<600 then
  local age=f-commandAt
  if age>=60 and age<72 then input.down=true end
  if age>=160 and age<172 then input.a=true end
  if age>=400 and age<412 then input.down=true end
  if age>=500 and age<512 then input.a=true end
 elseif f%90<12 then input.a=true end
end
"""
run('nativewalk',1500,dict(load_state=state,input=ev(base)),invoke(0x8DCDC1,prep,controller)+obs)
