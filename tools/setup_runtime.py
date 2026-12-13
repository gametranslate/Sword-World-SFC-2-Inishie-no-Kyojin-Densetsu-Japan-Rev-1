"""Fetch pinned Windows build tools from their official GitHub releases."""
from pathlib import Path
import hashlib,io,json,urllib.request,zipfile
ROOT=Path(__file__).resolve().parents[1]
TOOLS={
 'asar':('https://github.com/RPGHacker/asar/releases/download/v1.91/asar191.zip','5d40f9cfa574360d8a3f382583556ba8757435274b35207977bf1cf20397b1e7','asar.exe'),
 'flips':('https://github.com/Sir-Walrus/Flips/releases/download/v198/flips-windows.zip','802bfb315dca08a2f765dd6864472ecbb2b482681045c573d5e4b657b8e5295d','flips.exe'),
}
def ensure():
    evidence={}
    for name,(url,expected,exe) in TOOLS.items():
        dest=ROOT/'tools/runtime'/name
        if not (dest/exe).exists():
            print('Downloading',url)
            req=urllib.request.Request(url,headers={'User-Agent':'SwordWorld2-localization-build'})
            with urllib.request.urlopen(req,timeout=60) as f:data=f.read()
            assert hashlib.sha256(data).hexdigest()==expected,'Tool archive hash mismatch: '+name
            dest.mkdir(parents=True,exist_ok=True)
            archive=zipfile.ZipFile(io.BytesIO(data))
            for item in archive.infolist():
                target=(dest/item.filename).resolve()
                assert target.is_relative_to(dest.resolve()),'Unsafe archive path'
            archive.extractall(dest)
            archive.close()
            assert (dest/exe).is_file()
        evidence[name]=dict(url=url,archive_sha256=expected,exe_sha256=hashlib.sha256((dest/exe).read_bytes()).hexdigest())
    return evidence
if __name__=='__main__':print(json.dumps(ensure(),indent=2))
