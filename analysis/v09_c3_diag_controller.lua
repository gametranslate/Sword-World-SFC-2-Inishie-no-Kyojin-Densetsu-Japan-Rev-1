local f=assert(io.open(out..'diag.tsv','w'))
for _,addr in ipairs({0x83E8F9,0x83E917,0x83E930,0x83E948,0x83E968,0x83E984,0x83E9A6,0xFEC020}) do
 emu.addMemoryCallback(function(a)
 if frame<1490 or frame>1520 then return end
 f:write(string.format('%d %06X',frame,a))
 for _,r in ipairs({0x20,0x22,0x26,0x38,0x3A,0x3C,0x3E,0x42,0x0638}) do f:write(string.format(' %02X=%04X',r,emu.readWord(r,emu.memType.snesMemory))) end
 f:write('\n');f:flush()
 end,emu.callbackType.exec,addr)
end
emu.addMemoryCallback(function(a,v)
 if frame<1490 or frame>1510 then return end
 local s=emu.getState();f:write(string.format('WRITE %d %04X=%02X PC=%02X:%04X\n',frame,a,v,s['cpu.k'],s['cpu.pc']));f:flush()
end,emu.callbackType.write,0x3C,0x3F)
