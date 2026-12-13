local perf=assert(io.open(out..'performance.tsv','w'))
perf:write('event\tframe\tclock\targ\tcursor\n')
local function log(name,arg)
 local s=emu.getState()
 perf:write(string.format('%s\t%d\t%d\t%06X\t%04X\n',name,frame,s.masterClock,arg or 0,emu.readWord(0x620,emu.memType.snesMemory)));perf:flush()
end
for _,a in ipairs({0x82DFF8,0x82E012,0x8090BF,0x82E44D,0x82B3C9,0x82B3EA,0x82B727,0x82B741,0x82B975,0x82A85F,0x82ACA7,0x82AAC1,0x82DBBD,0x82E578,0x82F7AF}) do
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

local settings=assert(io.open(out..'settings.tsv','w'))
settings:write('frame\tselection\ttable\tspeeds_mode\tcolor\tcursor\n')
emu.addEventCallback(function()
 if load_state and not loaded then return end
 settings:write(string.format('%d\t%d\t%04X\t%04X\t%04X\t%04X\n',frame,emu.readWord(0x42,emu.memType.snesMemory),emu.readWord(0x44,emu.memType.snesMemory),emu.readWord(0x1C11,emu.memType.snesMemory),emu.readWord(0x1C13,emu.memType.snesMemory),emu.readWord(0x620,emu.memType.snesMemory)))
 if frame%100==0 then settings:flush() end
 local capture=frame>=90 and frame<=130
 for _,event in ipairs(schedule) do if (event[4]=='a' or event[4]=='b') and frame>=event[1] and frame<=event[1]+40 then capture=true end end
 if capture then local f=assert(io.open(out..string.format('transition-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close() end
end,emu.eventType.endFrame)
