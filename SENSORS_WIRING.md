# STM32F407G-DISC1: GPS, IMU and barometer wiring

Fork-only notes (not for upstream; the upstream copy of the pinout lives in
`libraries/AP_HAL_ChibiOS/hwdef/STM32F407Discovery/README.md`).

## Can the sensors connect directly?

Yes, no level shifters needed, if everything runs at 3.3 V logic.

- STM32F407 I/O is 3.3 V. Most pins are 5 V tolerant (FT) as inputs only, and
  only while the MCU is powered. Do not rely on that: use 3.3 V logic.
- Board power pins: `3V` (from the board LDO, about 3.0 V, limited current;
  enough for the IMU + baro, roughly 5 mA) and `5V` (from USB).
- **NEO-6M (GY-NEO6MV2 type)**: has its own 3.3 V LDO; feed `VCC` from `5V`
  (the 3V pin minus the LDO drop is marginal). Its TX/RX are 3.3 V logic, so
  they go straight to the MCU. Peak current is about 50 mA (more with a cold
  start), which is fine from USB 5V.
- **Adafruit ICM-20948**: `VIN` 3-5 V with on-board regulator and level
  shifting. Feed `VIN` from `3V`, so the logic is 3.3 V on SPI too. The board
  has 10k pull-ups on SCL/SDA only (I2C), harmless in SPI mode.
- **BMP280**: the Adafruit board has an LDO and level shifting (VIN 3-5 V); the
  common purple GY-BMP280-3.3 board has **no** regulator and is 3.3 V only.
  Powering it from `3V` is safe for both.
- SPI needs no pull-ups. Any unused CS lines must not float (the hwdef drives
  PB11/PB12 high).

## Bus choice

| Sensor            | Bus                 | ArduPilot driver                                 |
|-------------------|---------------------|--------------------------------------------------|
| ICM-20948         | SPI2, CS PB12       | `AP_InertialSensor_Invensensev2`                 |
| AK09916 (in IMU)  | IMU aux I2C master  | `AP_Compass_AK09916` (`probe_ICM20948`)          |
| BMP280            | SPI2, CS PB11       | `AP_Baro_BMP280`                                 |
| NEO-6M            | USART3 = SERIAL2    | `AP_GPS_UBLOX` (auto-config to 38400/115200)     |

SPI1 is avoided (on-board LIS3DSH on PA5/PA6/PA7, CS PE3). I2C1 is avoided
(on-board CS43L22 on PB6/PB9, also I2S3 on PA4/PC7/PC10/PC12). PB10/PC3 belong
to the MP45DT02 microphone, PA9-PA12 to USB OTG, PA0 to B1, PD12-PD15 to LEDs,
PA13/PA14 to SWD, PD4/PD5/PC0 to audio reset and USB power switch.
PB11-PB15 and PD8/PD9 are free on the P1 header.

## Wiring

| Sensor pin              | DISC1 pin | Function    |
|-------------------------|-----------|-------------|
| ICM-20948 VIN           | 3V        | power       |
| ICM-20948 GND           | GND       | ground      |
| ICM-20948 SCL           | PB13      | SPI2_SCK    |
| ICM-20948 DO            | PB14      | SPI2_MISO   |
| ICM-20948 SDA           | PB15      | SPI2_MOSI   |
| ICM-20948 CS            | PB12      | chip select |
| BMP280 VIN/VCC          | 3V        | power       |
| BMP280 GND              | GND       | ground      |
| BMP280 SCK/SCL          | PB13      | SPI2_SCK    |
| BMP280 SDO              | PB14      | SPI2_MISO   |
| BMP280 SDI/SDA          | PB15      | SPI2_MOSI   |
| BMP280 CSB/CS           | PB11      | chip select |
| NEO-6M VCC              | 5V        | power       |
| NEO-6M GND              | GND       | ground      |
| NEO-6M TX               | PD9       | USART3_RX   |
| NEO-6M RX               | PD8       | USART3_TX   |

Keep SPI wires short (under about 15 cm) and share GND.

Note: some BMP280 boards hard-wire CSB high (I2C only) or lack an SDO pad
break-out. Such a board cannot use SPI; wire it to I2C instead (would need an
I2C bus and `BARO BMP280 I2C:0:0x76` in the hwdef).

## hwdef changes (branch `sensors-gps-imu-baro`)

```
PB13 SPI2_SCK SPI2
PB14 SPI2_MISO SPI2
PB15 SPI2_MOSI SPI2
PB12 ICM20948_CS CS
PB11 BMP280_CS CS
SPIDEV icm20948 SPI2 DEVID1 ICM20948_CS MODE3 4*MHZ 8*MHZ
SPIDEV bmp280   SPI2 DEVID2 BMP280_CS   MODE3 1*MHZ 8*MHZ
IMU Invensensev2 SPI:icm20948 ROTATION_NONE
COMPASS AK09916:probe_ICM20948 0 ROTATION_NONE
BARO BMP280 SPI:bmp280
define DEFAULT_SERIAL2_PROTOCOL SerialProtocol_GPS
define DEFAULT_SERIAL2_BAUD 38
```

`HAL_BARO_ALLOW_INIT_NO_BARO` is removed, so a missing baro is reported.
DMA: the hwdef script allocates SPI2 DMA (DMA1 streams 3/4); USART3 stays
`NODMA`, which is fine for GPS rates.

## Build and flash

```sh
./waf configure --board STM32F407Discovery
./waf copter
# flash build/STM32F407Discovery/bin/arducopter.apj via the bootloader (README)
```

## Parameters

Defaults already cover most of this; check or set:

- `SERIAL2_PROTOCOL = 5` (GPS), `SERIAL2_BAUD = 38`
- `GPS1_TYPE = 1` (auto) or `2` (u-blox); `GPS_AUTO_CONFIG = 1`
- `COMPASS_ENABLE = 1`, `COMPASS_USE = 1`
- Set `AHRS_ORIENTATION` / `COMPASS_ORIENT` to match how the breakout is
  mounted, then do accel and compass calibration in the GCS.
- Optional on the bench: `ARMING_CHECK` stays default; do not disable checks
  to hide sensor errors.

## Verifying

In the GCS Messages tab after boot expect the IMU, AK09916 and BMP280 to be
detected, `GPS 1: detected u-blox` after a few seconds, and no
`PreArm: ... ` sensor errors once calibrated (GPS fix needs sky view).

## Upstream PR checklist

Upstream reviewers for a new board expect:

- Only the board directory changes (`hwdef.dat`, `hwdef-bl.dat`,
  `README.md`) plus bootloader binaries in a separate commit; commit subjects
  prefixed by subsystem, e.g. `AP_HAL_ChibiOS: STM32F407Discovery: ...` and
  `bootloaders: add STM32F407Discovery`.
- A board README with pinout table, UART mapping, PWM/ADC pins, how to flash.
- A photo of the board (with sensors wired).
- A board ID: this hwdef reuses legacy `TARGET_HW_PX4_DISCOVERY_V1` (99).
  Reviewers may ask for a new ID in `Tools/AP_Bootloader/board_types.txt` via
  its own PR.
- Bench test evidence: GCS/MAVLink messages showing IMU, compass, baro and GPS
  detected; pre-arm checks passing; a short DataFlash `.bin` log (IMU, BARO,
  MAG, GPS messages present).
- `./waf configure --board STM32F407Discovery && ./waf copter` (and plane,
  rover) build cleanly; optionally `Tools/scripts/build_options.py` checks.
- Driver fixes (if any) as separate, subsystem-scoped commits/PRs.
