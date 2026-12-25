"""Supervise the API and UI together for Windows or a single Docker container."""
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
CONTAINER = "--container" in sys.argv
HOST = "0.0.0.0" if CONTAINER else "127.0.0.1"
if not CONTAINER:
    home = str(ROOT / ".venv")
    os.environ.update(USERPROFILE=home, HOME=home, TMP=home, TEMP=home)
os.environ.update(PYTHONDONTWRITEBYTECODE="1", API_URL="http://127.0.0.1:8000")
LOCAL = urllib.request.build_opener(urllib.request.ProxyHandler({}))
API = ["uvicorn", "backend:app", "--host", HOST, "--port", "8000"]
UI = ["streamlit", "run", "streamlit_app.py", "--server.port=8501", f"--server.address={HOST}"]


def ready(endpoint):
    try:
        with LOCAL.open("http://127.0.0.1:" + endpoint, timeout=1):
            return True
    except OSError:
        return False


def main():
    jobs = []
    stopping = False

    def stop(*_):
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        for port in (8000, 8501):
            with socket.socket() as sock:
                try:
                    sock.bind((HOST, port))
                except OSError:
                    raise SystemExit(f"Port {port} is busy. Check existing services before restarting.")
        for args, endpoint in [(API, "8000/health"), (UI, "8501/_stcore/health")]:
            if stopping:
                return
            job = subprocess.Popen([sys.executable, "-B", "-m", *args])
            jobs.append(job)
            for _ in range(160):
                if stopping:
                    return
                if job.poll() is not None:
                    raise SystemExit(f"{args[0]} exited during startup")
                if ready(endpoint):
                    break
                time.sleep(.25)
            else:
                raise SystemExit(f"{args[0]} did not become ready")
        print("Open http://127.0.0.1:8501  |  Stop with Ctrl+C", flush=True)
        while not stopping:
            if any(job.poll() is not None for job in jobs):
                raise SystemExit("A service exited unexpectedly")
            time.sleep(.25)
    finally:
        for job in reversed(jobs):
            if job.poll() is None:
                job.terminate()
        for job in jobs:
            try:
                job.wait(timeout=3)
            except subprocess.TimeoutExpired:
                job.kill()
                job.wait()


if __name__ == "__main__":
    main()
