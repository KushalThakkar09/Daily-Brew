"""Run a matching Windows x64 model server and the storefront in one terminal."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
MODEL_URL = ("https://huggingface.co/bartowski/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/"
             "Qwen2.5-1.5B-Instruct-Q4_K_M.gguf?download=true")
BUILD_URL = "https://github.com/ggml-org/llama.cpp/releases/download/b13171/llama-b13171-bin-win-cpu-x64.zip"
MODEL_SHA = "1adf0b11065d8ad2e8123ea110d1ec956dab4ab038eab665614adba04b6c3370"
BUILD_SHA = "5d91f747a77f5418ba825ec7f6b7a51c31fbdada720a51ad6ba3c3982525fbef"


def ensure_file(path, url, checksum):
    if not path.is_file():
        print("Downloading", path.name, flush=True)
        partial = path.with_suffix(".download")
        with urlopen(url, timeout=150) as src, partial.open("wb") as dst:
            shutil.copyfileobj(src, dst)
    else:
        partial = path
    digest = hashlib.sha256()
    with partial.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != checksum:
        raise RuntimeError(f"Checksum mismatch for {partial}. Remove that file and retry.")
    if partial != path:
        partial.replace(path)


def ready():
    try:
        with urlopen("http://127.0.0.1:18183/v1/models", timeout=2) as r:
            return any(m["id"]=="qwen-local" for m in json.load(r)["data"])
    except (URLError, ValueError, KeyError, OSError):
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, default=ROOT/".runtime")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    child = None
    try:
        if not ready():
            if os.name != "nt" or platform.machine().lower() not in {"amd64","x86_64"}:
                raise SystemExit("Use the README instructions for another model provider on this platform.")
            cache = args.runtime.resolve()
            cache.mkdir(parents=True, exist_ok=True)
            model, build = cache/"qwen.gguf", cache/"llama.zip"
            ensure_file(model, MODEL_URL, MODEL_SHA)
            ensure_file(build, BUILD_URL, BUILD_SHA)
            runtime = cache/"llama"
            if not list(runtime.rglob("llama-server.exe")):
                with ZipFile(build) as archive:
                    archive.extractall(runtime)
            exe = next(runtime.rglob("llama-server.exe"))
            child = subprocess.Popen([str(exe), "-m", str(model), "--alias", "qwen-local",
                 "--host", "127.0.0.1", "--port", "18183", "-c", "4096", "-np", "1", "-t", "4"])
            for _ in range(90):
                if ready():
                    break
                if child.poll() is not None:
                    raise RuntimeError("Model server exited. See its log above.")
                time.sleep(1)
            else:
                raise RuntimeError("Model readiness timed out.")
        subprocess.run([sys.executable, str(ROOT/"app.py"), "--port", str(args.port)], check=True)
    finally:
        if child and child.poll() is None:
            child.terminate()
            child.wait()


if __name__ == "__main__":
    main()
