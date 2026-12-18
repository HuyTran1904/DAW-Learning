"""Local file identity checks and deterministic release practice material."""
from dataclasses import asdict, dataclass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path, PureWindowsPath
from typing import BinaryIO
from zipfile import ZipFile, ZipInfo

import numpy as np
import soundfile as sf

from .audio import MAX_AUDIO_BYTES, validate_wave_stream
from .lesson_audio import lesson_demo
from .lesson_meter import measure_lesson_pair


@dataclass(frozen=True)
class Asset:
    name: str
    sha256: str
    size: int
    rate: int
    channels: int
    frames: int
    container: str
    subtype: str


def _inspect(name: str, stream: BinaryIO) -> Asset:
    validate_wave_stream(stream)
    stream.seek(0)
    digest = sha256()
    size = 0
    while chunk := stream.read(1024 * 1024):
        digest.update(chunk)
        size += len(chunk)
    stream.seek(0)
    try:
        with sf.SoundFile(stream) as audio:
            mp3 = audio.format == "MP3" and audio.subtype == "MPEG_LAYER_III"
            if audio.format not in {"WAV", "WAVEX", "FLAC"} and not mp3:
                raise ValueError("Chỉ nhận WAV, FLAC hoặc MP3.")
            if audio.channels not in (1, 2) or not 8000 <= audio.samplerate <= 192000:
                raise ValueError("Cần audio mono hoặc stereo ở 8–192 kHz.")
            frames = 0
            while len(block := audio.read(65536, dtype="float64")):
                if not np.isfinite(block).all():
                    raise ValueError("Tệp có giá trị mẫu không hữu hạn.")
                frames += len(block)
            if not frames or frames != audio.frames:
                raise ValueError("Thiếu dữ liệu âm thanh.")
            return Asset(PureWindowsPath(name).name, digest.hexdigest(), size, audio.samplerate,
                         audio.channels, frames, audio.format, audio.subtype)
    except sf.LibsndfileError as exc:
        raise ValueError("Không đọc được tệp âm thanh.") from exc


def identify(name: str, audio: bytes) -> Asset:
    if len(audio) > MAX_AUDIO_BYTES:
        raise ValueError("Tệp trên 32 MiB. Dùng công cụ bàn giao cục bộ trong README.")
    return _inspect(name, BytesIO(audio))


def identify_file(path: Path) -> Asset:
    """Read the local export in blocks and reject changes during verification."""
    before = path.stat()
    if not path.is_file():
        raise ValueError("Chọn tệp âm thanh trên máy.")
    with path.open("rb") as stream:
        asset = _inspect(path.name, stream)
    after = path.stat()
    if ((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) !=
            (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns) or asset.size != after.st_size):
        raise ValueError("Tệp thay đổi trong khi kiểm tra. Đợi xuất xong rồi thử lại.")
    return asset


def manifest(asset: Asset, project: str, version: str, credits: str, sources: str,
             reviewer: str) -> bytes:
    fields = dict(project=project, version=version, credits=credits, sources=sources, reviewer=reviewer)
    if any(not value.strip() or len(value) > 2000 for value in fields.values()):
        raise ValueError("Điền đủ năm mục trên phiếu, mỗi mục tối đa 2.000 ký tự.")
    return json.dumps({"schema": "daw-delivery/1", "asset": asdict(asset),
                       **{k: v.strip() for k, v in fields.items()}},
                      ensure_ascii=False, indent=2).encode("utf8")


def verify(asset: Asset, data: bytes) -> tuple[dict[str, str], list[str]]:
    if len(data) > 65536:
        raise ValueError("Phiếu vượt quá 64 KiB.")
    try:
        doc = json.loads(data.decode("utf-8-sig"))
        if not isinstance(doc, dict) or doc.get("schema") != "daw-delivery/1":
            raise ValueError
        fields = {k: doc[k] for k in ("project", "version", "credits", "sources", "reviewer")}
        if any(not isinstance(v, str) or not v.strip() or len(v) > 2000 for v in fields.values()):
            raise ValueError
        expected = doc["asset"]
        actual = asdict(asset)
        if not isinstance(expected, dict) or any(type(expected[k]) is not type(v) for k, v in actual.items()):
            raise ValueError
        if len(expected["sha256"]) != 64 or len(bytes.fromhex(expected["sha256"])) != 32:
            raise ValueError
    except (ValueError, KeyError, RecursionError) as exc:
        raise ValueError("Phiếu không hợp lệ. Chọn JSON bàn giao do Studio tạo.") from exc
    return fields, [k for k, value in actual.items() if expected[k] != value]


def delivery_kit() -> bytes:
    a, b = measure_lesson_pair(lesson_demo("layer"))
    bed, rate = sf.read(BytesIO(a.wav))
    mix, _ = sf.read(BytesIO(b.wav))
    answer = BytesIO()
    sf.write(answer, mix - bed, rate, format="WAV", subtype="PCM_16")
    sheet = manifest(identify("mix-B.wav", b.wav), "Bài tập bàn giao", "B",
                     "Minh · sáng tác và bè nền. An · bè đáp, chờ xác nhận tên.",
                     "WORK-01, REC-01, REC-02. Chưa xác nhận phát hành.",
                     "Linh · chỉ duyệt bản luyện tập")
    ledger = """DỮ LIỆU GIẢ LẬP · Chỉ dùng để luyện đối chiếu hồ sơ.
WORK-01 | Minh | Sáng tác | Bản nhạc của bài tập
REC-01 | Minh | Sản xuất và trình diễn | bed.wav | Luyện cá nhân và single giả lập
REC-02 | An | Trình diễn | answer.wav | Chỉ luyện cá nhân | Chờ xác nhận tên hiển thị
Bên nhận giả lập yêu cầu WAV PCM 16 bit, mono, 16000 Hz, đủ 2 giây.
Đặt hai stem cùng mốc 0, giữ gain gốc và cộng lại. So với mix-B.wav.
Kiểm tra delivery.json với từng bản mix trong Portfolio. Ghi rõ phạm vi còn thiếu.
Các tên, mã và điều kiện trong bài không phải giấy phép cho dự án thật.
"""
    buf = BytesIO()
    with ZipFile(buf, "w") as archive:
        for name, content in (("bed.wav", a.wav), ("answer.wav", answer.getvalue()),
                              ("mix-A.wav", a.wav), ("mix-B.wav", b.wav),
                              ("delivery.json", sheet), ("sources.txt", ledger.encode("utf-8-sig"))):
            archive.writestr(ZipInfo(name), content)
    return buf.getvalue()
