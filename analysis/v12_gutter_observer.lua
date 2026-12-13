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
