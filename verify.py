"""Run the project demo and tests with the current Python interpreter."""
import subprocess
import sys
from pathlib import Path


def run(*args):
    subprocess.run([sys.executable, "-B", "-X", "utf8", *args],
                   cwd=Path(__file__).resolve().parent, check=True, timeout=60)


if __name__ == "__main__":
    run("-m", "unittest", "-v")
    run("demo.py")
    run("-m", "vitaseeker.compare")
    run("-m", "vitaseeker.cadence")
