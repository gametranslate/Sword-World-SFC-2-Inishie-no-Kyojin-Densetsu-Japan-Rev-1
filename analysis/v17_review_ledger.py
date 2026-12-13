"""Record only image selections the agent has actually visually inspected."""
from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1]
dest=R/'reports/v17_reviewed_images.json'
ledger=json.loads(dest.read_text('utf8')) if dest.exists() else {}
for tag in sys.argv[1:]:
 paths=json.loads((R/f'analysis/{tag}_review_selection.json').read_text('utf8'))
 ledger.setdefault(tag,{})
 for rel in paths:ledger[tag][rel]=hashlib.sha256((R/rel).read_bytes()).hexdigest()
dest.write_text(json.dumps(ledger,indent=2),'utf8')
print(sum(map(len,ledger.values())),'observed images recorded; historical candidates remain separate')
