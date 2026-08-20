import threading
import time
import uvicorn
import webview
import urllib.request

def run_server():
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000
    )

def wait_for_server():
    url = "http://127.0.0.1:8000"

    while True:
        try:
            urllib.request.urlopen(url, timeout=1)
            print("FastAPI starts!")
            return
        except (urllib.error.URLError, ConnectionError):
            time.sleep(0.1)


server_thread = threading.Thread(
    target=run_server,
    daemon=True
)

server_thread.start()

wait_for_server()

webview.create_window(
    "QuestLog",
    "http://127.0.0.1:8000",
    width=1200,
    height=800
)

webview.start()
