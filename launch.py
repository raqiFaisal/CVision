from pathlib import Path
import os
import socket
import threading
import webbrowser
import uvicorn
from getpass import getpass

if __name__=="__main__":
    os.chdir(Path(__file__).parent)
    if not os.getenv("GEMINI_API_KEY","").strip():
        print("Create a Gemini API key at https://aistudio.google.com/apikey")
        key=getpass("Paste Gemini API key (hidden), then press Enter: ").strip()
        if not key:
            raise SystemExit("API key required.")
        os.environ["GEMINI_API_KEY"]=key
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port=sock.getsockname()[1]
        url=f"http://127.0.0.1:{port}/"
        print(url)
        from app import app
        threading.Timer(1.5,webbrowser.open,args=(url,)).start()
        uvicorn.Server(uvicorn.Config(app,host="127.0.0.1",port=port)).run(sockets=[sock])
