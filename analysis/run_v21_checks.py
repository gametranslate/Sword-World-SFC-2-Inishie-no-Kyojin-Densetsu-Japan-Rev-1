"""Exact v21 image, copied SRAM, per-record built-text rendering fixtures."""
from pathlib import Path
import sys, json, shutil, hashlib, subprocess, struct
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'tools'),str(R/'adapter')]
from codec import encode,read_built
from recon import a2o,o2a
import lean,layout
ROM=R/'build/SwordWorld2-English.sfc'; SHA=hashlib.sha1(ROM.read_bytes()).hexdigest()
prefix='v21a'; state=f'analysis/{prefix}_field/checkpoint.mss'
manifest=[]

def run(name,frames,spec,controller='',save=None,record=None):
 tag=prefix+'_'+name; rom=ROM.with_name('SW2-'+tag+'.sfc')
 assert not rom.exists(),tag
 shutil.copyfile(ROM,rom)
 if save:shutil.copyfile(R/save,R/f'tools/runtime/Saves/{rom.stem}.srm')
 if controller:
  rel=f'analysis/{tag}_controller.lua';(R/rel).write_text(controller,encoding='utf8');spec['instrument']=rel
 schedule=R/f'analysis/{tag}_schedule.json';schedule.write_text(json.dumps(spec),encoding='utf8')
 p=subprocess.run([sys.executable,'-X','utf8','tools/probe.py',tag,str(frames),str(rom),str(schedule)],cwd=R,capture_output=True)
 assert p.returncode==0,p.stderr.decode(errors='replace')
 meta=json.loads((R/f'analysis/{tag}/run.json').read_text());metrics=json.loads((R/f'analysis/{tag}/metrics.json').read_text())
 assert meta['sha1']==SHA and meta['exit_code']==0 and metrics['frames']==frames and metrics['initialized'] and not metrics['overflow'],tag
 log=(R/f'analysis/{tag}/log.txt').read_text(errors='replace');assert not any(s in log for s in ['stack traceback','Script error','Lua error','assertion failed'])
 manifest.append(dict(tag=tag,record=record,run=meta,metrics=metrics))
 (R/'analysis/v21_runs.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
 print(tag+' complete',flush=True)

run('field',2500,dict(input=[],save_at=2300),(R/'analysis/v20a_field_controller.lua').read_text(), 'analysis/creation_v03_user_report/user-save.srm')
run('battle',7000,dict(load_state=state,input=[[100,109,1,'x'],[300,309,1,'a']]),(R/'analysis/v20a_nativecombat_controller.lua').read_text())
rom=ROM.read_bytes();mapping={}
for bank in range(64):
 tableptr,count,_=struct.unpack_from('<IHH',rom,0x208000+bank*8)
 for i in range(count):
  old,new,nb,_=struct.unpack_from('<HHHH',rom,a2o(tableptr)+i*8)
  mapping[((bank+128)<<16)|old]=(nb<<16)|new
records={r['id']:r for r in json.loads((R/'data/records.json').read_text())}
rows=lean.read_tsv(R/'audit/v21/apply.tsv')
for fix in rows:
 rid=fix['id'];rec=records[rid];addr=o2a(rec['offset']);offset=a2o(mapping.get(addr,addr))
 decoded,_=read_built(rom,offset,rec['encoding']=='sjis')
 # A name is a bare label; add the normal dialog pause only in the fixture.
 variants=layout.variants(decoded)
 for index,selected in enumerate(variants):
  if not selected.endswith('[wait]'):selected+='[wait]'
  payload=(bytes.fromhex('8000')+encode(selected)).hex()
  assert len(payload)//2<0xC00
  controller="""
local redirected=false
emu.addMemoryCallback(function()
 if redirected or not loaded then return end
 redirected=true
 local hex='PAYLOAD'
 for i=0,0x77FF do emu.write(0x710000+i,0,emu.memType.snesMemory) end
 for i=1,#hex,2 do emu.write(0x717400+(i-1)/2,tonumber(hex:sub(i,i+1),16),emu.memType.snesMemory) end
 local s=emu.getState();s['cpu.k']=0x82;s['cpu.pc']=0xFAB5;emu.setState(s)
end,emu.callbackType.exec,0x83936D)
""".replace('PAYLOAD',payload)
  name=rid+'_v'+str(index+1)
  run(name,1900,dict(load_state=state,input=[[100,109,1,'x'],[300,309,1,'a'],[1300,1309,1,'a']]),controller,record=dict(id=rid,variant=index+1,built_text=selected,method='Built record decoded, voice selected, re-encoded into isolated native History buffer; not native story/caller coverage'))
