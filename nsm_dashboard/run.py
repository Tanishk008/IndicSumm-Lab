"""Portable local launcher. Run with the isolated environment's Python."""
from pathlib import Path
import os
import sys

app = Path(__file__).resolve().parent
os.chdir(app)
os.execv(sys.executable, [sys.executable, "-m", "streamlit", "run", str(app / "app.py"),
                         "--server.address=127.0.0.1", "--server.port=8501", "--server.headless=true", *sys.argv[1:]])
