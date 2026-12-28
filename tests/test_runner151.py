"""Offline runner checks. All intentional failures run inside disposable directories."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import venv
from uuid import uuid4

import pytest

from tools import transfer151
from tools.verify_pc13 import read


def test_require_complete_unique_transfer_set():
    actual=[("M",i,True) for i in range(8)]+[("D",i,True) for i in range(4)]
    assert transfer151.complete(actual)
    assert not transfer151.complete(actual[:-1])
    assert not transfer151.complete(actual+[actual[0]])
    assert not transfer151.complete(actual[:-1]+[actual[0]])
    assert not transfer151.complete(actual[:-1]+[("D",3,False)])


@pytest.mark.parametrize("fault",["none","missing","duplicated","wrong"])
def test_transfer_exit_uses_result_set(tmp_path,monkeypatch,fault):
    monkeypatch.delenv("GEMINI_API_KEY",raising=False)
    monkeypatch.setenv("DAW_DISABLE_LOCAL_MODEL","1")
    monkeypatch.setenv("DAW_RUN",str(tmp_path))
    monkeypatch.setattr(transfer151.kb,"DEFAULT",tmp_path/"kb")
    rows=transfer151.MOVES
    if fault=="missing":
        monkeypatch.setattr(transfer151,"MOVES",rows[:-1])
    if fault=="duplicated":
        monkeypatch.setattr(transfer151,"MOVES",(*rows[:-1],rows[0]))
    if fault=="wrong":
        monkeypatch.setattr(transfer151,"MOVES",((rows[0][0],("kick -",)),*rows[1:]))
    assert transfer151.run()==int(fault!="none")


@pytest.mark.skipif(os.name!="nt",reason="Windows PowerShell")
@pytest.mark.parametrize("failure",["python","lint","unit"])
def test_prerequisite_failure_keeps_logs_without_starting_edge(tmp_path,failure):
    # Exercise the unmodified runner with failing child processes, without a browser.
    tools=tmp_path/"tools"
    tools.mkdir()
    script=tools/"check15.ps1"
    shutil.copyfile(Path(__file__).resolve().parents[1]/"tools"/script.name,script)
    (tools/"inputs151.py").write_text("print('isolated')\n")
    venv.EnvBuilder(with_pip=False).create(tmp_path/".venv")
    (tmp_path/"pytest.py").write_text(
        "import os\nassert not os.getenv('GOOGLE_API_KEY')\n"
        "print('1 passed')\nraise SystemExit(int(os.environ['FAULT']=='python'))\n")
    (tmp_path/"frontend").mkdir()
    (tmp_path/"frontend/package.json").write_text(json.dumps({"scripts":{"build":"tsc --noEmit && vite build"}}))
    (tmp_path/"git.cmd").write_text("@echo off\necho isolated-head\n")
    (tmp_path/"npm.cmd").write_text(
        '@echo off\nif "%1"=="--version" echo offline\n'
        'if "%~4"=="lint" if "%FAULT%"=="lint" exit /b 1\n'
        'if "%~3"=="exec" if "%FAULT%"=="unit" exit /b 1\n'
        'exit /b 0\n')
    uid=str(uuid4())
    env=dict(os.environ,PATH=str(tmp_path)+os.pathsep+os.environ["PATH"],FAULT=failure,
             GOOGLE_API_KEY="must-be-removed")
    for key in ("GEMINI_API_KEY","DAW_GEMINI_LIVE","DAW_LIVE13","DAW_LIVE14","DAW_LIVE15","PYTHONPATH"):
        env.pop(key,None)
    run=subprocess.run(["powershell.exe","-NoProfile","-ExecutionPolicy","Bypass","-File",
                        str(script),"-Suite","focus","-RunId",uid],cwd=tmp_path,env=env,
                       timeout=60,capture_output=True)
    assert run.returncode==1 and b"Failed prerequisites" in run.stdout,run.stderr[:200]
    folder=tmp_path/".local-grading/v151"/uid
    results=[json.loads(line) for line in read(folder/"status.jsonl").splitlines()]
    assert [r["step"] for r in results]==["python","lint","unit"]
    assert [r["step"] for r in results if r["exit"]]==[failure]
    assert read(folder/(failure+".done")).strip()=="pending"
    assert all((folder/(failure+suffix)).exists() for suffix in (".out",".err"))
    assert not list(folder.glob("edge*"))
