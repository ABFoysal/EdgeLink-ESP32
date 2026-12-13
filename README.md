# EdgeLink-ESP32 · Buffered light monitoring

A light-dependent resistor produces a voltage that an ESP32 samples and buffers for transmission when a network connection is available.

**ESP32 · PlatformIO · MQTT · Python**

![USB-powered development board with a 3.3 V divider and ADC1 input.](Hardware/schematic.svg)

*USB-powered development board with a 3.3 V divider and ADC1 input.*

## Results

Host tests cover queue wrap, ordering, overflow and median filtering. The offline viewer breaks the trace when records are missing and rejects replayed samples.

![Synthetic dashboard replay. The vertical axis represents divider voltage, not illuminance.](Results/demo.png)

*Synthetic dashboard replay. The vertical axis represents divider voltage, not illuminance.*

![Device and dashboard architecture for a live connection.](Images/signal-path.svg)

*Device and dashboard architecture for a live connection.*

## Key specifications

| Parameter | Design basis |
|---|---|
| Input | GPIO34, 10 kΩ fixed resistor, 100 nF capacitor |
| Sample | Median of five readings each second |
| Queue | 120 records in RAM |
| Transport | MQTT QoS 1 over TLS, port 8883 |

## Working principle

The ideal divider output is 3.3 × 10 kΩ / (10 kΩ + R_LDR). Equal resistances give 1.65 V. The ideal range approaches 0–3.3 V but the ADC may clip near the rails. The buffer drops its oldest item on overflow and a reset clears the queue.

## Engineering files

[Firmware](Firmware/src/) · [Wiring](Hardware/schematic.svg) · [BOM](Hardware/bom.csv) · [Dashboard](Tools/dashboard.py) · [Build log](Results/build.log)

[Build configuration](Firmware/platformio.ini) · [Host tests](Tests/) · [provisioning and outage tests](Hardware/commissioning.md)

[Reproduction instructions](Docs/reproduce.md) · [Automated checks](.github/workflows/checks.yml)

## Verification and limitations

The ESP32 build and offline checks passed. No lux calibration, live broker test or measured Wi-Fi power budget is available. Keep broker credentials and keys outside Git.
