# Reproduce the checks

[Project overview](../README.md)

Start in a disposable checkout at the repository root. Some examples regenerate tracked outputs.



Host tests use Python 3.12 and GCC or Zig 0.14.1. Install PlatformIO for the firmware build. The demo regenerates the synthetic example in Results.

```powershell
python -m pip install -r requirements.txt
python Tools/dashboard.py --demo
python Tests/verify.py
pio run -d Firmware
```

The demo runs offline. For live use, provision over a trusted USB link after reset. Keep credentials and private keys outside Git.
