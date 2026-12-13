"""Controller-only sex/race matrix; exact-ROM states, no live SRAM."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
observer='''
local checks=assert(io.open(out..'creation.tsv','w'))
for _,addr in ipairs({0x87A1A9,0xC0DC00,0x87A269,0x87A2C0,0x87A32C,0x87A33A,0x879A48}) do
 emu.addMemoryCallback(function(a)
  if load_state and not loaded then return end
  local m=emu.memType.snesMemory
  checks:write(string.format('%d\\t%06X\\t%d\\t%d\\t%d\\t%d\\t%04X\\t%04X\\n',frame,a,emu.readWord(0x1E34,m),emu.readWord(0x1E36,m),emu.readWord(0x1E38,m),emu.readWord(0x1E6C,m),emu.readWord(0x1E68,m),emu.readWord(0x5C9,m)));checks:flush()
 end,emu.callbackType.exec,addr)
end
'''
for sex in range(2):
 for race in range(6):
  tag=f's{sex}r{race}'
  controller=text('analysis/v04_boot_controller.lua')
  controller=controller.replace("elseif phase=='gender' or phase=='race' then if t>=100 and t<=105 then input.a=true end",f"""elseif phase=='gender' then
   if {sex}==1 and t==60 then input.right=true elseif t>=150 and t<=155 then input.a=true end
  elseif phase=='race' then
   if t>=60 and t<60+{race}*130 and (t-60)%130==0 then input.down=true end
   if t>=150+{race}*130 and t<=155+{race}*130 then input.a=true end""")
  run('boot_'+tag,4400,dict(input=[],save_at=4200),controller+observer)
  run('dice_'+tag,2800,dict(input=[],load_state=f'analysis/{PREFIX}_boot_{tag}/checkpoint.mss',save_at=2500),text('analysis/creation_dice_checks.lua')+observer)
