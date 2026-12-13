from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
for tag in sys.argv[1:]:
    p=R/'analysis'/tag/'frames.tsv'
    if not p.exists():continue
    rows=[s.split('\t') for s in p.read_text().splitlines() if s]
    print(tag)
    previous=None
    for row in rows:
        state=tuple(row[i] for i in [1,2,3,5]+([9] if len(row)>9 else []))
        if state!=previous:
            print(row[0],state)
            previous=state
