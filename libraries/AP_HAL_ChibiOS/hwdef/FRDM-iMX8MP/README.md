# NXP FRDM-IMX8MPLUS (Cortex-M7)

ArduPilot on the real-time Cortex-M7 core of the NXP i.MX 8M Plus, with Linux
on the four Cortex-A53 cores as the companion computer on the same chip.

**Status: experimental, bring-up.** The ArduPilot bootloader and ArduCopter
run on the M7 and talk on SERIAL0. Tested on the board:

- MAVLink: heartbeat, parameter download (877 parameters), data streams
- firmware upload through the bootloader with `Tools/scripts/uploader.py`,
  and reboot into the bootloader from the firmware (MAVLink command)
- running for 20 minutes next to Linux, with no M7 restart
- A53 writes into the M7's DDR window are dropped by the Resource Domain
  Controller; the M7's timer wake-up latency (4-6 us) did not change with
  all four A53 cores saturating DDR (memtester), measured with the ChibiOS
  RT demo. That loop fits the M7 caches; the flight loop does not.

The hwdef declares an ICM-20948 IMU (with its AK09916 compass) and a BMP280
barometer on ECSPI2, and a NEO-6M GPS on UART3. Tested on hardware (11 Dec
2026, breadboard with flying leads): ArduCopter detects all of them and streams
IMU, compass, barometer and GPS data (u-blox detected, configured to UBX). The
ICM-20948 runs at 1 MHz: on this bus its reads go wrong above 1.5 MHz. There is
no RC input or persistent parameter storage yet.

## PWM outputs

Four motor outputs M1-M4 (SERVO1-4, quad-X order) on J18, plain PWM only (no
DShot, oneshot or serial LEDs). Each i.MX PWM block has one output and a 16-bit
counter on the 24 MHz root clock (1 MHz up to 400 Hz, 8 MHz above it), so every
output is its own RCOutput group. Linux gives up PWM1-PWM3 and the PDM
microphone in `imx8mp-bbz.dts` (the Yocto layer's patch 0006); PWM4 was already
the M7's. The pads have a weak pull-down, so an ESC sees a low line until the
M7 drives it.

| Output | J18 pin | Pad | PWM block | ALT |
|---|---|---|---|---|
| M1 (SERVO1) | 12 | GPIO1_IO01 | PWM1_OUT | 1 |
| M2 (SERVO2) | 28 | GPIO1_IO09 | PWM2_OUT | 2 |
| M3 (SERVO3) | 40 | SAI5_RXC | PWM3_OUT | 2 |
| M4 (SERVO4) | 32 | SAI5_RXFS | PWM4_OUT | 2 |

The driver writes a new duty cycle only when the block's sample FIFO is empty,
so an update reaches the pin within about one period. The 3.3 V pad level may
need a level shifter for ESCs that want 5 V signals; the ESCs need a common
ground with the board.

The board needs its specified 12-20 V USB-PD input on J2 (45 W or more). On
5 V it browns out and resets during boot.

## How it fits together

- The M7 has no flash. U-Boot copies an image into the M7's DDR window and
  starts a small loader in the M7's TCM (`bbz-m7-boot` in the FRDM Yocto
  layer), which starts the image at `0x80100000`.
- The ArduPilot bootloader is the first 128 KB of that image. It waits
  3 seconds for an upload on SERIAL0, then starts the firmware at
  `0x80120000`. An uploaded firmware replaces the one in DDR until the next
  power-off; the next power-on loads the image from the boot partition again.
- A reboot from ArduPilot resets the M7 only (`SRC_M7RCR.SW_M7C_RST`): the
  TCM loader starts again, Linux keeps running.
- WDOG3 resets only the M7. The TCM loader starts it and it can not be
  stopped; bootloader and firmware feed it.
- Linux owns the PLLs, bus clocks and power domains. The port only selects
  the M7 clock root (800 MHz) and requests clock gates for the M7's domain.
- System timer: GPT1 at 1 MHz. Console and MAVLink: UART4.

### Memory map (M7 view)

| Address | Size | Use |
|---|---|---|
| `0x80000000` | 1 MB | TCM loader's DDR check (first 4 KB), otherwise free |
| `0x80100000` | 128 KB | ArduPilot bootloader |
| `0x80120000` | 6.9 MB | firmware ("flash" for the bootloader, 128 KB pages) |
| `0x80800000` | 8 MB - 1 KB | RAM (cached) |
| `0x80FFFC00` | 1 KB | reboot flags (like STM32 RTC backup registers) |
| `0x55000000` | 16 MB | shared with Linux (RPMsg), not cached |

The 16 MB DDR window `0x80000000`-`0x80FFFFFF` is reserved in Linux's device
tree (`no-map`). U-Boot's boot command locks it in the Resource Domain
Controller: the M7 reads and writes it, the A53s can only read it.

## Pins

The hwdef uses STM32-style names for the GPIO banks:
`PA<n>` = GPIO1_IO<n>, `PB<n>` = GPIO2_IO<n>, ..., `PE<n>` = GPIO5_IO<n>.
`hwdef/scripts/MIMX8ML8.py` maps each pin to its IOMUXC registers.

| Function | Pads | Connector |
|---|---|---|
| SERIAL0 (UART4), console and MAVLink | UART4_RXD (PE28), UART4_TXD (PE29) | J19 USB-C, second port of the CH342F (`/dev/ttyACM1` on a PC) |
| SERIAL2 (UART3), GPS NEO-6M (u-blox, auto-detected, starts at 9600) | ECSPI1_MOSI = UART3_TXD (PE7), ECSPI1_SCLK = UART3_RXD (PE6) | J18 pin 8 (TX), pin 10 (RX) |
| SPI2 (ECSPI2) SCLK, MOSI, MISO | ECSPI2_SCLK (PE10), ECSPI2_MOSI (PE11), ECSPI2_MISO (PE12) | J18 pins 23, 19, 21 |
| ICM-20948 chip select (hardware) | ECSPI2_SS0 (PE13), pad mux ALT0 | J18 pin 24 |
| BMP280 chip select (GPIO) | GPIO1_IO11 (PA11) | J18 pin 15 |

The ICM-20948 and the BMP280 use SPI mode 3, 1 MHz while probing and 4 MHz
afterwards (flying leads).

The ICM-20948 chip select is the ECSPI2's own SS0 (`SPIDEV ... HWCS0`), not a
GPIO: GPIO5 is shared with Linux, which drives outputs on lines 13-15, and the
i.MX 8M GPIO block has no atomic set/clear registers, so a Linux
read-modify-write of the bank could undo an M7 chip select change. The
BMP280 chip select stays a GPIO on GPIO1, where Linux has no outputs.

A transfer to a hardware chip select device is one ECSPI burst
(BURST_LENGTH = 8 * n - 1, SS0 low for all of it, SS_POL = 0, SS_CTL = 0,
started with XCH). It is limited to 256 bytes (the 64 word TX FIFO is
preloaded and the RX FIFO takes the whole answer); longer transfers fail.
The ICM-20948 FIFO reads are at most 8 samples of 14 bytes plus the register
byte (113 bytes). `set_chip_select()` fails for such a device, so drivers
that hold the chip select over several transfers (the Invensense FIFO read)
use one combined transfer instead.

The ECSPI asserts SS0 for every 8-bit burst of a GPIO chip select transfer,
too. While a GPIO chip select device (the BMP280) is addressed, the SS0 pad
is therefore muxed as GPIO5_IO13 (direction is never changed, so it is an
input with the pad pull-up) and only muxed to ECSPI2_SS0 for the ICM-20948.

The ECSPI driver (`SPID1`..`SPID3` = ECSPI1..3) is interrupt driven and has no
DMA. Linux must leave ECSPI2, UART3 and the pads above to the M7.
## Building

```
./waf configure --board FRDM-iMX8MP --bootloader
./waf bootloader
./waf configure --board FRDM-iMX8MP
./waf copter
```

`build/FRDM-iMX8MP/bin/arducopter_with_bl.hex` holds bootloader and firmware.
For U-Boot, make a binary of it:

```
arm-none-eabi-objcopy -I ihex -O binary --gap-fill 0xFF arducopter_with_bl.hex m7-app.bin
```

## Uploading firmware

With the bootloader running, upload over J19 like on any ArduPilot board:

```
Tools/scripts/uploader.py --port /dev/ttyACM1 --baud-flightstack 115200 build/FRDM-iMX8MP/bin/arducopter.apj
```

## Loading by hand (U-Boot prompt)

Stop the autoboot countdown first. The M7 window becomes read-only for the
A53s once U-Boot's `bootcmd` has run.

```
loady 0x80100000        # YMODEM m7-app.bin from the PC
                        # (or: fatload mmc ${mmcdev}:${mmcpart} 0x80100000 m7-app.bin)
dcache flush
```

The TCM loader starts the image on its own (or with `j` on the M7 console).
If an older image is still running on the M7, restart the M7 first with
`mw.l 0x3039000c 0xaa`.

## Known issues

- A Linux reboot (A53 only) runs the boot ROM and U-Boot SPL again: DDR is
  initialised again and the M7 core clock root is set back to 200 MHz while
  the M7 keeps running. ArduPilot survives it (MAVLink keeps going) but runs
  at a quarter of its speed afterwards.

## To do

- Persistent parameter storage: RPMsg file service on Linux, or the QSPI NOR.
- RPMsg MAVLink link to Linux (`/dev/ttyRPMSG*`).
- I2C (LPI2C) driver in the ChibiOS port.
- PWM: oneshot and DShot (a DShot output needs the timer to drive the pad by DMA, which the PWM blocks cannot).
- Pad pull settings (`SERIALn_OPTIONS` pull-up/pull-down) through the IOMUXC.
