
import subprocess
import sys

def install(package):
    print(f"Installing {package}...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"SUCCESS: {package} installed.")
    except Exception as e:
        print(f"ERROR: Failed to install {package}: {e}")

if __name__ == "__main__":
    print("Starting dependency installation...")
    install("pylibdmtx")
    install("pyzbar")
    print("Done.")
