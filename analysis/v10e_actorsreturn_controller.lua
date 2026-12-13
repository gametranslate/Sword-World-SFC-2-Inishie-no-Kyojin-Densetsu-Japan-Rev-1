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
