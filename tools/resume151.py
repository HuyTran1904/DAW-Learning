"""Exercise check15 in Windows child shells. Never use a real run for fault injection."""
import os
from pathlib import Path
import subprocess
import tempfile
from uuid import uuid4


def run() -> None:
    if os.getenv("GEMINI_API_KEY") or os.name!="nt":
        raise RuntimeError("Windows offline only")
    uid=str(uuid4())
    root=Path(".local-grading/v151")/uid
    def check(*args:str,success:bool=True,resume:bool=False) -> None:
        result=subprocess.run(["powershell.exe","-NoProfile","-ExecutionPolicy","Bypass","-File",
                              "tools/check15.ps1","-Suite","list","-RunId",uid,*args],
                              capture_output=True,timeout=150)
        print(uid,args,result.returncode,flush=True)
        assert (result.returncode==0)==success
        assert (b"list resumed" in result.stdout)==resume
        if not success:
            assert b"Inputs changed" in result.stderr
    check()
    check(resume=True)
    check("-Flags","11",success=False)
    check("-Cases","windows15.spec",success=False)
    with tempfile.NamedTemporaryFile(dir=".",prefix="input151-",suffix=".ts",delete=False) as tmp:
        tmp.write(b"// disposable test input")
    try:
        check(success=False)
    finally:
        Path(tmp.name).unlink()
    for path in ("list.out","list.err","list.done"):
        (root/path).write_text("pending")
        check()
    uid=str(uuid4())
    command=["powershell.exe","-NoProfile","-ExecutionPolicy","Bypass","-File","tools/check15.ps1",
             "-Suite","list","-RunId",uid,"-Cases","noSuchSpec151"]
    for _ in range(2):
        result=subprocess.run(command,capture_output=True,timeout=150)
        assert result.returncode and b"list resumed" not in result.stdout
        assert (Path(".local-grading/v151")/uid/"list.done").read_text().strip()=="pending"
    print("Validated resume, changed inputs, interrupted markers, tampered logs and zero cases.")


if __name__=="__main__":
    run()
