from pathlib import Path
exec(Path('analysis/video_v23_work/run_qa.py').read_text().split("panel=run(")[0])
s = native.replace('local values={99,100,144,255}', 'local values={{99,100},{100,99},{244,244},{0,255}}').replace('p+0x10,value,m','p+0x10,value[1],m').replace('p+0x11,value,m','p+0x11,value[2],m')
run('mixed',s,{'input':buttons([(2300,'x')])},2475,fixture)

