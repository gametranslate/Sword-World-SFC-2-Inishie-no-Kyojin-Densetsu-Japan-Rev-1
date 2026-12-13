local phase='boot'
local since=0
local function enter(s) if s~=phase then since=frame;phase=s;emu.log(frame..' '..s) end end
emu.addMemoryCallback(function() enter('main') end,emu.callbackType.exec,0x8294EC)
emu.addMemoryCallback(function() enter('slot') end,emu.callbackType.exec,0x829620)
emu.addMemoryCallback(function() enter('field') end,emu.callbackType.exec,0x829656)
emu.addEventCallback(function()
 local input={}
 if phase=='boot' and frame%120==0 then input.start=true
 elseif (phase=='main' or phase=='slot') and frame-since>=150 and frame-since<=165 then input.a=true end
 emu.setInput(input,0)
end,emu.eventType.inputPolled)
