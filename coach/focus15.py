"""Local evidence cards for the selected role and goal. No recording is classified."""
from typing import Any


def compare_midi(left:dict,right:dict) -> list[dict]:
    if any(left[k]!=right[k] for k in ("ppq","meter","tempo")):
        raise ValueError("Khác PPQ, nhịp hoặc bản đồ tempo.")
    def key(x:dict)->tuple:
        return tuple(x[k] for k in ("track","channel","pitch","bar","beat"))
    a,b=left["notes"],right["notes"]
    if len(a)!=len(b) or any(key(x)!=key(y) for x,y in zip(a,b)):
        raise ValueError("Không khớp thứ tự nốt, phách, kênh hoặc ô. Hãy xuất lại cùng đoạn.")
    rows=[]
    for i,(x,y) in enumerate(zip(a,b)):
        if abs(x["tick"]-y["tick"])>left["ppq"]/8:
            raise ValueError("Nốt đã đổi vùng lưới. Không thể đối chiếu từng đầu nốt.")
        if x["offset"]!=y["offset"]:
            change=abs(y["offset"])-abs(x["offset"])
            label="gần lưới hơn" if change<0 else "xa lưới hơn" if change>0 else "đổi phía"
            if x["offset"]*y["offset"]<0 and change:
                label+=", đổi phía"
            rows.append(dict(n=i,change=change,at=x["seconds"],text=(
                f'Ô {x["bar"]}, phách {x["beat"]}, nốt {x["pitch"]} · {x["offset"]:g} → {y["offset"]:g} tick, {label}')))
    return rows


def focus(data:dict[str,Any],style:str,role:str,goal:str) -> dict:
    if not data:
        return {"action":"Bạn muốn kiểm đầu nốt bằng MIDI hay nghe đoạn đã xuất bằng WAV?"}
    m=data.get("midi")
    changes=data.get("positions",[])
    pair=data.get("pair")
    traps=style in ("Trap","Trap Soul")
    vocal=style in ("R&B","Neo-Soul","Pop R&B")
    pop=style in ("Pop","V-Pop","Ballad")
    if m:
        a=max(m["notes"],key=lambda v:abs(v["offset"]))
        at=a["seconds"]
        note=m["notes"].index(a)
        measured=f'Ô {a["bar"]}, phách {a["beat"]} · đầu nốt lệch {a["offset"]:g} tick so với lưới 1/16.'
        if changes:
            # Stable ties select the earliest note. Time is always in reference A.
            primary=max(changes,key=lambda r:abs(r["change"]))
            at,note=primary["at"],primary["n"]
            measured=f'Mốc chính A {at:.4f} s · '+primary["text"]
            for sign in (-1,1,0):
                candidates=[r for r in changes if (r["change"]>0)-(r["change"]<0)==sign]
                if candidates and primary not in candidates:
                    row=max(candidates,key=lambda r:abs(r["change"]))
                    measured+=f'. Đối chiếu A {row["at"]:.4f} s · '+row["text"]
        elif data.get("midi_b"):
            measured+=" A và B không đổi độ lệch đầu nốt."
        if m["hook"]:
            measured+=f' Mốc hook do bạn chọn ở ô {m["hook"]["bar"]}.'
        limit="Lệch lưới có thể là độ nhún chủ ý. Không tự căn tất cả nốt."
        if m["contacts"] is None:
            limit+=" Chưa xác nhận kênh kick và bass."
        else:
            measured+=f' Có {len(m["contacts"])} điểm kick vào khi phím bass còn giữ ở A.'
        why="Có thể vị trí nhấn tạo cảm giác đi trước hoặc sau phách."
        action="Trong Piano roll trên bản sao, solo câu với click. Thử dịch riêng đầu nốt đã nêu rồi so cả ô."
    else:
        a=data["rows"][0]
        at=a["at"]
        measured=f'Đỉnh mẫu A {a["peak"]:.4f} ở {at:.4f} s. Khoảng yên dưới −60 dBFS RMS {a["quiet"]:.2f} s.'
        if a["rail"]:
            measured+=f' Có {a["rail"]} mẫu chạm trần, cần nghe lại.'
        if a["channels"]==2:
            measured+=f' RMS mono {a["mono"]:.4f} so với stereo {a["rms"]:.4f}.'
        limit="Một stem chưa cho thấy tương tác trong toàn bộ bài." if role=="stem" else "Không thể quy nguyên nhân cho từng nhạc cụ từ bản tổng."
        why="Có thể đỉnh ngắn làm bạn chú ý hơn cả câu."
        action="Trên bản sao, lặp vùng quanh đỉnh trong Playlist. So đoạn này với phần ngay trước nó ở cùng mức nghe."
        if pair:
            measured+=f' B trừ A {pair["delta"]:+.4f} dB RMS. Bù A {pair["trim"][0]:.3f}, B {pair["trim"][1]:.3f} dB.'
            if pair["same_shape"]:
                limit+=" Dạng sóng sau cân mức trùng trong sai số. Không có bằng chứng tiến bộ."
                why="Có thể mức phát làm lệch lựa chọn."
            elif pair["uncertain"]:
                limit+=" Mức quá thấp để phân biệt thay đổi nhỏ."
            else:
                measured+=" Chênh RMS tuyến tính hai nửa trước cân mức "+", ".join(f"{v:+.5f}" for v in pair["changes"])+"."
            action="Bật cân RMS, đổi A và B ở cùng vị trí rồi đảo thứ tự nghe."
    if goal=="timing":
        action="Đếm phách ở mốc đã đo. Bật click trên bản sao trong FL, nghe trước và sau mốc rồi tắt click."
    elif goal=="mono" or (not m and a["channels"]==2 and a["mono"]<a["rms"]*.4):
        action="Trên bản sao trong Mixer, thử nghe mono rồi trả lại stereo ở cùng mức. Câu chính còn rõ không?"
        why="Có thể hai kênh triệt tiêu một phần khi gộp. Cần kiểm từng lớp."
    elif goal=="space" or (goal=="auto" and vocal):
        action+=" Đánh dấu chỗ lấy hơi của giọng. Nếu có bè, thử tắt một bè ở chỗ ấy rồi hát qua."
    elif goal=="groove" or (goal=="auto" and traps):
        action+=" Nghe hi-hat với click. Khi đã xác định kênh, thử rút đuôi 808 trước một cú kick."
    elif goal=="hook" or (goal=="auto" and pop):
        action+=" Đánh dấu chỗ vào hook trước. Tắt một lớp cuối verse rồi so độ tương phản khi đã cân mức."
    if pair and (pair["same_shape"] or pair["uncertain"]):
        action="Bật cân RMS, nghe cùng mốc rồi đảo thứ tự A và B."
        if goal=="timing":
            action+=" Đếm cùng click để giữ mốc."
        if pair["same_shape"]:
            why="Có thể mức phát làm lệch lựa chọn. Nghe giống nhau sau cân mức là một kết quả hợp lệ."
            check="Che tên hai bản rồi thử lại. Nếu vẫn khác, kiểm tra mốc xuất và mức phát trước khi kết luận."
        else:
            why="Chênh lệch nhỏ có thể nằm trong nhiễu lượng tử. Chưa xác nhận được hai dạng sóng trùng nhau."
            check="Xuất lại cả hai bản ở mức đủ rõ, tránh chạm trần và đo cùng đoạn."
        return dict(at=at,measured=measured,limit=limit,hypothesis=why,action=action,check=check,
                    method="WAV · RMS toàn đoạn và sai số lượng tử")
    return dict(at=at,note=note if m else None,measured=measured,limit=limit,hypothesis=why,action=action,
                check="Đảo thứ tự nghe và thử trên ô khác. Nếu mất nhịp nhún hoặc câu chính kém rõ, quay về bản gốc.",
                method="MIDI · lưới 1/16 theo PPQ" if m else "WAV · biên độ tuyến tính và RMS toàn đoạn")


def drum_check(a:dict,b:dict) -> dict:
    """Only for the explicitly selected channel-10 exercise mapping."""
    changes={36:[],42:[],38:[]}
    fixed=True
    for left,right in zip(a["notes"],b["notes"],strict=True):
        fixed &= all(left[k]==right[k] for k in ("channel","pitch","tick","ticks","sustain"))
        diff=right["velocity"]-left["velocity"]
        if left["channel"]==10 and left["pitch"] in changes:
            changes[left["pitch"]].append(diff)
        elif diff:
            fixed=False
    if not all(changes.values()):
        return dict(ok=False,why="Thiếu nốt 36, 42 hoặc 38 trên kênh 10. Kiểm ánh xạ hoặc dùng cách tự nghe.")
    if not fixed or any(changes[38]):
        return dict(ok=False,why="So lại snare, thời điểm, độ dài và các nốt ngoài bài. Giữ nguyên cả độ nhún có chủ ý.")
    up,down=changes[36],changes[42]
    def spread(values:list[int]) -> str:
        low,high=min(values),max(values)
        return f"{low:+d}" if low==high else f"{low:+d} đến {high:+d}"
    stats=f"Chênh lực B trừ A · kick {spread(up)}, hi-hat {spread(down)}. Snare và vị trí không đổi."
    ok=min(up)>=0 and max(up)>0 and max(down)<=0 and min(down)<0
    return dict(ok=ok,why=stats+(" Nghe lại trong cả nhịp. MIDI chưa cho biết âm thanh." if ok else
                " Chỉ tăng lực ít nhất một kick và giảm lực ít nhất một hi-hat, rồi xuất B lại."))
