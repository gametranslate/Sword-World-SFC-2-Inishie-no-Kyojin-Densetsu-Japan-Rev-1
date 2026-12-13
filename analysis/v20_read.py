from pathlib import Path
import re,sys
for num in sys.argv[2:]:
    print(f'=== PASS {sys.argv[1]} CHUNK {num} ===')
    for line in Path(f'audit/v20/pass{sys.argv[1]}/{int(num):02}.txt').read_text('utf8').splitlines():
        if re.fullmatch(r'[MGUD][0-9A-F]{3,6}(?:_[0-9A-F]{3})? \S+ \S+',line):
            print(line.split()[0],end=' ')
        else: print(line)
