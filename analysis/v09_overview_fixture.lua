-- Test-only render stress: all seven equipment slots, long names. This
-- deliberately bypasses normal slot compatibility and never saves the party.
emu.addEventCallback(function()
 if frame==50 then
  -- $066F is the field actor, not the persistent equipment record. Resolve
  -- its character ID through the same $89DB88 directory as native $82C81D.
  local id=emu.readWord(0x0671,emu.memType.snesMemory)
  local record=emu.readWord(0x89DB88+(id-100)*2,emu.memType.snesMemory)
  assert(record<0x2000,'Fixture expected character data in low WRAM')
  for i,item in ipairs({0x0A27,0x0A05,0x0A34,0x0A3D,0x8053,0x8056,0x804A}) do
   emu.writeWord(record+0x1A+(i-1)*2,item,emu.memType.snesMemory)
  end
 end
end,emu.eventType.endFrame)
