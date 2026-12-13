"""Enter the two-column Help menu with Right, then prove all 16 attributes."""
exec((__import__('pathlib').Path(__file__).with_name('run_v09_ui.py')).read_text().split("user='analysis/")[0])
source=text('analysis/run_v10_complete.py')
source=source[source.index('def events(xs):'):source.index("observer=text('analysis/v09_observer.lua')")]
source=source.replace('analysis/v10b_field',f'analysis/{PREFIX}_field')
source=source.replace("'stats':(2,", "'attributes':(2,")
old="seq=base+[(1850+120*i,'down') for i in range(category)]+[(2250,'a')]"
new="seq=base+([(1850,'right')] if name=='attributes' else [(1850+120*i,'down') for i in range(category)])+[(2250,'a')]"
assert old in source
exec(source.replace(old,new))
# Lua callback errors do not necessarily appear in the emulator log. Check
# the emitted navigation proof rather than equating process completion to PASS.
p=R/f'analysis/{PREFIX}_attributes/navigation.tsv'
indices={int(line.split('\t')[1]) for line in p.read_text().splitlines()[1:]}
assert indices==set(range(16)),indices
print('PASS: all 16 Attributes reached through native controller navigation')
