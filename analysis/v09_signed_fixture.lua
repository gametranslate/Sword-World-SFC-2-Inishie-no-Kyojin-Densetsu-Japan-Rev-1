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
