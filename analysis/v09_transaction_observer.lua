-- Passive proof of native equip/unequip commits, plus current slot values.
local commits=assert(io.open(out..'equipment_commits.tsv','w'))
commits:write('frame\tactor\tslot\tvalue\n')
emu.addMemoryCallback(function()
 local s=emu.getState();local slot=s['cpu.y']
 if slot>=0x1A and slot<=0x26 then
  commits:write(string.format('%d\t%04X\t%02X\t%04X\n',frame,emu.readWord(0xCC,emu.memType.snesMemory),slot,s['cpu.a']));commits:flush()
 end
end,emu.callbackType.exec,0x82C841)
local inventory=assert(io.open(out..'equipment_state.tsv','w'))
inventory:write('frame\tselected\tpage\trows\theader\titem_y\tcursor_x\titems\n')
emu.addEventCallback(function()
 if frame%100==0 then
  local function w(a)return emu.readWord(a,emu.memType.snesMemory)end
  local values={};for i=0,39 do values[#values+1]=string.format('%04X',w(0x1B95+i*2))end
  inventory:write(string.format('%d\t%04X\t%d\t%d\t%d\t%d\t%d\t%s\n',frame,w(0x702036),w(0x3A),w(0x3C),w(0x702034),w(0x63C),w(0x63A),table.concat(values,',')));inventory:flush()
 end
end,emu.eventType.endFrame)
