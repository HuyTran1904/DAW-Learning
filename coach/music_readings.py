"""Descriptive checks on the submitted lanes and notes. No genre-dependent scores."""
from dataclasses import dataclass
from statistics import median
from math import isclose
from itertools import pairwise

from .studio_review import Hit, CHORDS, PITCHES


@dataclass(frozen=True)
class Finding:
    title: str
    evidence: str
    limit: str
    check: str


def rhythm_readings(hits: list[Hit]) -> list[Finding]:
    if len(hits)<2:
        return []
    ordered=sorted(hits,key=lambda r:r.goal)
    off=[r for r in ordered if r.beat%1]
    velocities=[r.velocity for r in ordered]
    gaps=[(b.time-a.time,a.time) for a,b in pairwise(sorted(hits,key=lambda r:r.time))]
    short,start=min(gaps)
    longest=max(gaps)[0]
    return [Finding("Vị trí giữa phách",
            f"{len(off)}/{len(ordered)} mốc nằm giữa các phách theo lưới đã chọn.",
            "Vị trí giữa phách chưa đủ để kết luận đảo phách hoặc đánh sai.",
            "Đếm phách đều. Nghe nốt xen giữa, thử tắt click rồi gõ lại phần nhấn."),
        Finding("Lực nhấn MIDI",
            f"Velocity từ {min(velocities)} đến {max(velocities)}, trung vị {median(velocities):g}.",
            "Cách nhạc cụ chuyển lực nhấn thành âm sắc hoặc mức âm có thể khác nhau.",
            "Giữ nguyên thời điểm, thử giảm lực xen kẽ trên bản sao và so với bản đầu."),
        Finding("Khoảng cách đầu nốt",
            f"Hai đầu nốt gần nhất cách {1000*short:.1f} ms từ {start:.3f} s. Khoảng cách lớn nhất {1000*longest:.1f} ms.",
            "Mốc gần có thể là nốt dồn có chủ ý. Khoảng cách lớn chưa cho biết có im lặng vì tiếng còn ngân.",
            "Nghe chậm cặp gần nhất rồi trở lại đúng tempo. So phần đuôi với tiếng kế tiếp.")]


def melodic_readings(notes: list[tuple[float,float,int]]) -> list[Finding]:
    if len(notes)<2:
        return []
    pitches=[p for _,_,p in notes]
    intervals=[b-a for a,b in pairwise(pitches)]
    step=max(range(len(intervals)),key=lambda i:abs(intervals[i]))
    gap=max(range(len(intervals)),key=lambda i:notes[i+1][0]-notes[i][1])
    pause=notes[gap+1][0]-notes[gap][1]
    results=[Finding("Âm vực và bước nhảy của mẫu MIDI",
        f"MIDI {min(pitches)}–{max(pitches)}. Bước rộng nhất {intervals[step]:+d} bán cung tại {notes[step+1][0]:.3f} s.",
        "Đây là đường nốt của mẫu. Chưa đo được cách hát luyến hay ý định của người viết.",
        "Hát hai nốt ở mốc đó, sau đó đàn riêng nốt đích để kiểm tra.")]
    if pause>=.25:
        results.append(Finding("Điểm ngắt của mẫu MIDI",
            f"Khoảng nghỉ dài nhất từ {notes[gap][1]:.3f} đến {notes[gap+1][0]:.3f} s ({pause:.3f} s).",
            "Khoảng trống giữa các nốt chưa xác định chỗ lấy hơi hoặc ranh giới câu.",
            "Hát liền hai vế rồi thử lấy hơi ở mốc nghỉ. Cách nào giữ được ý nhạc?"))
    # Two consecutive signed intervals and relative onset spacing, with no shared notes.
    seen: dict[tuple[int,int],list[tuple[int,float]]]={}
    for i,pattern in enumerate(pairwise(intervals)):
        if pattern==(0,0):
            continue
        a,b,c=(notes[i+j][0] for j in range(3))
        if not a<b<c:
            continue
        ratio=(b-a)/(c-a)
        for earlier,part in seen.get(pattern,[]):
            if earlier+3<=i and isclose(ratio,part,abs_tol=.035):
                shift=pitches[i]-pitches[earlier]
                results.append(Finding("Dấu hiệu lặp mô-típ trong mẫu MIDI",
                    f"Nhóm ba nốt tại {notes[earlier][0]:.3f} và {a:.3f} s có bước {pattern[0]:+d}, {pattern[1]:+d} bán cung. Nhóm sau dịch {shift:+d} bán cung.",
                    "So hai quãng và vị trí tương đối nốt giữa, dung sai 3,5 điểm %. Trùng hình ngắn chưa chứng minh đây là hook.",
                    "Vỗ hai nhóm theo tỉ lệ thời gian rồi hát về cùng nốt đầu. Đổi riêng nốt cuối và nghe lại."))
                return results
        seen.setdefault(pattern,[]).append((i,ratio))
    return results


# Triads from the parallel major and natural minor. Roman names imply a tonic supplied by the learner.
SCALES={
    "major":{(0,""):"I",(2,"m"):"ii",(4,"m"):"iii",(5,""):"IV",(7,""):"V",(9,"m"):"vi",(11,"dim"):"vii°"},
    "minor":{(0,"m"):"i",(2,"dim"):"ii°",(3,""):"III",(5,"m"):"iv",(7,"m"):"v",(8,""):"VI",(10,""):"VII"},
}
SEVENTHS={"major":{(0,"maj7"):"Imaj7",(2,"m7"):"ii7",(4,"m7"):"iii7",(5,"maj7"):"IVmaj7",
                   (7,"7"):"V7",(9,"m7"):"vi7",(11,"m7b5"):"viiø7"},
          "minor":{(0,"m7"):"i7",(2,"m7b5"):"iiø7",(3,"maj7"):"IIImaj7",(5,"m7"):"iv7",
                   (7,"m7"):"v7",(8,"maj7"):"VImaj7",(10,"7"):"VII7"}}


def degree(notes:tuple[int,...],key:str) -> str:
    if not key:
        return ""
    tonic,mode=key.split()
    classes={p%12 for p in notes}
    options=[(root,CHORDS[shape]) for root in classes
             if (shape:=tuple(sorted((p-root)%12 for p in classes))) in CHORDS]
    if len(options)!=1:
        return ""
    root,quality=options[0]
    step=(root-PITCHES.index(tonic))%12
    match=(step,quality)
    name=SCALES[mode].get(match) or SEVENTHS[mode].get(match)
    if name:
        return " · bậc "+name
    if mode=="minor" and step==7 and quality in ("","7"):
        return " · V"+quality+" có âm dẫn"
    parallel="minor" if mode=="major" else "major"
    borrowed=SCALES[parallel].get(match) or SEVENTHS[parallel].get(match)
    if borrowed:
        accidental="♭" if mode=="major" and step in (3,8,10) else ""
        return f" · có thể mượn {accidental}{borrowed} từ giọng cùng chủ"
    return ""


def harmony_readings(events:list[tuple[float,tuple[int,...]]]) -> list[Finding]:
    groups=[(t,c) for t,c in events if len(set(n%12 for n in c))>=3]
    if len(groups)<2:
        return []
    changes=[(a,b) for a,b in pairwise(groups) if {p%12 for p in a[1]}!={p%12 for p in b[1]}]
    if not changes:
        return []
    starts=[groups[0][0],*(b[0] for _,b in changes)]
    gaps=[b-a for a,b in pairwise(starts)]
    bass=[min(b[1])-min(a[1]) for a,b in changes]
    line=" → ".join(str(n) for n in bass[:8])
    return [Finding("Nhịp đổi tập nốt",
            f"{len(changes)} lần đổi giữa các mốc có ít nhất ba lớp cao độ. Khoảng cách trung vị giữa các lần khởi đầu tập mới {median(gaps):.2f} s.",
            "Mốc vào nốt không nhất thiết là đổi hợp âm. Nốt rải, nốt lướt và pedal có thể làm tăng số lần đổi.",
            "Đặt marker theo các mốc, ngân nốt bass và nghe xem hòa âm thực sự đổi khi nào."),
        Finding("Đường bè thấp",
            f"Bước của nốt thấp nhất ở {min(8,len(bass))} lần đổi đầu, theo bán cung · {line}.",
            "Tính trên tổng các kênh. Nốt thấp nhất có thể thuộc bè đệm, không nhất thiết là âm gốc.",
            "Trong Piano Roll, nghe riêng đường thấp rồi thêm bè cao. Thử giữ nốt chung khi đổi hợp âm.")]
