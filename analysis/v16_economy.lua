local economy=assert(io.open(out..'economy.tsv','w'))
local last_economy=''
emu.addEventCallback(function()
 if load_state and not loaded then return end
 local function r(a) return emu.readWord(a,emu.memType.snesMemory) end
 local values={tostring(r(0x07A1)+65536*emu.read(0x07A3,emu.memType.snesMemory))}
 for a=0x1B95,0x1BE3,2 do values[#values+1]=string.format('%04X',r(a)) end
 for a=0x066F,0x0705,0x32 do values[#values+1]=string.format('%04X',r(a)) end
 local line=table.concat(values,'\t')
 if line~=last_economy then economy:write(tostring(frame)..'\t'..line..'\n');economy:flush();last_economy=line end
end,emu.eventType.endFrame)
