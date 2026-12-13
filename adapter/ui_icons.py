"""Two original 8px UI symbols, composed by the normal white/shadow renderer.

The shield denotes bodily resistance; the head with a spark denotes mental
resistance. Each is two glyph cells, with a 9px total advance. ASCII font
artwork and all native icon tiles remain untouched.
"""
ICON_BYTES = {
    '[icon:physical]': bytes.fromhex('13DF13E0'),
    '[icon:mental]': bytes.fromhex('13E113E2'),
    '[pad1]': bytes.fromhex('13E3'),
}
PATTERNS = [
 ['.######.', '##....##', '#..##..#', '#.####.#', '#..##..#', '.#....#.', '.##..##.', '..####..', '...##...'],
 ['..####..', '.##..##.', '.#.#..#.', '#.###.#.', '#..#..#.', '.#....##', '.#....#.', '.#..###.', '.####...'],
]

def glyphs():
    result = {27: dict(advance=1, rows=['00000000'] * 16)}
    for i, pattern in enumerate(PATTERNS):
        pixels = [['0'] * 16 for _ in range(16)]
        for y, row in enumerate(pattern, 4):
            for x, bit in enumerate(row):
                if bit == '#':
                    pixels[y + 1][x + 1] = '3'
        for y, row in enumerate(pattern, 4):
            for x, bit in enumerate(row):
                if bit == '#':
                    pixels[y][x] = '2'
        for half in range(2):
            result[28 + i * 2 + half] = dict(
                advance=8 if half == 0 else 1,
                rows=[''.join(row[half * 8:half * 8 + 8]) for row in pixels])
    return result
