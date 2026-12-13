from pathlib import Path
import os
import socket
import threading
import webbrowser
import uvicorn
from local_model import start

if __name__=="__main__":
    os.chdir(Path(__file__).parent)
    print("Loading Qwen3 locally...")
    start()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port=sock.getsockname()[1]
        url=f"http://127.0.0.1:{port}/"
        print(url)
        from app import app
        threading.Timer(1.5,webbrowser.open,args=(url,)).start()
        uvicorn.Server(uvicorn.Config(app,host="127.0.0.1",port=port)).run(sockets=[sock])
