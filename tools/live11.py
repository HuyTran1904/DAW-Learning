"""Manual, explicit, metered smoke. Never run by the default suite."""
import argparse
import asyncio
from coach.trials12 import metadata, permission


async def main(lesson: bool = False) -> int:
    if reason:=permission():
        print("BLOCKED", reason)
        return 2
    if lesson:
        try:
            from tools.live12 import execute
        except ImportError:
            print("BLOCKED Need tools.live12 in the source checkout")
            return 2
        return await asyncio.to_thread(execute,True,"L1",True)
    ok=await metadata()
    print("Model metadata only" if ok else "BLOCKED model")
    return 0 if ok else 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lesson", action="store_true", help="Chạy L1 qua runner và sổ chung.")
    raise SystemExit(asyncio.run(main(parser.parse_args().lesson)))
