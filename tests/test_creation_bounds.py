"""Check real FE ink/advances against the two-digit record HUD budget."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
widths = (ROOT/'adapter/assets/fe_widths.bin').read_bytes()
bitmap = (ROOT/'adapter/assets/fe_white_shadow.bin').read_bytes()

def extent(text):
    pen = right = 0
    for c in text:
        rows = bitmap[ord(c)*32:(ord(c)+1)*32]
        for b in rows:
            for x in range(8):
                if b & (128 >> x):
                    right = max(right, pen+x+1)
        pen += 2 if c == ' ' else widths[ord(c)]
    return pen, right

worst = max(extent(f'HP{hp} MP{mp}')[0] for hp in range(100) for mp in range(100))
assert worst == 55 and worst <= 7*8
assert all(extent(f'HP{hp} MP{mp}')[1] <= 56 for hp in range(100) for mp in range(100))
assert max(widths[32:127])*5 <= 56
assert sum(widths[ord(c)] for c in 'Hello') == 19
print('PASS: all 10,000 two-digit HP/MP pairs and five-character names fit full-size FE HUD')
