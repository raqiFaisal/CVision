from pathlib import Path
import os
import socket
import threading
import webbrowser
import uvicorn
from getpass import getpass
from gemini import GeminiError, clean_key

def prompt_key(retry):
    if os.name=="nt":
        try:
            import tkinter as tk
            from tkinter.simpledialog import askstring
        except ImportError:
            pass
        else:
            try:
                root=tk.Tk()
                root.withdraw()
                try:
                    return askstring("CVision · Gemini API",
                        ("Invalid paste. " if retry else "")+"Paste only your Gemini API key (Ctrl+V):",
                        parent=root,show="*")
                finally:
                    root.destroy()
            except tk.TclError:
                pass
    return getpass("Paste Gemini API key (hidden), then press Enter: ")

def configure_key():
    raw=os.getenv("GEMINI_API_KEY","")
    retry=False
    while True:
        if not raw:
            print("Create a Gemini API key at https://aistudio.google.com/apikey")
            raw=prompt_key(retry)
            if raw is None or not raw.strip():
                raise SystemExit("API key required.")
        try:
            os.environ["GEMINI_API_KEY"]=clean_key(raw)
            return
        except GeminiError:
            print("Invalid key format. Copy only the key from Google AI Studio.")
            retry=True
            raw=""


if __name__=="__main__":
    os.chdir(Path(__file__).parent)
    if "--gemini" in __import__("sys").argv:
        configure_key()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port=sock.getsockname()[1]
        url=f"http://127.0.0.1:{port}/"
        print(url)
        from app import app
        threading.Timer(1.5,webbrowser.open,args=(url,)).start()
        uvicorn.Server(uvicorn.Config(app,host="127.0.0.1",port=port)).run(sockets=[sock])
