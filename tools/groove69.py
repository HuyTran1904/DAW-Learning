"""Cache only the official Magenta Groove MIDI archive in local quarantine."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
from urllib.robotparser import RobotFileParser
from time import sleep
from io import BytesIO
from zipfile import ZipFile
from .store59 import safe

URL="https://storage.googleapis.com/magentadata/datasets/groove/groove-v1.0.0-midionly.zip"
CACHE=Path(".corpus6/groove-v1.0.0-midionly.zip")


def fetch() -> None:
    path=safe(CACHE)
    if not path.exists():
        policy=RobotFileParser("https://storage.googleapis.com/robots.txt")
        policy.read()
        if not policy.can_fetch("*",URL):
            raise PermissionError("robots")
        sleep(max(2,policy.crawl_delay("*") or 0))
        with urlopen(URL,timeout=45) as resp:
            if resp.url!=URL:
                raise PermissionError("redirect")
            raw=resp.read(32*1024**2)
        if len(raw)>=32*1024**2:
            raise ValueError("oversized")
        with ZipFile(BytesIO(raw)) as z:
            if sum(f.file_size for f in z.infolist())>128*1024**2 or z.testzip():
                raise ValueError("invalid zip")
        with path.open("xb") as f:
            f.write(raw)
    with ZipFile(path) as z:
        print(sha256(path.read_bytes()).hexdigest(),sum(k.endswith(".mid") for k in z.namelist()))


if __name__=="__main__":
    fetch()
