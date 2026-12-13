local help=assert(io.open(out..'help_selection.tsv','w'))
help:write('frame\tfunction\tindex\tcursor\n')
for _,addr in ipairs({0x82B3C9,0x82B727,0x82B975}) do
 emu.addMemoryCallback(function(a)
  help:write(string.format('%d\t%06X\t%d\t%04X\n',frame,a,emu.readWord(0x42,emu.memType.snesMemory),emu.readWord(0x620,emu.memType.snesMemory)));help:flush()
 end,emu.callbackType.exec,addr)
end
