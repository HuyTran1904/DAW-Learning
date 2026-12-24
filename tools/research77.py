"""Non-training, publisher-train-only research. No raw events, no imports or approvals."""
from collections import Counter
from csv import DictReader
from hashlib import sha256
from io import BytesIO,StringIO
from pathlib import Path
import os
from statistics import median
from zipfile import ZipFile
import mido
from .metadata69 import CACHE,SHA
from .store59 import data,digest,safe


def scan()->dict:
    blob=safe(CACHE).read_bytes()
    if sha256(blob).hexdigest()!=SHA:
        raise ValueError("distribution changed")
    ppqs=Counter()
    channels=Counter()
    maps=Counter()
    files=set()
    players=set()
    sessions=set()
    briefs=[]
    used=set()
    with ZipFile(BytesIO(blob)) as z:
        table=list(DictReader(StringIO(z.read("groove/info.csv").decode())))
        if Counter(r["split"] for r in table)!={"train":897,"validation":124,"test":129}:
            raise ValueError("unexpected publisher splits")
        for r in table:
            if r["split"]!="train":
                continue
            raw=z.read("groove/"+r["midi_filename"])
            key=sha256(raw).hexdigest()
            files.add(key)
            player=digest(["GMD",r["drummer"]])
            players.add(player)
            sessions.add(digest([player,r["session"]]))
            song=mido.MidiFile(file=BytesIO(raw))
            ppq=song.ticks_per_beat
            ppqs[ppq]+=1
            tempo=set()
            hits=[]
            used_channels=set()
            for track in song.tracks:
                t=0
                for m in track:
                    t+=m.time
                    if m.type=="set_tempo":
                        tempo.add(m.tempo)
                    if m.type=="note_on" and m.velocity:
                        used_channels.add(m.channel+1)
                        if m.note==42 and 4*ppq<=t<12*ppq:
                            hits.append(t)
            channels[str(sorted(used_channels))]+=1
            maps[str(len(tempo))]+=1
            if (r["time_signature"]!="4-4" and r["time_signature"]!="4/4" or len(tempo)!=1
                    or len(hits)<8 or player in used or len(briefs)>=3):
                continue
            used.add(player)
            # Positive = after the nearest eighth. This is an analysis reference only.
            offsets=[(x-round(x*2/ppq)*ppq/2)*next(iter(tempo))/ppq/1000 for x in hits]
            briefs.append(dict(asset=key,ppq=ppq,microseconds_per_beat=next(iter(tempo)),n=len(hits),
                median_ms=round(median(offsets),3),max_abs_ms=round(max(map(abs,offsets)),3),
                question="Trong ô 2 và 3, trung vị độ lệch nốt 42 nằm trước hay sau móc đơn gần nhất?",
                test="Đọc onset dương từ 4 PPQ tới trước 12 PPQ. Trừ mốc móc đơn gần nhất, hòa thì lấy chỉ số chẵn. Đổi sang ms theo tempo rồi tìm trung vị.",
                limit="Đây là mốc phân tích. Chia ba hay chủ ý đặt sau phách cũng có thể tạo chênh lệch.",
                counterexample="Trung vị sát 0 vẫn có thể có cặp sớm và trễ bù nhau.",
                action="Trong Piano roll, giữ bản gốc rồi thử căn riêng một nốt trên bản sao. Nghe lại cùng ô.",
                stage="unsigned_research_only"))
    return dict(publisher="Google LLC / Magenta · Gillick et al. 2019",source="https://magenta.tensorflow.org/datasets/groove",
                terms="https://creativecommons.org/licenses/by/4.0/",distribution=SHA,publisher_split="train",
                rows=sum(ppqs.values()),unique_files=len(files),players=len(players),sessions=len(sessions),
                ppq=dict(ppqs),channels=channels,distinct_tempos=maps,briefs=briefs,exportable=0)


if __name__=="__main__":
    result=scan()
    (Path(os.environ["DAW_RUN"])/"research.json").write_bytes(data(result))
    print({k:v for k,v in result.items() if k not in ("briefs","distribution")},len(result["briefs"]))
