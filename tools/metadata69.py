"""Measure only publisher-train MIDI files, never emit events or artist names."""
from collections import Counter
from csv import DictReader
from hashlib import sha256
from io import BytesIO,StringIO
from pathlib import Path
from typing import Iterator
from zipfile import ZipFile
import mido
from .groove69 import URL,CACHE
from .store59 import safe,publish,digest
from .warehouse59 import ROOT
from .registry60 import FLAGS

SHA="651cbc524ffb891be1a3e46d89dc82a1cecb09a57c748c7b45b844c4841dcc1e"


def measure(raw:bytes)->dict:
    file=mido.MidiFile(file=BytesIO(raw))
    ppq=file.ticks_per_beat
    if ppq<=0 or file.type==2:
        raise ValueError("unsupported MIDI")
    attacks=Counter()
    for track in file.tracks:
        tick=0
        for msg in track:
            tick+=msg.time
            if msg.type=="note_on" and msg.velocity>0:
                attacks[tick]+=1
    if not attacks:
        raise ValueError("missing notes")
    return dict(ppq=ppq,attacks=sum(attacks.values()),distinct_ticks=len(attacks),
                first=min(attacks),last=max(attacks),unit="ticks",instrument_inference=False)


def collect(archive:Path)->Iterator[dict]:
    data=safe(archive).read_bytes()
    if sha256(data).hexdigest()!=SHA:
        raise ValueError("unrecognized distribution")
    with ZipFile(BytesIO(data)) as z:
        index=list(DictReader(StringIO(z.read("groove/info.csv").decode())))
        if Counter(r["split"] for r in index)!={"train":897,"validation":124,"test":129}:
            raise ValueError("split changed")
        for r in index:
            if r["split"]!="train":
                continue
            raw=z.read("groove/"+r["midi_filename"])
            author=digest(["GMD",r["drummer"]])
            yield dict(id="gmd-"+digest(r["midi_filename"]),previous=None,payload=dict(
                url=URL,section="groove/info.csv",version=SHA,locator=sha256(raw).hexdigest(),
                author="Google LLC / Magenta · Gillick et al. 2019",checked="2026-12-23",
                terms="https://creativecommons.org/licenses/by/4.0/",rights_holder=None,
                publisher_split="train",group=author,session=digest([author,r["session"]]),
                meter=r["time_signature"],measurement=measure(raw),independent_review=False,
                transformation="SMF positive note-on counts and bounds, no raw performance",
                permissions=dict.fromkeys(FLAGS,None)))


if __name__=="__main__":
    result=publish(ROOT/"groove69","sources",collect(CACHE))
    print(result["total"],result["digest"])
