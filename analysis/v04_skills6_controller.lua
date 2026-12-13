-- Passive runtime assertion of padding emitted by the 65816 FE formatter.
local pending=nil
local samples=0;local errors=0;local centered=0;local right=0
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
 f:write(string.format('{"samples":%d,"errors":%d,"centered":%d,"right_aligned":%d}',samples,errors,centered,right));f:close()
 assert(actual==p.pad,'FE measured numeric padding disagrees with runtime cursor')
end,emu.callbackType.exec,0x82F92B)
