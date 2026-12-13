exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def ev(xs):return [[f,f+9,1,b] for f,b in xs]
state=f'analysis/{PREFIX}_field/checkpoint.mss'
log='''
local hf=assert(io.open(out..'history.tsv','w'))
emu.addMemoryCallback(function()
 if not loaded then return end
 local m=emu.memType.snesMemory
 emu.writeWord(0x5C6,emu.readWord(0x5C6,m)|0x100,m)
 hf:write(string.format('%d\\tlog-enabled\\t%04X\\n',frame,emu.readWord(0xA5,m)));hf:flush()
end,emu.callbackType.exec,0x82E3F0)
emu.addMemoryCallback(function()
 if not loaded then return end
 hf:write(string.format('%d\\tcopy-history\\n',frame));hf:flush()
end,emu.callbackType.exec,0x82E42B)
emu.addMemoryCallback(function()
 if not loaded then return end
 local m=emu.memType.snesMemory
 hf:write(string.format('%d\\tview\\t%02X:%04X\\tindex=%d\\n',frame,emu.readWord(0xA3,m),emu.readWord(0xA1,m),emu.readWord(0,m)));hf:flush()
end,emu.callbackType.exec,0x82FB00)
emu.addEventCallback(function()
 if not loaded then return end
 if frame%100==0 then
  local f=assert(io.open(out..'history.bin','wb'));local t={}
  for i=0,0x77FF do t[#t+1]=string.char(emu.read(0x710000+i,emu.memType.snesMemory)) end
  f:write(table.concat(t));f:close()
 end
end,emu.eventType.endFrame)
'''
run('historylogged',4600,dict(load_state=state,input=ev([(100,'a'),(450,'a'),(1000,'a'),(1300,'x'),(1500,'right'),(1700,'down'),(1900,'a'),(2150,'down'),(2350,'down'),(2550,'a'),(3100,'up'),(3450,'down'),(3800,'b'),(4100,'b')]),save_at=2900),log+text('analysis/v15_observer.lua'))
records=json.loads((R/'data/records.json').read_text('utf8'))
def src(rid):
 p=next(r['offset'] for r in records if r['id']==rid)
 return 0x808000|((p&0x3F8000)<<1)|(p&0x7FFF)
redirect='''
local message=0
local sources={SOURCES}
emu.addMemoryCallback(function()
 if not loaded then return end
 local m=emu.memType.snesMemory
 if emu.readWord(0xA1,m)==0xB8F6 and emu.readWord(0xA3,m)==0x88 then
  message=message+1;local p=sources[math.min(message,#sources)]
  emu.writeWord(0xA1,p&65535,m);emu.writeWord(0xA3,p>>16,m)
 end
end,emu.callbackType.exec,0x82E058)
'''.replace('SOURCES',','.join(map(str,[src('M078_08D'),src('M0C8_003')])))
seq=[(100,'a'),(450,'a'),(1500,'a'),(1800,'a'),(2100,'a'),(3000,'a'),(3300,'x'),(3500,'right'),(3700,'down'),(3900,'a'),(4150,'down'),(4350,'down'),(4550,'a'),(5100,'up'),(5650,'down'),(6100,'b'),(6500,'a'),(7000,'b')]
run('historylong2',7400,dict(load_state=state,input=ev(seq),save_at=4900),redirect+log+text('analysis/v15_observer.lua'))
