"""USB provisioning, one boot only. Do not run with terminal logging."""
import getpass, sys, time
from pathlib import Path
import serial

port,host,cert=sys.argv[1:]
ca=Path(cert).read_text('ascii').strip().replace('\n','|')
if ca.count('BEGIN CERTIFICATE')!=1 or not ca.endswith('-----END CERTIFICATE-----'):
    raise ValueError('Supply one PEM root CA')
fields=[input('SSID '),getpass.getpass('Wi-Fi key '),host,input('Device MQTT user '),getpass.getpass('Device MQTT password '),ca]
if any(not f or len(f.encode())>=4096 or '\n' in f or '\r' in f for f in fields):
    raise ValueError('Invalid field')
with serial.Serial(port,115200,timeout=8) as device:
    print('Waiting for Provision. Press EN if needed.')
    if b'Provision' not in device.read_until(b'Provision'):
        raise SystemExit('Device not ready')
    for f in fields:
        for k in range(0,len(f),48):
            device.write(f[k:k+48].encode())
            time.sleep(.02)
        device.write(b'\n')
    device.flush()
    time.sleep(.5)
