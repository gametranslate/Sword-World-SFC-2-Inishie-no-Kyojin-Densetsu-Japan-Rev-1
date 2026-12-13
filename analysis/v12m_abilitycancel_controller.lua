local log=assert(io.open(out..'events.tsv','w'))
for _,a in ipairs({0x81B6D0,0x81B73B,0x82DBA5,0x82DBB6,0x82DBBD,0xFEB000,0x84DC1F,0x84BF80,0x84C0A6,0x84C303,0x84C381,0x84C515,0x84C584,0x84C187,0x84C1A2,0x84C1B1,0x84C635,0x84CBE7,0x88BECA,0x82E44D}) do
 emu.addMemoryCallback(function(addr)
  if load_state and not loaded then return end
  local s=emu.getState();local sp=s['cpu.sp']
  log:write(string.format('%d\t%d\t%06X\t%04X\t%04X\t%04X\t%04X\t%06X\n',frame,s.masterClock,addr,emu.readWord(0x1BE5,emu.memType.snesMemory),emu.readWord(0x061A,emu.memType.snesMemory),emu.readWord(0x42,emu.memType.snesMemory),s['cpu.ps'],emu.readWord(sp+1,emu.memType.snesMemory)+emu.read(sp+3,emu.memType.snesMemory)*65536));log:flush()
 end,emu.callbackType.exec,a)
end
-- Isolated runtime fixture: provide XP without changing SRAM or ROM.
local seeded=false
local f=assert(io.open(out..'purchase.tsv','w'))
f:write('frame\txp\tfighter\tdex\tpage\tcursor\n')
local function r(a) return emu.read(a,emu.memType.snesMemory) end
emu.addMemoryCallback(function()
 if seeded then return end
 seeded=true
 local actor=emu.readWord(0x079F,emu.memType.snesMemory)
 local id=emu.readWord(actor+2,emu.memType.snesMemory)
 assert(id==100,'Unexpected fixture actor')
 local base=emu.readWord(0x89DB88+(id-100)*2,emu.memType.snesMemory)
 assert(base==0x07AC,'Unexpected actor mapping')
 emu.write(base+0x17,0x20,emu.memType.snesMemory)
 emu.write(base+0x18,0x4E,emu.memType.snesMemory)
 emu.write(base+0x19,0,emu.memType.snesMemory)
end,emu.callbackType.exec,0x84C0A6)
emu.addEventCallback(function()
 if seeded and frame%100==0 then
  f:write(string.format('%d\t%d\t%d\t%d\t%d\t%04X\n',frame,r(0x7C3)+256*r(0x7C4)+65536*r(0x7C5),r(0x7B8),r(0x7B0),r(0xA51),emu.readWord(0x620,emu.memType.snesMemory)));f:flush()
 end
end,emu.eventType.endFrame)
-- Verify native opaque fill immediately after both selection prompts render.
-- Read-only: actual FE release code owns all writes and every cursor update.
local gutter_samples=0
local gutter_errors=0
local gutter_skills=0
local gutter_abilities=0
local gutter_log=assert(io.open(out..'gutter.tsv','w'))
gutter_log:write('frame\tentry\trow\ttile\n')
local function check_gutter(addr)
 if addr==0x84C654 then gutter_skills=gutter_skills+1 else gutter_abilities=gutter_abilities+1 end
 for y=7,26 do
  local tile=emu.readWord(0x7E4000+y*64+4,emu.memType.snesMemory)
  gutter_samples=gutter_samples+1
  local expected=(y==7 and 0x2102) or (y==26 and 0x2107) or 0x2120
  if tile~=expected then gutter_errors=gutter_errors+1 end
  gutter_log:write(string.format('%d\t%06X\t%d\t%04X\n',frame,addr,y,tile))
 end
 gutter_log:flush()
 local f=assert(io.open(out..'gutter_checks.json','w'))
 f:write(string.format('{"samples":%d,"errors":%d,"skills":%d,"abilities":%d}',gutter_samples,gutter_errors,gutter_skills,gutter_abilities));f:close()
end
emu.addMemoryCallback(check_gutter,emu.callbackType.exec,0x84C654)
emu.addMemoryCallback(check_gutter,emu.callbackType.exec,0x84CC09)
-- Read-only regression guard for the shared FE confirmation modal.
local confirm_samples,confirm_errors,level_modals=0,0,0
local confirm_log=assert(io.open(out..'confirm.tsv','w'))
confirm_log:write('frame\tcaller\tallocation_end\terrors\n')
emu.addMemoryCallback(function()
 if load_state and not loaded then return end
 local s=emu.getState(); local sp=s['cpu.sp']
 local ret=emu.readWord(sp+1,emu.memType.snesMemory)+emu.read(sp+3,emu.memType.snesMemory)*65536
 if ret<0xFECF00 or ret>=0xFED100 then return end
 local caller=emu.readWord(sp+4,emu.memType.snesMemory)+emu.read(sp+6,emu.memType.snesMemory)*65536
 local x=emu.readWord(0x70204C,emu.memType.snesMemory)-2
 local y=emu.readWord(0x70204E,emu.memType.snesMemory)-1
 local function tile(col,row) return emu.readWord(0x7E4000+row*64+col*2,emu.memType.snesMemory) end
 local errors=0
 local function check(ok) if not ok then errors=errors+1 end end
 check(tile(x,y)==0x2101 and tile(x+6,y)==0x2103)
 check(tile(x,y+6)==0x2106 and tile(x+6,y+6)==0x2108)
 for row=y+1,y+5 do check(tile(x,row)==0x2104 and tile(x+6,row)==0x2105) end
 for col=x+1,x+5 do check(tile(col,y)==0x2102 and tile(col,y+6)==0x2107) end
 local limit=emu.readWord(0x05C4,emu.memType.snesMemory)
 check(limit>=0x23C3 and limit<0x23E0)
 for _,row in ipairs({y+1,y+3}) do
  local id=tile(x+2,row)%1024
  check(id>=0x3C0 and id<0x3E0)
 end
 if caller==0x84C99C or caller==0x84CB81 then
  level_modals=level_modals+1
  for row=7,26 do for col=1,21 do
   -- Native rectangle fill ORs palette $2000 onto transparent tile $0100.
   if col>7 or row>13 then check(tile(col,row)==0x2100) end
  end end
 end
 confirm_samples=confirm_samples+1;confirm_errors=confirm_errors+errors
 confirm_log:write(string.format('%d\t%06X\t%04X\t%d\n',frame,caller,limit,errors));confirm_log:flush()
 local f=assert(io.open(out..'confirm_checks.json','w'))
 f:write(string.format('{"samples":%d,"errors":%d,"level_modals":%d}',confirm_samples,confirm_errors,level_modals));f:close()
end,emu.callbackType.exec,0x82DB69)
