"""Reproducible two-bar session, shared by lesson playback and the DAW kit."""
from io import BytesIO
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

import numpy as np
import soundfile as sf

RATE = 22050
KEYS = (72, 79, 72, 79)
KICK_GAIN = 0.16 / 0.36


def stems() -> dict[str, np.ndarray]:
    t = np.arange(4 * RATE) / RATE
    beat = t % .5
    kick = .36 * np.sin(2 * np.pi * 55 * beat) * np.exp(-beat * 19)
    # Three short noise bursts per clap on beats two and four.
    noise = np.random.default_rng(120).uniform(-1, 1, len(t))
    clap = np.zeros_like(t)
    for delay in (0., .011, .022):
        elapsed = t % 1 - .5 - delay
        clap += .095 * noise * np.where(elapsed >= 0, np.exp(-90 * elapsed), 0)
    hz = 440 * 2 ** ((np.array(KEYS)[t.astype(int)] - 69) / 12)
    keys = .10 * np.sin(2 * np.pi * hz * (t % 1)) * np.exp(-5 * (t % 1))
    return {"Kick": kick, "Clap": clap, "Keys": keys}


def encode(samples: np.ndarray) -> bytes:
    buffer = BytesIO()
    sf.write(buffer, samples, RATE, format="WAV", subtype="PCM_16")
    return buffer.getvalue()


def starter_audio(revised: bool) -> bytes:
    tracks = stems()
    return encode(tracks["Kick"] * (KICK_GAIN if revised else 1) + tracks["Clap"] + tracks["Keys"])


def pattern() -> bytes:
    import mido

    song = mido.MidiFile(type=1, ticks_per_beat=480)
    conductor = song.add_track("Tempo")
    conductor.append(mido.MetaMessage("set_tempo", tempo=500000))
    conductor.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))
    for name, channel, notes, first, spacing, length in (
        ("Kick", 9, (36,) * 8, 0, 480, 120),
        ("Clap", 9, (39,) * 4, 480, 960, 120),
        ("Keys", 0, KEYS, 0, 960, 960),
    ):
        track = song.add_track(name)
        for i, note in enumerate(notes):
            track.append(mido.Message("note_on", channel=channel, note=note, velocity=90,
                                      time=first if i == 0 else spacing - length))
            track.append(mido.Message("note_off", channel=channel, note=note, velocity=0, time=length))
    buffer = BytesIO()
    song.save(file=buffer)
    return buffer.getvalue()


GUIDE = """Buổi 01 · 120 BPM · 4/4 · 2 ô nhịp · 4 giây

1. Giải nén. Mở dự án trống, đặt 120 BPM. Kéo Kick.wav, Clap.wav và Keys.wav
vào ba hàng Playlist, cùng bắt đầu từ ô 1. Không kéo hai bản tham khảo vào cùng lúc.
2. Gán mỗi âm vào một Mixer Insert riêng. Để fader ở 0 dB, không dùng hiệu ứng.
Nghe SONG. Kick đều bốn phách, clap ở phách 2 và 4. Đàn đổi nốt mỗi giây.
3. Lưu dự án Buoi-01.flp. Xuất WAV A từ 0 đến 4 giây. Hạ riêng kick khoảng
7,04 dB và xuất WAV B cùng đoạn. Đừng normalize từng track.
4. Mở So sánh tham chiếu, cân mức A/B và nghe vòng lặp từ đầu. So tiếng kick
ở 0 giây với kick và clap ở 0,5 giây. Ghi bản bạn chọn, mốc nghe và lý do.
Peak có thể đổi vì tín hiệu cộng lại. Solo kick để kiểm tra mức thay đổi.

Muốn tự chơi lại? Dùng Buoi-01.mid thay các WAV. Kênh trống 10 có kick 36
và clap 39. Kênh 1 chơi 72 và 79, mỗi nốt dài hai phách. Gán nhạc cụ
trong DAW. MIDI chỉ lưu nốt và thời gian nên âm sắc có thể khác WAV.
Để đo cao độ, dùng riêng Keys.wav với track Keys của MIDI ở độ dịch 0 giây.

Toàn bộ âm thanh được tổng hợp tại máy. Bạn có thể dùng, sửa và chia sẻ gói này.
"""


def project_zip() -> bytes:
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        def add(name: str, data: bytes) -> None:
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)

        add("Huong-dan.txt", GUIDE.encode("utf-8-sig"))
        add("Buoi-01.mid", pattern())
        for name, track in stems().items():
            add(f"Tracks/{name}.wav", encode(track))
        for revised, version in ((False, "A"), (True, "B")):
            add(f"Reference/{version}.wav", starter_audio(revised))
    return output.getvalue()
