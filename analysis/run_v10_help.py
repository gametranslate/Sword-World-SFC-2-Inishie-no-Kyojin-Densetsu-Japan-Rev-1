"""Natural Help navigation on exact-build private checkpoints."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
def events(xs):return [[f//2,f//2+5,1,b] for f,b in xs]
state=f'analysis/{PREFIX}_field/checkpoint.mss'
if not (R/state).exists():state='analysis/v10b_field/checkpoint.mss'
base=[(100,'x'),(300,'right'),(450,'down'),(650,'a')]+[(900+130*i,'down') for i in range(4)]+[(1600,'a')]
observer=text('analysis/v10_help_observer.lua')
for name,category in [('race',0),('skills',1),('stats',2)]:
 seq=base+[(1850+120*i,'down') for i in range(category)]+[(2250,'a')]
 if name=='stats':
  seq += [(2550+200*i,'down') for i in range(7)]+[(3950,'right')]+[(4150+200*i,'up') for i in range(7)]+[(5700,'b'),(6000,'b'),(6250,'b')]
  frames=6500
 elif name=='race':
  seq += [(2550+230*i,'down') for i in range(5)]+[(3900,'b'),(4150,'b'),(4400,'b')];frames=4600
 else:
  seq += [(2550+200*i,'down') for i in range(4)]+[(3400,'right')]+[(3650+200*i,'up') for i in range(4)]+[(4500+200*i,'down') for i in range(4)]+[(5450,'down'),(5700,'up'),(5900,'right'),(6150,'up'),(6400,'down'),(6700,'b'),(7000,'b'),(7300,'b'),(7600,'b')];frames=7800
 run(name,frames//2,dict(load_state=state,input=events(seq)),observer)
