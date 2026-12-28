"""Local, bounded source inspection. No inference about intent or song identity."""
from collections import defaultdict, deque
from hashlib import sha256
from io import BytesIO
from math import log10
from typing import Any

import mido
import numpy as np
from scipy.signal import correlate

from .audio import MAX_AUDIO_BYTES, Report, analyze, inspect_audio
from .studio_review import compatible


def revision(raw: bytes) -> str:
    return sha256(raw).hexdigest()


def read_wave(raw: bytes, ext: str) -> Report:
    if ext.lower() != "wav" or len(raw) > MAX_AUDIO_BYTES:
        raise ValueError("Chọn WAV tối đa 32 MiB.")
    info = inspect_audio(raw)
    if info.container not in {"WAV", "WAVEX"} or not .5 <= info.seconds <= 30:
        raise ValueError("Xuất đoạn WAV dài 0,5–30 giây.")
    result = analyze(raw)
    if result.rms < 1e-8:
        raise ValueError("Đoạn quá yên để so. Kiểm tra vùng xuất.")
    return result


def rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(x*x)))


def describe(r: Report) -> dict[str, Any]:
    x = r.samples
    width = round(r.rate / 20)
    blocks = x[:len(x)//width*width].reshape(-1, width*x.shape[1])
    levels = np.sqrt(np.mean(blocks**2, axis=1))
    quiet = levels < .001
    edges = np.flatnonzero(np.diff(np.r_[False, quiet, False]))
    gaps = (edges.reshape(-1, 2)*width/r.rate).tolist()
    active = levels[~quiet]
    spread = 20*log10(max(active)/min(active)) if active.size else None
    # Interpolate a local Welch maximum. Do not report this as pitch.
    i = int(r.power.argmax())
    k = float(i)
    if 0 < i < len(r.power)-1:
        l, c, h = np.log(r.power[i-1:i+2]+1e-300)
        if 2*c > l+h:
            k += float((h-l)/(2*(2*c-l-h)))
    return dict(rate=r.rate, channels=x.shape[1], length=len(x)/r.rate, peak=r.peak,
                at=r.peak_location[0]/r.rate, rail=r.rail_hits, rms=r.rms,
                mono=rms(x.mean(axis=1)), bands=r.bands, hz=k*float(r.frequencies[1]),
                quiet=float(quiet.sum())*width/r.rate, gaps=gaps, spread=spread,
                halves=[rms(v) for v in np.array_split(x, 2)])


def listen(raw: bytes, ext: str) -> dict[str, Any]:
    return describe(read_wave(raw, ext))


def aligned_pair(a: Report, b: Report) -> bool:
    x, y = a.samples, b.samples
    if a.rate != b.rate or not compatible(x, y):
        return False
    for left, right in zip(np.array_split(x, 4), np.array_split(y, 4), strict=True):
        for u, v in zip(left.T, right.T, strict=True):
            if max(rms(u), rms(v)) < 1e-6:
                continue
            if min(rms(u), rms(v)) < 1e-8:
                return False
            # Inspect signed correlation around zero on the loudest short window.
            pos = max(0, min(int(np.argmax(abs(u)))-8192, len(u)-16384))
            corr = correlate(u[pos:pos+16384], v[pos:pos+16384], mode="full", method="fft")
            mid = len(corr)//2
            best = corr[max(0,mid-a.rate//20):mid+a.rate//20+1].max()
            if corr[mid] <= 0 or corr[mid] < .99999*best:
                return False
    return True


def inspect_pair(left: bytes, right: bytes, expected: str, confirmed: bool) -> tuple[list[Report], dict[str, Any]]:
    if not confirmed or revision(left) != expected or left == right:
        raise ValueError("Kiểm lại phiên bản A và chọn bản sửa khác cùng đoạn.")
    a, b = read_wave(left, "wav"), read_wave(right, "wav")
    if not aligned_pair(a, b) or np.array_equal(a.samples,b.samples):
        raise ValueError("Không xác nhận được hai bản khác nhau và thẳng thời gian. Xuất lại cùng mốc, kênh và tần số.")
    delta = 20*log10(b.rms/a.rms)
    changes = [rms(y)-rms(x) for x,y in zip(np.array_split(a.samples,2),np.array_split(b.samples,2),strict=True)]
    # Integer PCM has a fixed quantization step. After normalization the
    # quieter export contributes more noise. Allow independent TPDF dither
    # plus truncation, with a finite-window margin, but reject local spikes.
    def uncertainty(r: Report) -> float:
        bits={"PCM_U8":8,"PCM_16":16,"PCM_24":24,"PCM_32":32}.get(r.subtype)
        return 2.**(1-bits)/r.rms if bits else 2.**-23
    scale=float(np.hypot(uncertainty(a),uncertainty(b)))
    margin=scale*(.8+5/np.sqrt(a.samples.size))
    diff=a.samples/a.rms-b.samples/b.rms
    residual=rms(diff)
    uncertain=bool(margin>.01)
    same=bool(not uncertain and residual<=margin and np.max(np.abs(diff))<=4*scale)
    return [a,b], dict(delta=delta, trim=[min(delta,0.), min(-delta,0.)],
                       revision=revision(right), changes=changes, same_shape=same, uncertain=uncertain, residual=residual, tolerance=float(margin))


def compare(left: bytes, right: bytes, expected: str, confirmed: bool) -> dict[str, Any]:
    return inspect_pair(left, right, expected, confirmed)[1]


def timeline(raw: bytes, kick: tuple[int,int] | None = None, bass: int | None = None,
             hook: int | None = None) -> dict[str, Any]:
    if len(raw)>512*1024 or not raw.startswith(b"MThd") or raw[4:8]!=bytes([0,0,0,6]):
        raise ValueError("Cần MIDI chuẩn tối đa 512 KiB.")
    try:
        score = mido.MidiFile(file=BytesIO(raw))
    except (ValueError, KeyError, EOFError, IndexError, OSError, TypeError, OverflowError) as exc:
        raise ValueError("Không đọc được MIDI.") from exc
    ppq = score.ticks_per_beat
    if score.type not in (0,1) or ppq<=0 or len(score.tracks)>128:
        raise ValueError("Dùng MIDI loại 0/1 theo PPQ.")
    events = []
    for lane, track in enumerate(score.tracks):
        tick = 0
        for order, msg in enumerate(track):
            tick += msg.time
            if tick > ppq*65536 or len(events)>=50000:
                raise ValueError("Chia MIDI thành đoạn ngắn hơn.")
            events.append((tick,not msg.is_meta,lane,order,msg))
    tempo, meter = {0:500000}, {0:(4,4)}
    held, pedal, waiting = defaultdict(deque), defaultdict(bool), defaultdict(list)
    notes: list[dict[str,Any]] = []
    seconds = 0.
    prev = start = 0
    bar = 1
    beat_ticks = float(ppq)
    beats = 4
    for tick, _, lane, _, msg in sorted(events):
        seconds += (tick-prev)*next(reversed(tempo.values()))/(1e6*ppq)
        prev = tick
        if msg.type == "set_tempo":
            if not msg.tempo:
                raise ValueError("Tempo không hợp lệ.")
            tempo[tick] = msg.tempo
        elif msg.type == "time_signature":
            if not msg.numerator or msg.denominator>64:
                raise ValueError("Số chỉ nhịp không hợp lệ.")
            if (tick-start)%(beat_ticks*beats):
                raise ValueError("Đổi nhịp giữa ô. Hãy tách đoạn theo nhịp.")
            bar += int((tick-start)/(beat_ticks*beats))
            start, beats, beat_ticks = tick, msg.numerator, ppq*4/msg.denominator
            meter[tick] = (beats,msg.denominator)
        elif msg.type == "control_change" and msg.control==64:
            ch = msg.channel
            pedal[ch] = msg.value>=64
            if not pedal[ch]:
                for n in waiting.pop(ch, []):
                    n["sustain"] = seconds-(n["seconds"]+n["duration"])
        elif msg.type in ("note_on","note_off"):
            key = lane, msg.channel, msg.note
            if msg.type=="note_on" and msg.velocity:
                if len(notes)>=4096:
                    raise ValueError("Chọn đoạn tối đa 4096 nốt.")
                offset = tick-start
                note = dict(tick=tick, channel=msg.channel+1, track=lane+1, pitch=msg.note,
                            velocity=msg.velocity, bar=bar+int(offset//(beats*beat_ticks)),
                            beat=1+int(offset//beat_ticks)%beats, seconds=seconds, sustain=0.,
                            offset=offset-round(offset*4/ppq)*ppq/4)
                notes.append(note)
                held[key].append(note)
            else:
                if not held[key]:
                    raise ValueError("Thiếu đầu nốt. Xuất trọn câu MIDI.")
                note = held[key].popleft()
                note.update(ticks=tick-note["tick"],duration=seconds-note["seconds"])
                if pedal[msg.channel]:
                    waiting[msg.channel].append(note)
    if not notes or any(held.values()) or any(waiting.values()):
        raise ValueError("Cần nốt đầy đủ và nhả pedal trước cuối đoạn.")
    voices = defaultdict(list)
    overlaps = []
    contacts = []
    last_end: dict[tuple[int,int],int] = {}
    bass_notes = [n for n in notes if n["channel"]==bass]
    for n in notes:
        tag = n["channel"], n["pitch"]
        t = n["tick"]
        if t < last_end.get(tag,0):
            overlaps.append(t)
        last_end[tag] = max(t+n["ticks"],last_end.get(tag,0))
        voices[t,n["channel"]].append(n["pitch"])
        if tag==kick and any(b["tick"]<=t<b["tick"]+b["ticks"] for b in bass_notes):
            contacts.append(t)
    entry = next((n for n in notes if n["bar"]==hook),None)
    return dict(ppq=ppq, notes=notes, overlaps=overlaps, contacts=contacts if kick and bass else None,
                hook=entry, voices=[[t,ch,sorted(set(ns))] for (t,ch),ns in voices.items() if len(set(ns))>=2],
                tempo=[[t,60_000_000/us] for t,us in tempo.items()], meter=[[t,*m] for t,m in meter.items()])
