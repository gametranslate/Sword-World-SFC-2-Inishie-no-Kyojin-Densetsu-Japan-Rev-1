"""Check the captured gameplay, including every frame of the menu exit."""
from itertools import groupby
from pathlib import Path
import hashlib
import json
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "analysis"
OLD = ANALYSIS / "v22base_solo"
SOLO = ANALYSIS / "v22a_solo"
PARTY = ANALYSIS / "v22a_party"
NEW = ANALYSIS / "v22b_new"
release = json.loads((ROOT / "build/binary_validation.json").read_text())


def load(path):
    return json.loads(path.read_text("utf8"))


def screenshot(path):
    with Image.open(path) as source:
        return source.convert("RGB")


def exit_transitions(folder, first, last, prefix="close"):
    def panel(frame):
        image = screenshot(folder / f"{prefix}-{frame:05}.png")
        return image.crop((12, 9, 167, 65)).tobytes()
    opened, closed = panel(first), panel(last)
    def distance(a, b):
        return sum(x != y for x, y in zip(a, b))
    separation = distance(opened, closed)
    assert separation > len(opened) // 2
    def classify(frame):
        crop = panel(frame)
        a, b = distance(crop, opened), distance(crop, closed)
        assert min(a, b) < separation // 6, (folder.name, frame, a, b)
        return "menu" if a < b else "map"
    return [(next(frames), state) for state, frames in
            groupby(range(first, last + 1), classify)]


def check_solo(folder, intervals, visible):
    # No debug writes. The first party slot is occupied, the second is free,
    # and the inventory's first native word is zero throughout both notices.
    rows = {int(r[0]): r for r in (line.split() for line in
            (folder / "menu.tsv").read_text().splitlines())}
    readers = (folder / "reader_calls.tsv").read_text().splitlines()
    for (first, last), reader in zip(intervals, ["83944D", "82DE47"]):
        assert any(first - 100 <= int(r.split()[0]) <= first and r.split()[1] == reader
                   for r in readers)
        for frame in range(first, last + 1):
            row = rows[frame]
            assert int(row[5], 16) & 0x8000 and int(row[6], 16) == int(row[7], 16) == 0
            assert row[3] == ("0001" if visible else "0000")
            assert row[12] == ("0" if visible else "255") and row[13] == "false"


def main():
    old_intervals = [(3030,3399),(5190,5549)]
    check_solo(OLD, old_intervals, False)
    check_solo(SOLO, old_intervals, True)
    phases = dict(reversed(line.split()) for line in (NEW / "phases.tsv").read_text().splitlines())
    assert {"name","rolled","results","beginSlot","field"} <= phases.keys()
    entry = int(phases["field"])
    check_solo(NEW, [(entry+2190,entry+2549),(entry+4290,entry+4649)], True)
    transitions = {}
    exit_frames = []
    for folder in [OLD, SOLO, PARTY, NEW]:
        runs = [(2496,2570,"close")] if folder != NEW else [(entry+1596,entry+1650,"fresh-close")]
        if folder in [OLD, SOLO]:
            runs.append((3748,3790,"close"))
        for first,last,prefix in runs:
            sequence = exit_transitions(folder,first,last,prefix)
            expected = ["menu","map","menu","map"] if folder == OLD else ["menu","map"]
            assert [state for _,state in sequence] == expected, sequence
            transitions[f"{folder.name}/{first}-{last}"] = sequence
            exit_frames.extend((folder / f"{prefix}-{f:05}.png").relative_to(ROOT).as_posix()
                               for f in range(first, last + 1))
    assert "82DE0C" in (PARTY / "reader_calls.tsv").read_text()
    assert all(addr not in (PARTY / "menu_calls.tsv").read_text() for addr in ["83941B","82DDE3"])
    evidence = ["analysis/run_v22_menus.py","analysis/v22_new.lua","analysis/v22_observer.lua",
                "analysis/v11f_field_controller.lua","analysis/verify_v22_menus.py"]
    runs = []
    for folder in [OLD,SOLO,PARTY,NEW]:
        meta = load(folder / "run.json")
        expected = "ec2979713a93adf817500e9081d3c2e4347c0ed8" if folder == OLD else release["output"]["sha1"]
        assert meta["sha1"] == expected and meta["exit_code"] == 0 and meta["checkpoint_input"] is None
        metrics = load(folder / "metrics.json")
        assert metrics["initialized"] and metrics["overflow"] == 0 and metrics["frames"] == meta["frames_requested"]
        runs.append(dict(tag=folder.name, sha1=meta["sha1"], metrics=metrics))
        for filename in ["run.json","metrics.json","menu.tsv","menu_calls.tsv","reader_calls.tsv"]:
            evidence.append((folder / filename).relative_to(ROOT).as_posix())
    evidence.append("analysis/v22b_new/phases.tsv")
    # Keep all frames used by the classifier so the ZIP can be checked offline.
    evidence.extend(exit_frames)
    def record(folder, names):
        for name in names:
            assert (folder/name).is_file()
            evidence.append((folder/name).relative_to(ROOT).as_posix())
    for folder in [OLD,SOLO]:
        record(folder,["03200.png","05300.png"])
    record(PARTY,["03200.png","05300.png","06100.png"])
    record(NEW,[f"{(entry+t)//100*100:05}.png" for t in [1500,2400,2750,4500,4800,5500]])
    summary = dict(release_sha1=release["output"]["sha1"],emulator="Mesen 2.2.1",
                   field_entry=entry, exit_transitions=transitions,runs=runs,
                   evidence_files=evidence,
                   screenshots_sha256={p:hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
                      for p in evidence if p.endswith(".png")})
    (ROOT / "reports/runtime_validation.json").write_text(json.dumps(summary,indent=2),"utf8")
    print(json.dumps(transitions))

if __name__ == "__main__":
    main()
