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
ICM-20948 runs at 1 MHz: on this bus its reads go wrong above 1.5 MHz. There are
no PWM outputs, RC input or persistent parameter storage yet.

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
| I2C bus 0 (I2C3) SCL, SDA: INA260 power monitor at 0x40 | I2C3_SCL (PE18), I2C3_SDA (PE19), pad mux ALT0 + SION | J18 pins 5 (SCL), 3 (SDA), 3.3 V behind a level translator, pull-ups on the board |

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
DMA. Linux must leave ECSPI2, UART3, I2C3 and the pads above to the M7.

### I2C and the battery monitor

The I2C driver (`I2CD1`..`I2CD4` = I2C1..4, ChibiOS `IMX8M/LLD/I2Cv1`) is
interrupt driven (one interrupt per byte) and has no DMA. The M7 starts before
Linux, so the driver enables the I2C3 clock root (24 MHz oscillator) and gate
itself; the SCL divider is picked from the reference manual's IFDR table (the
smallest divider that gives the requested speed or less: 100 kHz = 24 MHz / 240).
Pads: ALT0 with SION and pad control `0x1c2`, like Linux. Bus clearing
(toggling SCL by hand) is not available, the pads are not GPIOs while muxed to
the I2C block.

The INA260 (A0 = A1 = GND, address 0x40) on I2C bus 0 is the default battery
monitor: `HAL_BATT_MONITOR_DEFAULT` 21 (INA2XX), `HAL_BATTMON_INA2XX_BUS` 0,
`HAL_BATTMON_INA2XX_ADDR` 0x40. It reports bus voltage, current and consumed
mAh (`BATT_VOLT_MULT`/`BATT_AMP_PERVLT` do not apply, `BATT_MAX_AMPS` and
`BATT_SHUNT` are ignored for the INA260, it has a 2 mOhm shunt inside).
The WM8962 codec (0x1a) sits on the same I2C3 bus and is unused.
Linux must not use the I2C3 pads or the controller (disable it in the device
tree).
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
- PWM driver in the ChibiOS port.
- I2C: untested on hardware.
- Pad pull settings (`SERIALn_OPTIONS` pull-up/pull-down) through the IOMUXC.
