# Thí nghiệm ngoại tuyến sau kiểm định

Tách khỏi ứng viên và bộ kín. Chỉ kiểm 135 câu có nhãn tìm được của bộ mở do Codex soạn. Đây là thăm dò trên tập đã phân tích lỗi. Chưa kiểm câu phủ định, từ chối, câu cá nhân hoặc thiện cảm người học. Không suy ra cải thiện với bộ kín. Chạy thử độc lập trên Windows cho cùng hai chế độ, không bật trong ứng dụng.

Lưu đoạn Python dưới đây vào .local-grading/ablation70.py rồi chạy từ gốc sau phần cấu hình ở RUNBOOK. Lượt openResearch70 ban đầu báo sai cách truyền đường dẫn module. Lượt openAnalysis70 đã chạy đúng.

```powershell
$env:PYTHONPATH = (Resolve-Path .local-grading).Path
& $py -m tools.road40 7.0 openAnalysis70 probe ablation70
```

```python
"""Unshipped diagnostic on the 150 open authored queries only."""
from pathlib import Path
from time import perf_counter
import json,os,re
from coach import knowledge as kb
from coach.intent import fold
from tools.open67 import cases
from tools.load59 import rss

def clarify(query:str,kind:str)->str:
    text=fold(query)
    if re.search(r'\b(khong|dung|ngoai tru|thay vi|hay la)\b',text):
        return query
    if kind in ('roll','combined') and re.search(r'\barpeggiate\b',text):
        if re.search(r'\b(piano roll|fl studio|fl|tools)\b',text):
            return re.sub(r'\barpeggiate\b','Arpeggiator',query,flags=re.I)
    if kind in ('format','combined') and re.search(r'\.mid\b',query,re.I) and re.search(r'\b(gui|chia se|luu)\b',text):
        if not re.search(r'\b(nap|import|nhap|mo)\b',text):
            return query+' xuất MIDI'
    if kind in ('ir','combined') and re.search(r'\bconvolver\b',text) and re.search(r'\bfl\b',text):
        return re.sub(r'(?<!fruity )\bconvolver\b','Fruity Convolver',query,flags=re.I)
    return query

version=kb.build()
out={}
for daw in ('','FL Studio'):
    base=[]
    for kind in ('original','roll','format','ir','combined'):
        ranks=[]
        changes=0
        start=perf_counter()
        for sid,q in cases():
            if sid=='-':
                continue
            new=clarify(q,kind)
            changes+=int(q!=new)
            gen,hits=kb.search(new,daw=daw)
            assert gen==version
            ranks.append(next((k for k,row in enumerate(hits[:5],1) if row["id"]==sid),0))
        if not base:
            base=ranks
        stat=dict(changes=changes,n=len(ranks),hit1=ranks.count(1),hit3=sum(0<r<=3 for r in ranks),
                  mrr5=round(sum(1/r for r in ranks if r)/len(ranks),5),
                  lost=sum(a==1 and b!=1 for a,b in zip(base,ranks,strict=True)),seconds=round(perf_counter()-start,3),peak=rss())
        out[daw+' '+kind]=stat
        print(daw,kind,stat)
(Path(os.environ['DAW_RUN'])/'ablation.json').write_text(json.dumps(out))
```
