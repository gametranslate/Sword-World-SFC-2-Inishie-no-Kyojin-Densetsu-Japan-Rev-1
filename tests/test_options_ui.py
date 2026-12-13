"""Options geometry contracts and preservation of native settings semantics."""
from pathlib import Path
import csv,re,sys
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'tools'),str(R/'adapter')]
from dis65816 import a2o
from codec import encode,read_built
rom=(R/'build/SwordWorld2-English.sfc').read_bytes()
clean=next((R/'rom').glob('*.sfc')).read_bytes()
rows={r['id']:r['en'] for r in csv.DictReader((R/'data/master.tsv').open(encoding='utf8'),delimiter='\t')}
widths=(R/'adapter/assets/fe_widths.bin').read_bytes()
def at(a,n):return rom[a2o(a):a2o(a)+n]
def coords(id,start):
    x,y=start;large=True;result=[]
    for part in re.split(r'(\[[^]]+\])',rows[id]):
        if not part:continue
        if part.startswith('[c03:'):x,y=bytes.fromhex(part[5:-1]);x*=8
        elif part.startswith('[c0E:'):
            v=int.from_bytes(bytes.fromhex(part[5:-1]),'little')
            if v&1:large=bool(v&0x8000)
        elif part=='[n]':y+=2;x=start[0]
        elif part.startswith('[g'):assert not large;x+=8
        elif not part.startswith('['):
            assert large,('Small caption',id,part)
            if y<28:result.append((part,x,y,sum(widths[ord(c)] for c in part)))
            x+=sum(widths[ord(c)] for c in part)
    assert large
    assert read_built(encode(rows[id]),0)[0]==rows[id]
    return result
for id in ['U012B4A','U012D2C','U0128D2','U012F1D','U01301C']:
    rendered=coords(id,(24,10 if id in ('U012F1D','U01301C') else 2))
    assert all(24<=x and x+w<=168 and y+2<=27 for _,x,y,w in rendered),(id,rendered)
# Mode copies must start after the two-tile-high heading, not overwrite it.
for a in (0x82ABFD,0x82AC05,0x82AC0D):assert at(a,4)==bytes([3,7,10,2])
for base,ys in [(0x82AB2A,[2,5,10]),(0x82AD0C,[2,7,12]),(0x82A8A9,[2,9,12,15,18]),(0x82AEFA,[10,12,14,16]),(0x82AFF3,[10,12,14,16,18,20,22])]:
    cells=at(base+2,3*len(ys))
    assert [(cells[i+1],cells[i+2]) for i in range(0,len(cells),3)]==[(2,y) for y in ys],hex(base)
# Markers range over the same five-/ten-tile rails, all inside x1..21.
for base,y,maxvalue in [(0x7E4114,4,4),(0x7E4254,9,9),(0x7E4314,12,9),(0x7E43D4,15,9)]:
    for value in range(maxvalue+1):
        address=base+2*value
        assert ((address-0x7E4000)//64,(address%64)//2)==(y,10+value)
    assert bytes([0x9F])+base.to_bytes(3,'little') in at(0xFEC900,0x100)
for a,y in [(0x82AE01,4),(0x82AE12,9),(0x82AE27,14)]:
    assert at(a,3)==(0x7E4000+y*64+20).to_bytes(3,'little')
for a in (0x82A975,0x82A9A3,0x82A9BA,0x82A9DB,0x82A9F8,0x82AC23,0x82AC3A,0x82AC57,0x82AC7A):
    # Each range ends before the next routine and includes setting masks,
    # bounds and the update. No change to key repeat, value or sound logic.
    ends={0x82A975:0x82A9A3,0x82A9A3:0x82A9BA,0x82A9BA:0x82A9DB,0x82A9DB:0x82A9F8,0x82A9F8:0x82AA1F,0x82AC23:0x82AC3A,0x82AC3A:0x82AC57,0x82AC57:0x82AC7A,0x82AC7A:0x82ACA7}
    assert at(a,ends[a]-a)==clean[a2o(a):a2o(ends[a])]
assert at(0x8090BF,4)==bytes.fromhex('2200c8fe')
for a in (0x82B2E3,0x82B683,0x82B875,0x82AEB1,0x82AFDF):assert at(a,4)==bytes.fromhex('2280c8fe')
assert '[c09:002011022001]' in rows['U012F1D'] # no stale offscreen guide tiles
assert '[c09:002011042001]' in rows['U012D2C'] # both optional Speed notes own all copied cells
assert '[c00:000302120601000000]' in rows['U012F1D']
assert len(rows['G01315D'].split('[n]'))==3
assert at(0x8289BC,4)==bytes.fromhex('2200cafe')
assert at(0xFECA00,9)==bytes.fromhex('8f11717e8f21717e6b')
assert at(0x82E457,5)==bytes.fromhex('5c40cafeea')
# The second glyph bank must be transferred before the original tilemap DMA,
# and its dirty flag consumed so the native tail does not upload it twice.
upload=at(0xFECA40,0xC0)
assert bytes.fromhex('a900788f162100') in upload
assert bytes.fromhex('2278e582c220a900801cc605') in upload
assert bytes.fromhex('8be220a98248ab5c5ce482') in upload
print('PASS: full FE Options captions, cursor/rail/frame bounds, non-overlapping mode copy, native setting ranges and controls preserved')
