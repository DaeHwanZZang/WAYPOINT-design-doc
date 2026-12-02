"""HTML → PDF (Chrome DevTools Page.printToPDF, 스트림 전송).

v1.0 기반 단일 HTML(3 MB, 240쪽)은 `chrome --print-to-pdf` 가 "Printing failed" 로 끝나서
(문서 절반씩은 인쇄된다 = 특정 요소가 아니라 크기 문제) DevTools 로 직접 인쇄하고
결과를 IO.read 스트림으로 받는다.

사용: ../../AMR-fms/.venv/bin/python tools/print_pdf.py 입력.html 출력.pdf
"""
import asyncio
import base64
import json
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import websockets

STEP = 60  # 한 번에 찍는 쪽 수
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


async def cdp_print(ws_url: str, url: str, out: Path):
    async with websockets.connect(ws_url, max_size=None) as ws:
        seq = 0

        async def call(method, **params):
            nonlocal seq
            seq += 1
            my = seq
            await ws.send(json.dumps({"id": my, "method": method, "params": params}))
            while True:
                msg = json.loads(await ws.recv())
                if msg.get("id") == my:
                    if "error" in msg:
                        raise RuntimeError(f"{method}: {msg['error']}")
                    return msg.get("result", {})

        await call("Page.enable")
        await call("Page.navigate", url=url)
        # 로드 + 웹폰트 대기
        for _ in range(240):
            r = await call("Runtime.evaluate", expression="document.readyState", returnByValue=True)
            if r["result"]["value"] == "complete":
                break
            await asyncio.sleep(0.5)
        await call("Runtime.evaluate", expression="document.fonts.ready.then(()=>1)", awaitPromise=True)
        await asyncio.sleep(1.0)
        # 한 번에 찍으면 "Printing failed" 라 STEP 쪽씩 나눠 찍고 pdfunite 로 합친다
        parts = []
        start = 1
        while True:
            part = out.with_name(f"{out.stem}.part{len(parts):02d}.pdf")
            try:
                res = await call("Page.printToPDF", printBackground=True, preferCSSPageSize=True,
                                 displayHeaderFooter=False, transferMode="ReturnAsStream",
                                 pageRanges=f"{start}-{start + STEP - 1}")
            except RuntimeError as e:
                if "exceeds page count" in str(e) or "Page range" in str(e):
                    break
                raise
            handle = res["stream"]
            with part.open("wb") as f:
                while True:
                    chunk = await call("IO.read", handle=handle, size=1 << 20)
                    data = chunk["data"]
                    f.write(base64.b64decode(data) if chunk.get("base64Encoded") else data.encode())
                    if chunk.get("eof"):
                        break
            await call("IO.close", handle=handle)
            parts.append(part)
            n = int(subprocess.run(["pdfinfo", str(part)], capture_output=True, text=True).stdout
                    .split("Pages:")[1].split()[0])
            if n < STEP:
                break
            start += STEP
        if len(parts) == 1:
            parts[0].replace(out)
        else:
            subprocess.run(["pdfunite", *map(str, parts), str(out)], check=True)
            for p_ in parts:
                p_.unlink()


def print_pdf(html: Path, pdf: Path):
    port = free_port()
    profile = Path(tempfile.mkdtemp(prefix="cdp-print-"))
    proc = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", f"--remote-debugging-port={port}",
                             f"--user-data-dir={profile}", "about:blank"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ws_url = None
        for _ in range(100):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json"))
                ws_url = next(t["webSocketDebuggerUrl"] for t in tabs if t.get("type") == "page")
                break
            except Exception:
                time.sleep(0.2)
        if not ws_url:
            raise RuntimeError("Chrome DevTools 에 붙지 못함")
        asyncio.run(cdp_print(ws_url, html.resolve().as_uri(), pdf))
    finally:
        proc.terminate()
        proc.wait(timeout=10)
        shutil.rmtree(profile, ignore_errors=True)


if __name__ == "__main__":
    print_pdf(Path(sys.argv[1]), Path(sys.argv[2]))
    print("written", sys.argv[2])
