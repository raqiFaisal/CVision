"""Fetch only release files whose SHA-256 matches the pinned upstream digest."""
from pathlib import Path
import hashlib
import os
import subprocess
import sys
import tarfile
import zipfile

ROOT=Path(__file__).resolve().parent
MODEL_URL="https://huggingface.co/Qwen/Qwen3-4B-GGUF/resolve/bc640142c66e1fdd12af0bd68f40445458f3869b/Qwen3-4B-Q4_K_M.gguf"
MODEL_SHA="7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5"
RELEASE="https://github.com/ggml-org/llama.cpp/releases/download/b13171/llama-b13171-bin-"
WIN_SHA="5d91f747a77f5418ba825ec7f6b7a51c31fdbada720a51ad6ba3c3982525fbef"
LINUX_SHA="9dfd06783e12d2d03db426fa77497f380acea847b8b3ce1c24b9d6b11b401e9b"

def valid(path, digest):
    if not path.is_file():
        return False
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()==digest

def fetch(url,target,digest):
    if valid(target,digest):
        return
    partial=target.with_suffix(".download")
    subprocess.run(["curl.exe" if os.name=="nt" else "curl","--fail","--location","--retry","3",
                    "--progress-bar","--output",str(partial),url],check=True)
    if not valid(partial,digest):
        raise ValueError("Checksum mismatch: "+target.name)
    partial.replace(target)

def install():
    os.chdir(ROOT)
    windows=os.name=="nt"
    runtime=ROOT/"runtime"
    runtime.mkdir(exist_ok=True)
    if windows:
        package=runtime/"llama.zip"
        fetch(RELEASE+"win-cpu-x64.zip",package,WIN_SHA)
        with zipfile.ZipFile(package) as archive:
            archive.extractall(runtime)
    else:
        package=runtime/"llama.tar.gz"
        fetch(RELEASE+"ubuntu-x64.tar.gz",package,LINUX_SHA)
        subprocess.run(["tar","xzf",str(package),"--strip-components=1","-C",str(runtime)],check=True)
    binary=runtime/("llama-server.exe" if windows else "llama-server")
    subprocess.run([str(binary),"--version"],check=True)
    (ROOT/"models").mkdir(exist_ok=True)
    fetch(MODEL_URL,ROOT/"models/qwen.gguf",MODEL_SHA)
    print("CVision model verified.")

if __name__=="__main__":
    install()
