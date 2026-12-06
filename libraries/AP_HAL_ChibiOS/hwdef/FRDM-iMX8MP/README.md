# NXP FRDM-IMX8MPLUS (Cortex-M7)

ArduPilot on the real-time Cortex-M7 core of the NXP i.MX 8M Plus, with Linux
on the four Cortex-A53 cores as the companion computer on the same chip.

**Status: experimental, bring-up.** It builds, and the image layout matches
the loader, but it has not run on hardware yet. There are no sensors, PWM
outputs, RC input or parameter storage yet.

## How it fits together

- The M7 has no flash. A loader on the A53 side copies `arducopter.bin` to
  DDR at `0x80100000` (vector table first). Today that loader is U-Boot plus
  the `bbz-m7-boot` TCM bootloader of the FRDM Yocto layer: U-Boot loads
  `m7-app.bin` from the boot partition and `bbz-m7-boot` starts it.
- Memory: code `0x80100000`-`0x807FFFFF` (7 MB), RAM `0x80800000`-`0x80FFFFFF`
  (8 MB), with the M7 caches on. The RPMsg window `0x55000000` (16 MB) is
  mapped non-cacheable by the MPU.
- Linux owns the PLLs, bus clocks and power domains. The port only selects
  the M7 clock root (800 MHz) and requests clock gates for the M7's domain.
- WDOG3 resets only the M7. Linux keeps running.
- System timer: GPT1 at 1 MHz.

## Pins

The hwdef uses STM32-style names for the GPIO banks:
`PA<n>` = GPIO1_IO<n>, `PB<n>` = GPIO2_IO<n>, ..., `PE<n>` = GPIO5_IO<n>.
`hwdef/scripts/MIMX8ML8.py` maps each pin to its IOMUXC registers.

| Function | Pads | Connector |
|---|---|---|
| SERIAL0 (UART4), console and MAVLink | UART4_RXD (PE28), UART4_TXD (PE29) | J19 USB-C, second port of the CH342F (`/dev/ttyACM1` on a PC) |

## Building

```
./waf configure --board FRDM-iMX8MP
./waf copter
```

## Loading by hand (U-Boot prompt)

```
loady 0x80100000        # YMODEM arducopter.bin from the PC
dcache flush
boot
```

`bbz-m7-boot` then starts the image (`j` on the M7 console, or on its own
with the autostart variant).

## To do

- Persistent parameter storage: RPMsg file service on Linux, or the QSPI NOR.
- RPMsg MAVLink link to Linux (`/dev/ttyRPMSG*`).
- I2C (LPI2C), SPI (ECSPI) and PWM drivers in the ChibiOS port, plus an
  external IMU, barometer and compass.
- Pad pull settings (`SERIALn_OPTIONS` pull-up/pull-down) through the IOMUXC.
