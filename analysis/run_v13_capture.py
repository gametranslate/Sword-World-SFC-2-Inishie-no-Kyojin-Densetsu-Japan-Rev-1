exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
capture=r'''
emu.addEventCallback(function()
 if loaded and frame>=800 and frame<=950 and frame%5==0 then
  local f=assert(io.open(out..string.format('funds-%05d.png',frame),'wb'));f:write(emu.takeScreenshot());f:close()
 end
end,emu.eventType.endFrame)
'''
run('funds',1100,dict(load_state='analysis/v13d_recruitprompt/checkpoint.mss',input=[[300,311,1,'a'],[800,811,1,'a']]),capture+text('analysis/v13_observer.lua'))
