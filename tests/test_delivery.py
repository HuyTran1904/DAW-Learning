from dataclasses import replace
from io import BytesIO
from pathlib import Path
import json
from zipfile import ZipFile

import numpy as np
import pytest

from coach.audio import analyze
from coach.delivery import delivery_kit, identify, manifest, verify


def test_practice_packet_reconstructs_same_mix() -> None:
    packet = delivery_kit()
    assert packet == delivery_kit()
    with ZipFile(BytesIO(packet)) as z:
        mix = z.read("mix-B.wav")
        sheet = z.read("delivery.json")
        a = identify("mix-A.wav", z.read("mix-A.wav"))
        b = identify("C:/private/session/mix-B.wav", mix)
        assert b.name == "mix-B.wav"
        assert verify(a, sheet)[1] == ["name", "sha256"]
        assert verify(replace(b, name="copy.wav"), sheet)[1] == ["name"]
        fields, changes = verify(b, sheet)
        assert not changes and fields["version"] == "B"
        assert "REC-02" in z.read("sources.txt").decode("utf8")
        np.testing.assert_array_equal(analyze(z.read("bed.wav")).samples +
                                      analyze(z.read("answer.wav")).samples, analyze(mix).samples)


def test_delivery_roundtrip_and_invalid_documents() -> None:
    with ZipFile(BytesIO(delivery_kit())) as z:
        asset = identify("X.wav", z.read("mix-B.wav"))
    sheet = manifest(asset, "Dự án", " v3 ", "An", "REC", "Chờ duyệt")
    assert verify(asset, sheet)[0]["version"] == "v3"
    assert set(json.loads(sheet)) == {"asset", "project", "version", "credits", "sources", "reviewer", "schema"}
    assert verify(replace(asset, channels=2, rate=44100), sheet)[1] == ["rate", "channels"]
    for blob in (b"{}", b"[]", b"bad", b"x" * 65537, sheet.replace(b'"channels": 1', b'"channels": true')):
        with pytest.raises(ValueError):
            verify(asset, blob)
    with pytest.raises(ValueError):
        manifest(asset, "x", " ", "An", "REC", "pending")
    with pytest.raises(ValueError):
        identify("bad.wav", b"bad")


def test_local_delivery_large_wav_and_cli(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    import wave
    from coach.delivery import identify_file
    from coach.delivery_cli import main

    path = tmp_path / "Bản cuối.wav"
    sheet = tmp_path / "handoff.json"
    with wave.open(str(path), "wb") as target:
        target.setparams((2, 2, 48000, 0, "NONE", "not compressed"))
        for _ in range(33):
            target.writeframesraw(bytes(1024 * 1024))
    assert identify_file(path).frames == 33 * 1024 * 1024 // 4
    args = ["create", str(path), str(sheet), "--project", "Single", "--version", "B",
            "--credits", "A", "--sources", "REC-01", "--reviewer", "pending"]
    assert main(args) == 0
    original = sheet.read_bytes()
    assert main(args) == 2 and sheet.read_bytes() == original
    assert main(["verify", str(path), str(sheet)]) == 0
    with path.open("r+b") as target:
        target.seek(-1, 2)
        target.write(b"X")
    assert main(["verify", str(path), str(sheet)]) == 1
    assert "sha256" in capsys.readouterr().err
    with path.open("r+b") as target:
        target.truncate(4096)
    assert main(["verify", str(path), str(sheet)]) == 2


def test_stream_and_uploaded_file_match(tmp_path: Path) -> None:
    from coach.delivery import identify_file

    with ZipFile(BytesIO(delivery_kit())) as z:
        data = z.read("mix-A.wav")
    file = tmp_path / "mix.wav"
    file.write_bytes(data)
    assert identify_file(file) == identify(file.name, data)
