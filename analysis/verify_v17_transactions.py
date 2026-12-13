"""Independent snapshot assertions; only hashes/selected values are published."""
from pathlib import Path
import hashlib,json,sys
R=Path(__file__).resolve().parents[1]
town,guild=sys.argv[1:3]
sha=hashlib.sha1((R/'build/SwordWorld2-English.sfc').read_bytes()).hexdigest()
proof={}
def snap(prefix,name):
 p=R/'analysis'/(prefix+'_'+name)
 run=json.loads((p/'run.json').read_text('utf8'))
 assert run['sha1']==sha and run['exit_code']==0
 d=(p/'wram.bin').read_bytes()
 # Actor identity is record+2. Record+0 is the shared active flag (8000),
 # which cannot establish that Formation actually reordered the members.
 s=dict(money=int.from_bytes(d[0x7A1:0x7A4],'little'),items={d[i]:int.from_bytes(d[i+1:i+3],'little') for i in range(0x1B4D,0x1B83,3) if d[i]},equipment=[int.from_bytes(d[i:i+2],'little') for i in range(0x1B95,0x1BE5,2) if any(d[i:i+2])],party=[int.from_bytes(d[i+2:i+4],'little') for i in range(0x66F,0x737,0x32)],wram_sha256=hashlib.sha256(d).hexdigest(),save_data_sha256=hashlib.sha256((p/'sram.bin').read_bytes()[:0x2000]).hexdigest())
 proof[p.name]=s
 return s
base=snap(town,'field')
buy=snap(town,'goodsbuy');assert buy['money']==base['money']-600 and buy['items'].get(1)==base['items'].get(1)+30,(base,buy)
poor=snap(town,'goodspoor');assert poor['money']==0 and poor['items']==base['items']
full=snap(town,'instrumentfull');assert full['money']==base['money'] and full['equipment']==[0x1411]*40
sale=snap(town,'sellitemyes');assert sale['money']==base['money']+10 and sale['items'].get(1)==base['items'][1]-1 and sale['equipment']==base['equipment']
sale=snap(town,'sellequipyes');assert sale['money']==base['money']+20 and sale['equipment']==base['equipment'][1:] and sale['items']==base['items']
for name in ['sellitems','sellequipment']:
 s=snap(town,name);assert all(s[k]==base[k] for k in ['money','items','equipment']),name
gbase=snap(guild,'field')
for prefix,name,original in [(town,'saveback',base),(guild,'saveno',gbase),(guild,'guildcancel',gbase)]:
 s=snap(prefix,name)
 assert all(s[k]==original[k] for k in ['money','items','equipment','save_data_sha256']),name
for name,cost in [('heartdone',2000),('runedone',3000),('staffdone',110)]:
 s=snap(guild,name);assert s['money']==gbase['money']-cost,(name,s)
assert 0x0145 in proof[guild+'_runedone']['equipment']
assert 0x012A in proof[guild+'_staffdone']['equipment']
for name in ['discardno','discardback']:
 s=snap(guild,name);assert s['equipment']==gbase['equipment'] and s['money']==gbase['money'],name
discard=snap(guild,'discardfull');assert len(discard['equipment'])==len(gbase['equipment'])-1 and discard['money']==gbase['money']
save=snap(guild,'savefixture');reload=snap(guild,'reloadfixture')
assert save['money']==reload['money']==7654 and save['equipment'][0]==reload['equipment'][0]==0x012A
formation=snap(guild,'formation');assert formation['party']==[gbase['party'][0],gbase['party'][2],gbase['party'][1],gbase['party'][3]],(formation,gbase)
out=dict(status='PASS',rom_sha1=sha,snapshots=proof,scope='Exact requested transaction branches, private WRAM fixtures and fresh-process SRAM reload; not all items or save slots.')
(R/'reports/transactions_v17_assertions.json').write_text(json.dumps(out,indent=2),'utf8')
print('PASS: buy/sell/rejections, cancel/Discard, Guild, Formation and fresh SRAM reload')
