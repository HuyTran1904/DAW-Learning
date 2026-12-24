# Giả thuyết sau kiểm định

Thử riêng ngoài ứng dụng trên hai tập mở. Chỉ đo xếp hạng, chưa đánh giá chất lượng trả lời hay mức độ phù hợp với DAW khác. Chưa được dùng để điều chỉnh phiên bản đã khóa. Không dùng làm căn cứ cho phép đo lại bộ kín.

Đặt mã sau vào .local-grading/experiment80.py. Chạy từ gốc theo cấu hình RUNBOOK.

```powershell
$env:PYTHONPATH=(Resolve-Path .local-grading).Path
& $py -m tools.road40 8.0 research80 probe experiment80
```

```python
"""Research only. Test directional MIDI and terminal question particles on open controls."""
from coach import knowledge as kb
from coach.intent import fold
from tools.open73 import cases
from tools.open67 import cases as older
import re


def variant(q:str)->str:
    text=fold(q)
    if re.search(r"\b(?:dung|khong muon|khong dung|bo qua|ableton|logic pro|reaper|cubase)\b",text):
        return q
    if (re.search(r"\bfl\b",text) and re.search(r"\bco\b.*\bconvolver\b.*\bkhong\?$",text)
            and text.count("khong")==1):
        return re.sub(r"(?<!fruity )\bconvolver\b","Fruity Convolver",q,flags=re.I)
    if (re.search(r"\b(?:luu|xuat)\b.+\bmidi\b.+\bthay vi\b",text)
            and not re.search(r"\b(?:nhap|khong|import|wav|mp3)\b",text)):
        return re.split(r"\bthay vì\b",q,flags=re.I)[0]+" · xuất MIDI trong FL Studio"
    return q


for q in ("Đừng lưu nốt thành MIDI thay vì bản tiếng", "FL không dùng Convolver để nạp IR", "Lưu WAV thay vì MIDI", "Nhập .mid trong FL"):
    assert variant(q)==q
kb.build()
for name,bank in [("67",older),("73",cases)]:
    for daw in ["","FL Studio"]:
        changes=0
        ranks=[]
        lost=0
        for sid,q in bank():
            if sid=="-":
                assert variant(q)==q
                continue
            before=kb.search(q,daw=daw)[1]
            found=before
            if q!=variant(q):
                changes+=1
                found=kb.search(variant(q),daw=daw)[1]
                lost+=int(bool(before) and before[0]["id"]==sid and (not found or found[0]["id"]!=sid))
            ranks.append(next((i for i,r in enumerate(found[:5],1) if r["id"]==sid),0))
        print(name,daw or "general",len(ranks),changes,lost,ranks.count(1),sum(0<r<=3 for r in ranks),round(sum(1/r for r in ranks if r)/len(ranks),5))
```
