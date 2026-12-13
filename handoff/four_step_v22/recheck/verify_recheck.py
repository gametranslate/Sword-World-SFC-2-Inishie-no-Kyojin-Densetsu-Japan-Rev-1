"""Verify archived evidence against a release.py rebuild. Pass the scratch project path."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = HERE.parent
READING = OLD.parent / "full_read_v22"
sys.path.insert(0, str(ROOT / "tools"))
import lean


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def archive_count(path, manifest):
    with ZipFile(path) as archive:
        entries = json.loads(archive.read(manifest))
        assert len(archive.namelist()) == len(entries) + 1
        for name, entry in entries.items():
            data = archive.read(name)
            if isinstance(entry, dict):
                assert len(data) == entry["bytes"], name
                entry = entry["sha256"]
            assert hashlib.sha256(data).hexdigest() == entry, name
        return len(entries)


def artifacts(work):
    identity = load(OLD / "identity_checks.json")
    files = {
        "SwordWorld2-English.sfc": identity["sha256_root_rom"],
        "SwordWorld2-English-v0.22-field-menu-humanQA.bps": identity["sha256_bps_root_and_rebuild"],
    }
    for name, digest in files.items():
        assert sha(ROOT / name) == sha(work / "build" / name) == digest
    package = ROOT / "handoff/SwordWorld2-English-v0.22-field-menu-humanQA.zip"
    assert sha(package) == identity["sha256_qa_zip"]
    manifest = load(OLD / "SHA256.json")
    for name, digest in manifest.items():
        assert sha(OLD / name) == digest, name
    checks = load(work / "build/binary_validation.json")["checks"]
    assert checks == identity["checks_build"]
    return dict(sha256=files, zip_sha256=sha(package), release_checks=checks,
                old_manifest_entries=len(manifest),
                qa_zip_members_checked=archive_count(package, "SHA256SUMS.json"),
                old_runtime_members_checked=archive_count(OLD / "runtime_evidence.zip", "sha256.json"))


def editorial(work):
    identity = load(READING / "identity.json")
    cfg = lean.load_cfg(ROOT)
    clean = (ROOT / cfg["clean_rom"]).read_bytes()
    assert clean == (work / cfg["clean_rom"]).read_bytes()
    assert hashlib.sha1(clean).hexdigest() == identity["clean_sha1"]
    for name, expected in {**identity["dependencies"], "data/master.tsv": identity["master_sha256"],
                           "data/records.json": identity["records_sha256"]}.items():
        assert sha(ROOT / name) == sha(work / name) == expected, name
    master = lean.load_master(ROOT)
    records = {row["id"]: row for row in master}
    inventory = [json.loads(line) for line in (READING / "inventory.jsonl").read_text("utf-8").splitlines()]
    assert len(inventory) == len(records) == len(master) == 5881
    expected_items = []
    for row in inventory:
        ctx = row["context"]
        current = master[ctx["order"]]
        assert row["id"] == current["id"] and row["dependencies"] == identity["dependencies"]
        assert (row["source"], row["target"]) == (current["jp"], current["en"])
        assert all(ctx[k] == current[k] for k in ("scene", "speaker", "kind", "note"))
        assert hashlib.sha256(clean[ctx["source_offset"]:ctx["end"]]).hexdigest() == ctx["source_bytes_sha256"]
        raw = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        expected_items.append({"id": row["id"], "sha256": hashlib.sha256(raw).hexdigest()})
    assert {r["id"] for r in expected_items} == records.keys()
    receipts = []
    for n in range(1, 5):
        packets = [json.loads(line) for line in (READING / f"pass{n}.jsonl").read_text("utf-8").splitlines()]
        assert all(p["pass_id"] == f"p{n}" and p["method"] == "direct-reading" and
                   p["read_complete"] is True for p in packets)
        assert [i for p in packets for i in p["items"]] == expected_items
        receipts.append(len(packets))
    readback = {r["id"]: r["text"] for r in lean.read_tsv(work / "build/readback.tsv")}
    assert records.keys() == readback.keys()
    assert all(readback[k] == (r["jp"] if r["en"] == "=" else r["en"]) for k, r in records.items())
    with (READING / "findings.tsv").open(encoding="utf-8", newline="") as handle:
        old = list(csv.DictReader(handle, delimiter="\t"))
    delta = lean.read_tsv(HERE / "editorial_delta.tsv")
    proposals = old + delta
    assert len({p["id"] for p in proposals}) == len(proposals) == 57
    for p in proposals:
        current = records[p["id"]]
        assert p["jp"] == current["jp"] and p["en_old"] == current["en"] == readback[p["id"]]
        assert p["status"] == "PROPOSED"
    text = lean.Text(cfg, ROOT)
    widths = {}
    for p in delta:
        before = text.layout.variants(p["en_old"])
        after = text.layout.variants(p["en_proposed"])
        assert len(before) == len(after)
        for a, b in zip(before, after):
            assert text.tok.findall(a.replace("[n]", "")) == text.tok.findall(b.replace("[n]", ""))
        widths[p["id"]] = [max(text.width(line) for line in v.split("[n]")) for v in after]
        assert max(widths[p["id"]]) <= text.limit("dialogue")["max_line"]
    return dict(master_sha256=identity["master_sha256"], receipt_counts=receipts, ids_per_pass=len(records),
                categories=identity["counts"], readback_rows=len(readback), old_proposed=len(old),
                new_proposed=len(delta), new_max_px_by_voice=widths)


def currency_positions(im, sample_x, sample_width):
    def strip(x, y):
        return im.crop((x, y, x + sample_width, y + 16)).tobytes()
    word = strip(sample_x, 144)
    positions = []
    for y in (144, 160, 176):
        matches = [x for x in range(130, 241 - sample_width) if strip(x, y) == word]
        assert len(matches) == 1, matches
        positions.extend(matches)
    return positions


def mp_bounds(im):
    ink = (214, 214, 214)
    result = {}
    # HP and MP received the same value. Use fully visible HP digits as a glyph reference.
    for value, y, hp_left, hp_right, mp_left in (
        (99, 32, 195, 206, 226), (100, 64, 198, 216, 239),
        (144, 96, 196, 216, 237), (255, 128, 198, 216, 239),
    ):
        shift = mp_left - hp_left
        white = {(x, j) for x in range(hp_left, hp_right + 1) for j in range(y, y + 16)
                 if im.getpixel((x, j)) == ink}
        assert max(x for x, _ in white) == hp_right
        predicted = {(x + shift, j) for x, j in white}
        visible = {(x, j) for x in range(mp_left, min(256, hp_right + shift + 1))
                   for j in range(y, y + 16) if im.getpixel((x, j)) == ink}
        assert visible == {(x, j) for x, j in predicted if x < 256}
        result[value] = dict(last_expected_ink_x=hp_right + shift, last_visible_ink_x=max(x for x, _ in visible),
                             clipped_columns=len({x for x, _ in predicted if x >= 256}))
    return result


def runtime(work):
    images = {}
    result = {}
    save = Path("analysis/v18_baseline/live.srm")
    assert sha(work / save) == sha(ROOT / save) == load(ROOT / save.parent / "protected.json")["live.srm"]["sha256"]
    for label, source in (("jp", "a90412a32828fdf02968bf7b1f2efd57453ef031"),
                          ("v21", "ec2979713a93adf817500e9081d3c2e4347c0ed8"),
                          ("v22", "8645332a4992c8ae1c908e5895c8396822a8c739")):
        name = "recheck_" + label
        path = HERE / name
        run = load(path / "run.json")
        metrics = load(path / "metrics.json")
        scratch = work / "analysis" / name
        assert hashlib.sha1((work / "build" / (name + ".sfc")).read_bytes()).hexdigest() == run["sha1"] == source
        assert run["lua_sha256"] == sha(scratch / "probe.lua")
        for f in path.iterdir():
            original = work / "analysis" / (name + "_instrument.lua") if f.name == "instrument.lua" else scratch / f.name
            assert sha(original) == sha(f), f
        assert run["exit_code"] == 0 and run["frames_requested"] == metrics["frames"] == 4400
        log = (path / "log.txt").read_text(errors="replace")
        assert not re.search(r"stack traceback|lua.{0,20}error|script.{0,20}(failed|error)", log, re.I)
        phases = dict(line.split("\t")[::-1] for line in (path / "controller_phases.tsv").read_text().splitlines())
        assert list(phases) == ["main", "slot", "field"]
        draw = 3004 if label == "jp" else 3005
        audit = (path / "audit.tsv").read_text().splitlines()
        expected = [f"2400\thp_mp_slot_{i}\t{v:02X}{v:02X}" for i,v in enumerate((99,100,144,255), 1)]
        assert audit == expected + ["3001\tchoice_fixture", f"{draw}\tdraw_msg\t9097DE", "4200\tchoice_return\t1"]
        readers = (path / "reader_calls.tsv").read_text().splitlines()
        assert any(line.startswith(f"{draw}\t9097DE\t") for line in readers)
        images[label] = {f: Image.open(path / (f + ".png")).convert("RGB") for f in ("02400", "03500", "04000")}
        is_jp = label == "jp"
        pos = [currency_positions(images[label][f], 201 if is_jp else 168, 33 if is_jp else 23)
               for f in ("03500", "04000")]
        assert pos[0] == pos[1] == ([201, 201, 201] if is_jp else [168, 169, 160])
        result[label] = dict(rom_sha1=source, exit_code=0, frames=4400, phases=phases, draw_frame=draw,
                             message_source="9097DE", choice_return=1, currency_ink_x=pos[0])
        if not is_jp:
            assert metrics["initialized"] and metrics["overflow"] == 0
            result[label].update(mp_bounds=mp_bounds(images[label]["02400"]), compact_tiles=metrics["max_compact_tiles"])
    differences = {}
    for frame, panel in (("02400", (176, 8, 256, 152)), ("03500", (8, 120, 248, 216)),
                         ("04000", (8, 120, 248, 216))):
        diff = ImageChops.difference(images["v21"][frame], images["v22"][frame])
        assert diff.crop(panel).getbbox() is None, frame
        differences[frame] = {"matching_panel": panel, "full_frame_difference_bounds": diff.getbbox()}
    result["v21_v22_image_comparison"] = differences
    return result


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    print(json.dumps(dict(artifacts=artifacts(work), editorial=editorial(work), runtime=runtime(work)),
                     ensure_ascii=False, indent=2))
