local log=assert(io.open(out..'events.tsv','w'))
for _,a in ipairs({0x81B6D0,0x81B73B,0x82DBA5,0x82DBB6,0x82DBBD,0xFEB000,0x84DC1F,0x84BF80,0x84C0A6,0x84C303,0x84C381,0x84C515,0x84C584,0x84C187,0x84C1A2,0x84C1B1,0x84C635,0x84CBE7,0x88BECA,0x82E44D}) do
 emu.addMemoryCallback(function(addr)
  if load_state and not loaded then return end
  local s=emu.getState();local sp=s['cpu.sp']
  log:write(string.format('%d\t%d\t%06X\t%04X\t%04X\t%04X\t%04X\t%06X\n',frame,s.masterClock,addr,emu.readWord(0x1BE5,emu.memType.snesMemory),emu.readWord(0x061A,emu.memType.snesMemory),emu.readWord(0x42,emu.memType.snesMemory),s['cpu.ps'],emu.readWord(sp+1,emu.memType.snesMemory)+emu.read(sp+3,emu.memType.snesMemory)*65536));log:flush()
 end,emu.callbackType.exec,a)
end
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
local help=assert(io.open(out..'help_selection.tsv','w'))
help:write('frame\tfunction\tindex\tcursor\n')
for _,addr in ipairs({0x82B3C9,0x82B727,0x82B975}) do
 emu.addMemoryCallback(function(a)
  help:write(string.format('%d\t%06X\t%d\t%04X\n',frame,a,emu.readWord(0x42,emu.memType.snesMemory),emu.readWord(0x620,emu.memType.snesMemory)));help:flush()
 end,emu.callbackType.exec,addr)
end
