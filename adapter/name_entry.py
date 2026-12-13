"""Latin name grid, retaining the native five-character save schema."""
import sys,unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from recon import R
import lean
from extract_messages import TABLE

GRID_ID='U03A6A1'
DISPLAY_ID='U03A4CF'
CHARS='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,-!?\'"():;+*/=@#$%&_|'

ALIASES={'-':'−','"':'”',"'":'’'}
GRID_X = dict(zip((2,4,6,8,10,13,15,17,19,21), (2,5,8,11,14,16,19,22,25,27)))

def grid_x(x):
    return GRID_X.get(x,x)
def source_char(c):
    return ALIASES.get(c,'\u3000' if c==' ' else chr(ord(c)+0xfee0))

def normalize_char(c):
    reverse={v:k for k,v in ALIASES.items()}
    return reverse.get(c,unicodedata.normalize('NFKC',c))

def extended_table():
    table=list(TABLE);patch=[];cursor=1023
    for c in CHARS:
        wide=source_char(c)
        if wide in table:continue
        assert cursor<1120 and table[cursor]=='\u3000'
        raw=wide.encode('shift_jis')
        assert len(raw)==2
        table[cursor]=wide;patch.append((cursor,raw));cursor+=1
    return table,patch

def texts():
    # The 12x11 navigation table stores flags/x/y for each selectable cell.
    cells=R[0x3a8b3:0x3a8b3+132*3]
    indices=[i for i in range(132) if cells[i*3]==15 and i!=117]
    assert len(CHARS)==len(indices),(len(CHARS),len(indices))
    lookup=['  ']*132
    display='[c03:0302]Enter a name (5 letters):[c01:01][c02]'
    for i,ch in zip(indices,CHARS):
        lookup[i]=ch+' '
        x,y=cells[i*3+1:i*3+3]
        display+=f'[c03:{grid_x(x)+1:02X}{y:02X}]'+ch
    display+=f'[c03:{grid_x(19)+1:02X}17]END[c00:011602080203002000][c01:01][c02][c01:01][c02]'
    return {DISPLAY_ID:display,GRID_ID:''.join(lookup)}

def encode_grid(text):
    assert len(text)==264,'Name lookup must keep 132 four-byte cells'
    result=bytearray()
    for c in text:
        assert 32<=ord(c)<=126,c
        # Original input code reads two SJIS words and drops the second if it
        # is a fullwidth space. Never change its indexing or save field size.
        wide=source_char(c)
        try:result.extend(wide.encode('shift_jis'))
        except UnicodeEncodeError:
            # CP932 has additional fullwidth forms; all selected keys must be
            # representable in the original glyph-to-SJIS table.
            raise ValueError('Unsupported name key '+repr(c))
    # The following $0C belongs to the navigation table (width=12). It only
    # resembles a text terminator to the generic probe and must not be replaced.
    return bytes(result)

if __name__=='__main__':
    values=texts()
    encode_grid(values[GRID_ID])
    rows=lean.read_tsv(ROOT/'analysis/prototype.tsv')
    rows.extend({'id':k,'en':v} for k,v in values.items())
    lean.write_tsv(ROOT/'analysis/name_entry_prototype.tsv',rows,['id','en'])
    print('Name grid generated:',len(CHARS),'keys; save limit remains five characters')
