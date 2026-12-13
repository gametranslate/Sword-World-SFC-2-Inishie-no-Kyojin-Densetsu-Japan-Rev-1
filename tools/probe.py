from pathlib import Path
import subprocess,json,sys,hashlib
ROOT=Path(__file__).resolve().parents[1]
tag=sys.argv[1] if len(sys.argv)>1 else 'baseline'
frames=int(sys.argv[2]) if len(sys.argv)>2 else 3600
out=ROOT/'analysis'/tag;out.mkdir(parents=True,exist_ok=True)
runtime=ROOT/'tools/runtime'
# All probes share emulator settings and save paths. Hold an OS lock for
# this process lifetime so overlapping launches wait before touching them.
import msvcrt,time
runtime.mkdir(exist_ok=True)
probe_lock=(runtime/'probe.lock').open('a+b')
if probe_lock.seek(0,2)==0:
 probe_lock.write(b'0');probe_lock.flush()
while True:
 probe_lock.seek(0)
 try:
  msvcrt.locking(probe_lock.fileno(),msvcrt.LK_NBLCK,1)
  break
 except OSError:
  time.sleep(0.25)
(runtime/'settings.json').write_text(json.dumps({'Debug':{'ScriptWindow':{'AllowIoOsAccess':True}},'Snes':{'Port1':{'Type':'SnesController'}},'ConfigUpgrade':1}))
lua=r'''
local out=OUT
local frame=0
local schedule=SCHEDULE
local force_voice=FORCEVOICE
local checkpoint_frame=CHECKPOINT
local load_state=LOADSTATE
local loaded=false
local saved=false
local max_tiles=0
local overflow=0
local initialized=false
INSTRUMENT
emu.addMemoryCallback(function() initialized=true end,emu.callbackType.exec,0xC08019)
local function load_checkpoint()
 if load_state and not loaded then
  loaded=true
  local f=assert(io.open(load_state,'rb'));local data=f:read('*a');f:close()
  emu.loadSavestate(data)
  frame=0
  initialized=true
 end
end
emu.addMemoryCallback(load_checkpoint,emu.callbackType.exec,0x00804E)
emu.addMemoryCallback(load_checkpoint,emu.callbackType.exec,0x80804E)
local function save_checkpoint()
 if load_state and not loaded then return end
 if checkpoint_frame and not saved and frame>=checkpoint_frame then
  saved=true
  local f=assert(io.open(out..'checkpoint.mss','wb'));f:write(emu.createSavestate());f:close()
 end
end
emu.addMemoryCallback(save_checkpoint,emu.callbackType.exec,0x0082B4)
emu.addMemoryCallback(save_checkpoint,emu.callbackType.exec,0x8082B4)
local coverage={}
local reads=assert(io.open(out..'reader_calls.tsv','w'))
emu.addMemoryCallback(function(addr,value)
 if force_voice then emu.write(0x05D5,force_voice,emu.memType.snesMemory) end
 local p=emu.readWord(0xA1,emu.memType.snesMemory)+emu.read(0xA3,emu.memType.snesMemory)*65536
 local flags=emu.readWord(0x5C6,emu.memType.snesMemory)
 if not coverage[p] then
  coverage[p]=true
  reads:write(string.format('%d\t%06X\t%04X\t%04X\t%04X\n',frame,p,flags,emu.readWord(0x5C2,emu.memType.snesMemory),emu.readWord(0x5C4,emu.memType.snesMemory)))
 end
end,emu.callbackType.exec,0x82E058)
local trace=assert(io.open(out..'fe_trace.tsv','w'))
emu.addMemoryCallback(function(addr,value)
 local s=emu.getState()
 trace:write(string.format('%d\t%06X\t%04X\t%04X\t%04X\t%04X\n',frame,addr,s['cpu.a'],emu.readWord(0xA1,emu.memType.snesMemory),emu.readWord(0x5C4,emu.memType.snesMemory),emu.readWord(0x702000,emu.memType.snesMemory)))
end,emu.callbackType.exec,0x82EA9C)
local function dump(name,mem)
 local f=assert(io.open(out..name,'wb'));local t={}
 for i=0,emu.getMemorySize(mem)-1 do
  t[#t+1]=string.char(emu.read(i,mem))
  if #t==4096 then f:write(table.concat(t));t={} end
 end
 f:write(table.concat(t));f:close()
end
emu.addEventCallback(function()
 local input={}
 if schedule then
  for _,event in ipairs(schedule) do
   if frame>=event[1] and frame<=event[2] and (frame-event[1])%event[3]==0 then input[event[4]]=true end
  end
 else
  if frame==850 then input.start=true end
  if frame==1650 then input.down=true end
  if frame==1420 or (frame>=1720 and frame%50==20) then input.a=true end
 end
 if probe_input then probe_input(input,frame) end
 emu.setInput(input,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
 frame=frame+1
 if initialized and frame%30==0 then
  local occupied={}
  for i=0,0xFFE,2 do
   local t=emu.readWord(0x7E4000+i,emu.memType.snesMemory)
   local tile=t%1024
   if (t & 0x3C00)==0x3C00 and tile>=0x12D and tile<0x1E9 and tile~=0x12E and tile~=0x136 then occupied[tile]=true end
  end
  local count=0;for _ in pairs(occupied) do count=count+1 end
  if count>max_tiles then max_tiles=count end
  if emu.readWord(0x702008,emu.memType.snesMemory)~=0 then overflow=1 end
 end
 if frame%100==0 or frame==1460 then
  local f=assert(io.open(out..string.format('%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
 if frame==FRAMES and (not load_state or loaded) then
  local mf=assert(io.open(out..'metrics.json','w'))
  mf:write(string.format('{"frames":%d,"max_compact_tiles":%d,"capacity":186,"overflow":%d,"initialized":%s,"loaded_checkpoint":%s}',frame,max_tiles,overflow,tostring(initialized),tostring(loaded)));mf:close()
  local f=io.open(out..'state.txt','w');for k,v in pairs(emu.getState()) do f:write(k..'='..tostring(v)..'\n') end;f:close()
  dump('wram.bin',emu.memType.snesWorkRam)
  dump('vram.bin',emu.memType.snesVideoRam)
  dump('cgram.bin',emu.memType.snesCgRam)
  local sf=assert(io.open(out..'sram.bin','wb'));local st={}
  for i=0,0x3FFF do st[#st+1]=string.char(emu.read(0x700000+i,emu.memType.snesMemory)) end
  sf:write(table.concat(st));sf:close()
  trace:close()
  reads:close()
  emu.stop(0)
 end
end,emu.eventType.endFrame)
'''.replace('OUT',json.dumps(out.as_posix()+'/')).replace('FRAMES',str(frames))
schedule='nil'
force_voice='nil'
checkpoint='nil';load_state='nil'
instrument=''
if len(sys.argv)>4:
    events=json.loads(Path(sys.argv[4]).read_text('utf8'))
    if isinstance(events,dict):
        if events.get('instrument'):
            instrument=Path(events['instrument']).read_text('utf8')
        force_voice=str(events['force_voice']) if 'force_voice' in events else 'nil'
        checkpoint=str(events['save_at']) if 'save_at' in events else 'nil'
        if events.get('load_state'):
            statepath=Path(events['load_state']).resolve()
            load_state=json.dumps(statepath.as_posix())
        events=events.get('input',[])
    schedule='{'+','.join('{'+','.join(json.dumps(x) for x in row)+'}' for row in events)+'}'
lua=lua.replace('SCHEDULE',schedule)
lua=lua.replace('FORCEVOICE',force_voice)
lua=lua.replace('CHECKPOINT',checkpoint).replace('LOADSTATE',load_state)
lua=lua.replace('INSTRUMENT',instrument)
script=out/'probe.lua';script.write_text(lua,'utf-8')
rom=Path(sys.argv[3]).resolve() if len(sys.argv)>3 else next((ROOT/'rom').glob('*.sfc'))
if load_state!='nil':
    info=json.loads((statepath.parent/'run.json').read_text('utf8'))
    assert info['sha1']==hashlib.sha1(rom.read_bytes()).hexdigest(),'Savestate belongs to a different build'
p=subprocess.run([str(runtime/'Mesen.exe'),'--testRunner',str(script),str(rom),'--enableStdout','--doNotSaveSettings','--timeout=180'],capture_output=True,timeout=190,creationflags=0x08000000)
(out/'log.txt').write_bytes(p.stdout+p.stderr)
(out/'run.json').write_text(json.dumps({'rom':str(rom),'sha1':hashlib.sha1(rom.read_bytes()).hexdigest(),'exit_code':p.returncode,'frames_requested':frames,'lua_sha256':hashlib.sha256(script.read_bytes()).hexdigest(),'instrumented':bool(instrument),'checkpoint_input':load_state if load_state!='nil' else None},indent=2),'utf8')
print(p.returncode,p.stdout.decode(errors='replace')[-2000:],p.stderr.decode(errors='replace')[-500:])
