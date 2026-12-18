"""Measure a bounded synthetic WAV in a fresh process, including peak process RSS."""
import argparse
import os
from time import perf_counter

from coach.audio import analyze
from tests.test_long_audio import track


def peak_mib() -> float:
    if os.name == "nt":
        import ctypes as c

        class Counters(c.Structure):
            _fields_ = [("cb", c.c_uint32), ("faults", c.c_uint32), ("peak", c.c_size_t),
                        ("rest", c.c_size_t*7)]

        counters = Counters()
        counters.cb = c.sizeof(counters)
        process = c.windll.kernel32.GetCurrentProcess
        process.restype = c.c_void_p
        if not c.windll.psapi.GetProcessMemoryInfo(c.c_void_p(process()), c.byref(counters), counters.cb):
            raise c.WinError()
        return counters.peak/2**20
    import resource
    import sys
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (2**20 if sys.platform == "darwin" else 1024)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seconds", type=int, choices=(120, 300))
    seconds = parser.parse_args().seconds
    data = track(seconds, 44100, "PCM_16") if seconds == 120 else track(seconds, 48000, "PCM_24")
    start = perf_counter()
    report = analyze(data) if seconds == 120 else analyze(data, start=290, duration=10)
    elapsed = perf_counter()-start
    assert report.peak_location == (len(report.samples)-1, 1)
    print(f"Source {seconds}s, measured {len(report.samples)/report.rate:g}s in {elapsed:.3f}s, "
          f"process peak including fixture {peak_mib():.1f} MiB")


if __name__ == "__main__":
    main()
