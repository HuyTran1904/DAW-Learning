"""Opt-in loopback integration probe. No student data or model downloads."""
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from urllib.parse import quote
import sys
import socket
import subprocess

import requests

from api.mix_coach import Question


def active(port: int) -> bool:
    output=subprocess.check_output(["netstat","-ano","-p","TCP"],text=True)
    owner=next(cols[4] for line in output.splitlines() if len(cols:=line.split())==5
               and cols[1]==f"127.0.0.1:{port}" and cols[3]=="LISTENING")
    return any(cols[2]=="127.0.0.1:11434" and cols[3]=="ESTABLISHED" and cols[4]==owner
               for line in output.splitlines() if len(cols:=line.split())==5)


def main() -> None:
    with TemporaryDirectory(prefix="daw-react-") as root:
        with subprocess.Popen([sys.executable,"-u","-m","api.e2e",root,"0"],stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE,text=True) as server:
            try:
                assert server.stdout and server.stdin
                port=int(server.stdout.readline().strip())
                endpoint="/api/v1/mix-coach?size=0"
                data=quote(Question(question="Fruity Delay 3 và Fruity Reeverb 2",local=True).model_dump_json())
                with socket.create_connection(("127.0.0.1",port),timeout=10) as conn:
                    conn.sendall((f"POST {endpoint} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n"
                                  f"x-classroom: 1\r\nx-question: {data}\r\nContent-Length: 0\r\n\r\n").encode())
                    deadline=monotonic()+12
                    while not active(port):
                        if monotonic()>deadline:
                            raise RuntimeError("No local connection observed")
                        sleep(.05)
                    sleep(.35)
                    if not active(port):
                        raise RuntimeError("No in-flight inference")
                start=monotonic()
                while active(port):
                    if monotonic()-start>2:
                        raise RuntimeError("Aborted request still connected")
                    sleep(.02)
                print("disconnect_ms",round((monotonic()-start)*1000),flush=True)
                # Two names joined by "và" do not specify a comparison.
                # Ask explicitly on the recovery turn and verify both chapters.
                compare=Question(question="So sánh Fruity Delay 3 và Fruity Reeverb 2", local=True)
                r=requests.post(f"http://127.0.0.1:{port}"+endpoint,timeout=100,
                                headers={"x-classroom":"1","x-question":quote(compare.model_dump_json())})
                r.raise_for_status()
                answer=r.json()
                print("next_turn",answer["model_id"],len(answer["sources"]),answer.get("fallback",""),flush=True)
                if not answer["model_id"]:
                    raise RuntimeError("The next turn did not use the model")
                if {row["id"].split(":")[0] for row in answer["sources"]}!={"fl-delay3","fl-verb2"}:
                    raise RuntimeError("Comparison did not use both requested chapters")
            finally:
                if server.stdin:
                    server.stdin.close()


if __name__=="__main__":
    main()
