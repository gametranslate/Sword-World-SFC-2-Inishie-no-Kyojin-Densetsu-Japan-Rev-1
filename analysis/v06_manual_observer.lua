local ready_since=nil
local ready_round=0
local die_samples=0
emu.addMemoryCallback(function() ready_since=frame;ready_round=ready_round+1 end,emu.callbackType.exec,0xFE9C40)
emu.addMemoryCallback(function()
 die_samples=die_samples+1
 local f=assert(io.open(out..'dice-position.tsv','a'))
 f:write(string.format('%d\t%d\t%04X\n',frame,emu.readWord(0x1E6C,emu.memType.snesMemory),emu.readWord(0x1E68,emu.memType.snesMemory)));f:close()
end,emu.callbackType.exec,0xC0DC00)
emu.addEventCallback(function()
 if ready_since and frame-ready_since>=5 and frame-ready_since<95 then
  assert(emu.readWord(0x061A,emu.memType.snesMemory)==1,'Ready cursor disabled')
  assert(emu.readWord(0x0620,emu.memType.snesMemory)==0x061C,'Ready cursor not at Create')
  local f=assert(io.open(out..string.format('ready-%d-%03d.png',ready_round,frame-ready_since),'wb'));f:write(emu.takeScreenshot());f:close()
 end
end,emu.eventType.endFrame)
