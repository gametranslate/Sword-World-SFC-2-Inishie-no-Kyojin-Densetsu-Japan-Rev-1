-- Synthetic number edge cases, test WRAM only. Native formatter unchanged.
local function signed_stats()
 emu.write(0x1EF0,244,emu.memType.snesMemory) -- -12
 emu.write(0x1EF1,123,emu.memType.snesMemory)
 emu.write(0x1EF2,11,emu.memType.snesMemory)
 emu.write(0x1EF3,34,emu.memType.snesMemory)
 emu.write(0x1EF4,247,emu.memType.snesMemory) -- -9
 emu.write(0x1EF5,99,emu.memType.snesMemory)
end
emu.addMemoryCallback(signed_stats,emu.callbackType.exec,0x83DFD5)
emu.addMemoryCallback(signed_stats,emu.callbackType.exec,0xFEB800)
-- Read-only capture of rendered cursor phases and native rectangles.
local rectlog=assert(io.open(out..'rectangles.tsv','w'))
local cursors=assert(io.open(out..'cursor_state.tsv','w'))
cursors:write('frame\tactor_index\tactor_ptr\tcursor\tactor_cursor\tpage\n')
for _,a in ipairs({0x808D28,0x82E9FB,0x82EA3B}) do
 emu.addMemoryCallback(function(addr)
  if load_state and not loaded then return end
  local function r(x)return emu.readWord(x,emu.memType.snesMemory)end
  rectlog:write(string.format('%d\t%06X\t%d\t%d\t%d\t%d\t%04X\t%04X\n',frame,addr,r(0x20),r(0x22),r(0x24),r(0x26),r(0x28),r(0x2A)));rectlog:flush()
 end,emu.callbackType.exec,a)
end
emu.addEventCallback(function()
 if load_state and not loaded then return end
 if frame%100==0 then
  local function r(a)return emu.readWord(a,emu.memType.snesMemory)end
  cursors:write(string.format('%d\t%d\t%04X\t%04X\t%04X\t%d\n',frame,r(0xA4D),r(0xCC),r(0x620),r(0x62C),r(0xA4F)));cursors:flush()
 end
 if (frame>=200 and frame<264) or (frame>=1100 and frame<1164) then
  local f=assert(io.open(out..string.format('blink-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
end,emu.eventType.endFrame)
-- Passive runtime assertion of padding emitted by the 65816 FE formatter.
local pending=nil
local samples=0;local errors=0;local centered=0;local right=0
local source_reads=0
local source_value=nil
emu.addMemoryCallback(function()
 local ptr=emu.readWord(0xA1,emu.memType.snesMemory)+emu.read(0xA3,emu.memType.snesMemory)*65536
 local count=emu.read(ptr+3,emu.memType.snesMemory)
 assert(count>=1 and count<=4,'Number control exceeds native scratch buffer')
 local address=emu.readWord(ptr,emu.memType.snesMemory)+emu.read(ptr+2,emu.memType.snesMemory)*65536
 local fmt=emu.read(ptr+4,emu.memType.snesMemory)
 local value=0
 for i=0,count-1 do value=value+emu.read(address+i,emu.memType.snesMemory)*256^i end
 if (fmt&128)~=0 and value>=256^count/2 then value=value-256^count end
 source_value=value
 source_reads=source_reads+1
end,emu.callbackType.exec,0x82F8AC)
local indices={}
emu.addMemoryCallback(function()
 assert(emu.readWord(0x44,emu.memType.snesMemory)==0xB6FA,'Skill cursor table pointer corrupted')
 local idx=emu.readWord(0x42,emu.memType.snesMemory);indices[idx]=true
 local items={};for i=0,8 do if indices[i] then items[#items+1]=tostring(i) end end
 local f=assert(io.open(out..'skill_cursor_checks.json','w'));f:write('{"observed_indices":['..table.concat(items,',')..']}');f:close()
end,emu.callbackType.exec,0x879B7C)
local widths={[48]=7,[49]=7,[50]=7,[51]=7,[52]=8,[53]=7,[54]=7,[55]=7,[56]=7,[57]=7}
local nf=assert(io.open(out..'numeric_samples.tsv','w'))
nf:write('frame\tformat\tdigits\twidth\texpected_padding\tactual_padding\n')
local function pixel_cursor()
 return ((emu.readWord(0x05C2,emu.memType.snesMemory)%64)//2)*8+(emu.readWord(0x702000,emu.memType.snesMemory)%8)
end
emu.addMemoryCallback(function()
 pending=nil
 local ptr=emu.readWord(0xA1,emu.memType.snesMemory)+emu.read(0xA3,emu.memType.snesMemory)*65536
 local fmt=emu.read(ptr,emu.memType.snesMemory)
 if (fmt&0x60)~=0x20 then return end
 local x=emu.getState()['cpu.x'];local w=0;local digits={}
 for i=0,10 do
  local d=emu.read(0x05D7+x+i,emu.memType.snesMemory)
  if d==15 then break end
  d=d+15;assert(widths[d],'Unexpected digit encoding')
  w=w+widths[d];digits[#digits+1]=string.char(d)
 end
 if (fmt&128)~=0 then
  local sp=emu.getState()['cpu.sp']
  -- JML reaches this hook without pushing a return address.
  local neg=(emu.read(sp+1,emu.memType.snesMemory)&1)~=0
  assert(neg==(source_value<0),'Native sign flag disagrees with original source value')
  w=w+(neg and 4 or 6)
  table.insert(digits,1,neg and '-' or '+')
 end
 assert(tonumber(table.concat(digits))==source_value,'Rendered digits disagree with original source value')
 local pad=math.max(0,(fmt&15)*8-w)
 if (fmt&16)~=0 then pad=pad//2;centered=centered+1 else right=right+1 end
 pending={fmt=fmt,start=pixel_cursor(),pad=pad,width=w,digits=table.concat(digits)}
end,emu.callbackType.exec,0xFE9500)
emu.addMemoryCallback(function()
 if not pending then return end
 local p=pending;pending=nil;local actual=pixel_cursor()-p.start
 samples=samples+1;if actual~=p.pad then errors=errors+1 end
 nf:write(string.format('%d\t%02X\t%s\t%d\t%d\t%d\n',frame,p.fmt,p.digits,p.width,p.pad,actual));nf:flush()
 local f=assert(io.open(out..'numeric_checks.json','w'))
 f:write(string.format('{"samples":%d,"errors":%d,"centered":%d,"right_aligned":%d,"source_reads":%d}',samples,errors,centered,right,source_reads));f:close()
 assert(actual==p.pad,'FE measured numeric padding disagrees with runtime cursor')
end,emu.callbackType.exec,0x82F92B)
-- Independent logical right-edge checks at the native numeric formatter.
local source=0
local checked=0
local edges=assert(io.open(out..'status_edges.tsv','w'))
edges:write('frame\tsource\tformat\tstart\twidth\tedge\n')
emu.addMemoryCallback(function()
 local p=emu.readWord(0xA1,emu.memType.snesMemory)+65536*emu.read(0xA3,emu.memType.snesMemory)
 source=emu.readWord(p,emu.memType.snesMemory)+65536*emu.read(p+2,emu.memType.snesMemory)
end,emu.callbackType.exec,0x82F8AC)
emu.addMemoryCallback(function()
 local r=function(a)return emu.readWord(a,emu.memType.snesMemory)end
 local p=r(0xA1)+65536*emu.read(0xA3,emu.memType.snesMemory)
 if p<0xFEB800 or p>=0xFEBB00 then return end
 local fmt=emu.read(p,emu.memType.snesMemory)
 local x=emu.getState()['cpu.x'];local w=0
 for i=0,10 do
  local d=emu.read(0x5D7+x+i,emu.memType.snesMemory)
  if d==15 then break end
  w=w+emu.read(0xC09000+d+15,emu.memType.snesMemory)
 end
 if (fmt&128)~=0 then
  local neg=(emu.read(emu.getState()['cpu.sp']+1,emu.memType.snesMemory)&1)~=0
  w=w+(neg and 4 or 6)
 end
 local start=((r(0x5C2)%64)//2)*8+r(0x702000)%8
 local edge=start+math.max(w,(fmt&15)*8)
 local expected=84
 if p>=0xFEB900 then expected=(source>=0x1EE1 and source<=0x1EE6) and 144 or 157 end
 assert(edge==expected,'Status number column misaligned')
 checked=checked+1
 edges:write(string.format('%d\t%06X\t%02X\t%d\t%d\t%d\n',frame,source,fmt,start,w,edge));edges:flush()
end,emu.callbackType.exec,0xFE9500)
