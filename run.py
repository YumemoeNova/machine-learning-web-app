"""Start and stop both localhost servers together without PID or log files."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
os.environ.update(PYTHONDONTWRITEBYTECODE="1", USERPROFILE=str(ROOT / ".venv"),
                  HOME=str(ROOT / ".venv"), TMP=str(ROOT / ".venv"), TEMP=str(ROOT / ".venv"),
                  API_URL="http://127.0.0.1:8000")
LOCAL = urllib.request.build_opener(urllib.request.ProxyHandler({}))
API = ["uvicorn", "backend:app", "--host", "127.0.0.1", "--port", "8000"]
UI = ["streamlit", "run", "streamlit_app.py", "--server.port=8501", "--server.address=127.0.0.1"]


def main():
    jobs = []
    try:
        for port in (8000, 8501):
            with socket.socket() as sock:
                try:
                    sock.bind(("127.0.0.1", port))
                except OSError:
                    raise SystemExit(f"Port {port} is busy. Check existing services before restarting.")
        for args, endpoint in [(API,"8000/health"), (UI,"8501/_stcore/health")]:
            job = subprocess.Popen([sys.executable, "-B", "-m", *args])
            jobs.append(job)
            for _ in range(100):
                if job.poll() is not None:
                    raise SystemExit(f"{args[0]} exited during startup")
                try:
                    with LOCAL.open("http://127.0.0.1:" + endpoint, timeout=1):
                        break
                except OSError:
                    time.sleep(.25)
            else:
                raise SystemExit(f"{args[0]} did not become ready")
        print("Open http://127.0.0.1:8501  |  Stop with Ctrl+C", flush=True)
        while all(job.poll() is None for job in jobs):
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        for job in reversed(jobs):
            if job.poll() is None:
                job.terminate()
                job.wait()


if __name__ == "__main__":
    main()
