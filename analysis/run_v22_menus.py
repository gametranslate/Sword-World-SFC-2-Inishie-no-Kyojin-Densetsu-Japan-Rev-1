"""Exercise the field menu via controller input in isolated Mesen sessions."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("tag")
parser.add_argument("rom", type=Path)
parser.add_argument("route", choices=["solo", "party","new"])
args = parser.parse_args()
tag = args.tag
rom = ROOT / "build" / f"SW2-{tag}.sfc"
save = ROOT / "tools/runtime/Saves" / (rom.stem + ".srm")
assert not rom.exists() and not save.exists(), "Use a fresh test tag"
shutil.copyfile(args.rom, rom)
if args.route == "new":
    controller = (ROOT / "analysis/v22_new.lua").read_text("utf8")
    inputs = []
else:
    fixture = ("analysis/creation_v03_user_report/user-save.srm"
               if args.route == "solo" else "analysis/v18_baseline/live.srm")
    shutil.copyfile(ROOT / fixture, save)
    controller = (ROOT / "analysis/v11f_field_controller.lua").read_text("utf8")
    inputs = [(2300,"x"),(2500,"b"),(2800,"x"),(3000,"a"),(3400,"b"),
              (3750,"b"),(4100,"x"),(4300,"right"),(4450,"down"),(4650,"a"),
              (4950,"down"),(5150,"a"),(5550,"b"),(5850,"b"),(6150,"b"),
              (6500,"x"),(6750,"x"),(7050,"b")]
    if args.route == "party":
        inputs = [(2300,"x"),(2500,"b"),(2800,"x"),(3000,"a"),(3400,"b"),
                  (3750,"b"),(4100,"x"),(4300,"right"),(4450,"down"),(4650,"a"),
                  (4950,"down"),(5150,"a"),(5500,"a"),(5750,"down"),(5950,"a"),
                  (6250,"b"),(6500,"b"),(6750,"b")]
observer = (ROOT / "analysis/v22_observer.lua").read_text("utf8")
instrument = ROOT / "analysis" / (tag + "_controller.lua")
instrument.write_text(controller + "\n" + observer, "utf8")
spec = {"input":[[f,f+4,1,b] for f,b in inputs], "instrument":str(instrument)}
schedule = ROOT / "analysis" / (tag + "_schedule.json")
schedule.write_text(json.dumps(spec), "utf8")
frames = 11000 if args.route == "new" else 7300
subprocess.run([sys.executable,"-X","utf8","tools/probe.py",tag,str(frames),rom,schedule],cwd=ROOT,check=True)
