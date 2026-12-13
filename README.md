# EdgeLink-ESP32 · Buffered light telemetry

An ESP32 records a light-sensitive voltage and queues readings through short network outages. A Python dashboard plots incoming samples.

## Hardware and software

ESP32 DevKit, LDR, 10 kΩ resistor, PlatformIO, MQTT over TLS, Paho and Matplotlib.

## Working principle

The device takes a median of five readings each second. A 120-sample RAM queue drops the oldest record on overflow. Sequence numbers and boot IDs help the viewer reject repeated messages.

## System design

GPIO34 reads the divider. Equal resistances give a nominal 1.65 V. The broker listens on port 8883. See [provisioning and outage tests](Hardware/commissioning.md) for the certificate and topic settings.

## Results

The offline replay illustrates sequence gaps. Host checks cover queue overflow, replay and session changes. The plotted quantity is divider voltage in millivolts.

![Synthetic light-divider readings in the dashboard](Results/demo.png)

## Project files

[Firmware](Firmware/src/) · [Wiring](Hardware/schematic.svg) · [BOM](Hardware/bom.csv) · [Dashboard](Tools/dashboard.py) · [Build log](Results/build.log)

## How to run

Host tests use Python 3.12 and GCC or Zig 0.14.1. Install PlatformIO for the firmware build. The demo regenerates the synthetic example in Results.

```powershell
python -m pip install -r requirements.txt
python Tools/dashboard.py --demo
python Tests/verify.py
pio run -d Firmware
```

The demo runs offline. For live use, provision over a trusted USB link after reset. Keep credentials and private keys outside Git.

## Validation status and limitations

The LDR has no lux calibration. The replay does not exercise a physical sensor, Wi-Fi outages or a live TLS broker. A reset discards buffered data.

[Automated checks](.github/workflows/checks.yml) · [Tests](Tests/)
