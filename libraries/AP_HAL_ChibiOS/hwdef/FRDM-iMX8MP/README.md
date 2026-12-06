# NXP FRDM-IMX8MPLUS (Cortex-M7)

ArduPilot on the real-time Cortex-M7 core of the NXP i.MX 8M Plus, with Linux
on the four Cortex-A53 cores as the companion computer on the same chip.

**Status: experimental, bring-up.** ArduCopter boots on the M7 and talks
MAVLink on SERIAL0 (heartbeat, parameter download, data streams), also while
Linux boots and runs on the A53s. With no IMU connected it stays in the
"Config Error: INS" state, as expected. There are no sensors, PWM outputs,
RC input or persistent parameter storage yet.

The board needs its specified 12-20 V USB-PD input on J2 (45 W or more). On
5 V it browns out and resets during boot.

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

Stop the autoboot countdown first. The M7 window becomes read-only for the
A53s once U-Boot's `bootcmd` has run.

```
loady 0x80100000        # YMODEM arducopter.bin from the PC
                        # (or: fatload mmc ${mmcdev}:${mmcpart} 0x80100000 arducopter.bin)
dcache flush
```

With the autostart variant of `bbz-m7-boot`, the raw image starts on its own
(or with `j` on the M7 console). The older `bbz-m7-boot` only starts images
that carry its 16-byte "BPPA" header {magic, size, stack, entry}. For a test
you can write that header over the first four vector-table words, because
ChibiOS sets VTOR itself:

```
mw.l 0x80100000 0x41505042; mw.l 0x80100004 <size>
mw.l 0x80100008 <word 0 of the image>; mw.l 0x8010000c <word 1 of the image>
dcache flush
```

Then press `j` on the M7 console, and `boot` on the U-Boot console to start
Linux next to it.

## To do

- Persistent parameter storage: RPMsg file service on Linux, or the QSPI NOR.
- RPMsg MAVLink link to Linux (`/dev/ttyRPMSG*`).
- I2C (LPI2C), SPI (ECSPI) and PWM drivers in the ChibiOS port, plus an
  external IMU, barometer and compass.
- Pad pull settings (`SERIALn_OPTIONS` pull-up/pull-down) through the IOMUXC.
