local perf=assert(io.open(out..'performance.tsv','w'))
perf:write('event\tframe\tclock\targ\tcursor\n')
local function log(name,arg)
 local s=emu.getState()
 perf:write(string.format('%s\t%d\t%d\t%06X\t%04X\n',name,frame,s.masterClock,arg or 0,emu.readWord(0x620,emu.memType.snesMemory)));perf:flush()
end
for _,a in ipairs({0x82DFF8,0x82E012,0x8090BF,0x82E44D,0x82B3C9,0x82B3EA,0x82B727,0x82B741,0x82B975,0x82A85F,0x82ACA7,0x82AABC,0x82DBBD,0x82E578,0x82F7AF}) do
 emu.addMemoryCallback(function(addr)
  if load_state and not loaded then return end
  log(string.format('%06X',addr),emu.readWord(0xA1,emu.memType.snesMemory)+emu.read(0xA3,emu.memType.snesMemory)*65536)
 end,emu.callbackType.exec,a)
end
local buttons={}
function probe_input(input,f)
 for k,v in pairs(input) do if v and not buttons[k] then log('input-'..k,0) end end
 buttons=input
end
emu.addEventCallback(function()
 if load_state and not loaded then return end
 if frame>=90 and frame<=3800 then
  local f=assert(io.open(out..string.format('frame-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
end,emu.eventType.endFrame)
local help=assert(io.open(out..'help_selection.tsv','w'))
help:write('frame\tfunction\tindex\tcursor\n')
for _,addr in ipairs({0x82B3C9,0x82B727,0x82B975}) do
 emu.addMemoryCallback(function(a)
  help:write(string.format('%d\t%06X\t%d\t%04X\n',frame,a,emu.readWord(0x42,emu.memType.snesMemory),emu.readWord(0x620,emu.memType.snesMemory)));help:flush()
 end,emu.callbackType.exec,addr)
end
