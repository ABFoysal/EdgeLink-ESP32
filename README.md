# EdgeLink-ESP32
Abul Bashar Foysal · Wi-Fi light monitor with MQTT and a Python viewer

![Synthetic replay](demo.png)

## Sensor
![Electrical connections](schematic.svg)

Power the ESP32 DevKit from USB. The LDR and 10 kΩ resistor form a divider read via ADC1 GPIO34. Output approximates 3300 × 10000/(10000 + Rldr) mV. At Rldr = 10 kΩ expect 1650 mV. C1 and the divider have at most 1 ms time constant. Sample a median of five each second. Divider voltage can clip near the rails and is not a calibrated lux reading.

## Build and connect
Use PlatformIO `pio run` and `pio run -t upload`. Install Python dependencies with `python -m pip install -r requirements.txt`. Provide a TLS broker reachable by DNS with port 8883, a single trusted PEM root CA and separate accounts. Restrict device publish and viewer subscribe to edgelink/mk1/light. The device needs network time for certificate checks. Only use a trusted local USB connection for provisioning. Keep serial logging disabled. Run
```
python provision.py COM4 broker.example.org root.pem
python dashboard.py broker.example.org root.pem
```
Replace port, host and CA path. The console prompts for credentials without echoing passwords. The sketch waits for credentials after each reset. Wi-Fi persistence is disabled. There are no embedded broker secrets. Serial provisioning itself is plaintext and physical access is trusted. A field deployment would require protected persistent provisioning. Use a stable USB power supply and avoid resetting the board after provisioning.

## Data path and failure modes
Each JSON message contains a random boot ID, sequence, uptime ms, millivolts and cumulative dropped samples. RAM holds the latest 120 samples. On overflow the oldest is discarded. The MQTT client reconnects automatically and Wi-Fi retries after 15 s. QoS 1 permits duplicates. The sender advances on acknowledgement and retries after 65 s. The viewer suppresses replay within a boot and keeps 120 points. Use one device per topic. RAM history is lost at reset.

## Verification
Run `zig c++ -nostdlib++ tests/test.cpp -o test.exe` and execute test.exe. Run `python test_dashboard.py` and `python dashboard.py --demo`. No external MQTT connection is used by these tests. For hardware acceptance compare divider voltage with a meter, disconnect the AP for 30 s then 150 s, verify ordered recovery and overflow counts, and repeat using an untrusted CA to confirm no successful TLS connection. Live broker and hardware tests remain outstanding.

## Validation evidence

[Local build log](build.log). This revision has not been tested on physical hardware.

### Dashboard continuity

The viewer drops duplicate and out-of-order records and remembers the last eight retired boot identifiers. A delayed packet from a prior boot cannot displace the current plot while that ID is retained. Sequence wrap is unwrapped on the horizontal axis, and missing sequences interrupt the plotted line. The replay tests cover both cases. One publisher per topic is still required.

## Source checks

Install Python 3.12 or later and a host GCC toolchain or Zig 0.14.1. Install dependencies with `python -m pip install -r requirements.txt`. Run `python verify.py` in this directory. The [GitHub workflow](.github/workflows/checks.yml) runs the same host checks. Hardware verification is separate.
