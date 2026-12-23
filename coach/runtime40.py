"""Per-call diagnostics. Never retain user prompts or files."""
from contextvars import ContextVar
from dataclasses import dataclass
import os
import sys
from typing import Literal, get_args

Tag = Literal["qwen2.5:0.5b", "qwen3:4b-instruct-2507-q4_K_M", "qwen3:8b-q4_K_M"]
Device = Literal["auto","cpu"]
MODELS = get_args(Tag)
MODEL = MODELS[0]
SEED = 5001
# One context for all Coach calls: alternating runner sizes forced repeated
# reloads of the same weights on the PC during the first 5.1 measurement.
CONTEXT_TOKENS = 3072


@dataclass
class Runtime:
    prefer_dense: bool | None
    retrieval: str = ""
    reason: str = ""


current: ContextVar[Runtime | None] = ContextVar("runtime", default=None)


def memory() -> tuple[int,int]:
    """Total and available MiB. Unknown platforms report zero for both."""
    if sys.platform=="win32":
        import ctypes
        class Memory(ctypes.Structure):
            _fields_=[("size",ctypes.c_uint32),("load",ctypes.c_uint32),
                      ("total",ctypes.c_uint64),("available",ctypes.c_uint64),
                      ("rest",ctypes.c_uint64*5)]
        data=Memory()
        data.size=ctypes.sizeof(data)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(data)):
            return data.total>>20,data.available>>20
    elif sys.platform.startswith("linux"):
        try:
            page=os.sysconf("SC_PAGE_SIZE")
            return page*os.sysconf("SC_PHYS_PAGES")>>20,page*os.sysconf("SC_AVPHYS_PAGES")>>20
        except (ValueError,OSError):
            pass
    return 0,0
