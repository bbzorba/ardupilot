#!/usr/bin/env python
'''
NXP i.MX 8M Plus (MIMX8ML8), Cortex-M7 real-time core.

The M7 shares the SoC with Linux on the Cortex-A53 cluster. It has no flash:
the firmware is copied to a DDR window by a loader on the A53 side and runs
from there with the M7 caches on. Pin names follow the GPIO banks, with
letters for the bank numbers so the usual hwdef syntax works:

    PA<n> = GPIO1_IO<n>, PB<n> = GPIO2_IO<n>, ... PE<n> = GPIO5_IO<n>

AltFunction_map gives the IOMUXC ALT mode of a pad for a peripheral function,
IOMUX_map the IOMUXC mux and pad control register offsets of each GPIO's pad,
and IOMUX_daisy the input select (daisy chain) register and value an input
function needs when several pads can feed it.
'''

# additional build information for ChibiOS
build = {
    "CHIBIOS_STARTUP_MK"  : "os/common/startup/ARMCMx/compilers/GCC/mk/startup_mimx8ml8.mk",
    "CHIBIOS_PLATFORM_MK" : "os/hal/ports/IMX8M/MIMX8MP/platform.mk"
    }

# MCU parameters
mcu = {
    # the image is linked to and executed from this DDR address (bbz-m7-boot
    # application slot, vector table first)
    'FLASH_BASE' : 0x80100000,

    # ram map, as list of (address, size-kb, flags)
    # flags of 1 means DMA-capable
    # flags of 2 means faster memory for CPU intensive work
    # the last KB of the window (0x80FFFC00) is kept out of the RAM map: it
    # holds the reboot flags shared by the bootloader and the firmware,
    # like the RTC backup registers of an STM32
    'RAM_MAP' : [
        (0x80800000, 8191, 1), # DDR window, cached (MPU)
    ],

    'EXPECTED_CLOCK' : 800000000,

    # this MCU has M7 instructions and hardware double precision
    'CORTEX'    : 'cortex-m7',
    'CPU_FLAGS' : '-mcpu=cortex-m7 -mfpu=fpv5-d16 -mfloat-abi=hard',

    'DEFINES' : {
        'HAL_HAVE_HARDWARE_DOUBLE' : '1',
        'MX8MP' : '1',
        # one PWM output per timer block, no timer DMA (RCOutput: no DShot, no serial LEDs)
        'HAL_PWM_NO_TIMER_DMA' : '1',
        'HAL_USE_HW_RNG' : 'FALSE',
        'MX8MP_FLASH_BASE' : '0x80100000U',
        'MX8MP_BKP_BASE' : '0x80FFFC00U',
    }
}

pincount = {
    'A': 32,
    'B': 32,
    'C': 32,
    'D': 32,
    'E': 32,
}

# no DMA engine is used by this port (SDMA belongs to Linux)
DMA_Map = None

# pin:function -> IOMUXC ALT mode (generated from NuttX arch/arm/src/mx8mp/hardware/mx8mp_pinmux.h)
AltFunction_map = {
    "PA1:PWM1_OUT" : 1,
    "PA8:PWM1_OUT" : 2,
    "PA9:PWM2_OUT" : 2,
    "PA10:PWM3_OUT" : 2,
    "PA11:PWM2_OUT" : 2,
    "PA13:PWM2_OUT" : 5,
    "PA14:PWM3_OUT" : 5,
    "PA15:PWM4_OUT" : 5,
    "PB0:I2C5_SCL" : 3,
    "PB0:UART1_RX" : 4,
    "PB0:UART1_TX" : 4,
    "PB1:I2C5_SDA" : 3,
    "PB1:UART1_RX" : 4,
    "PB1:UART1_TX" : 4,
    "PB2:I2C6_SCL" : 3,
    "PB2:UART1_CTS" : 4,
    "PB2:UART1_RTS" : 4,
    "PB3:I2C6_SDA" : 3,
    "PB3:UART1_CTS" : 4,
    "PB3:UART1_RTS" : 4,
    "PB4:I2C4_SCL" : 3,
    "PB4:UART2_RX" : 4,
    "PB4:UART2_TX" : 4,
    "PB5:I2C4_SDA" : 3,
    "PB5:UART2_RX" : 4,
    "PB5:UART2_TX" : 4,
    "PB6:I2C1_SCL" : 3,
    "PB6:UART2_CTS" : 4,
    "PB6:UART2_RTS" : 4,
    "PB7:I2C1_SDA" : 3,
    "PB7:UART2_CTS" : 4,
    "PB7:UART2_RTS" : 4,
    "PB8:I2C2_SCL" : 3,
    "PB8:UART3_RX" : 4,
    "PB8:UART3_TX" : 4,
    "PB9:I2C2_SDA" : 3,
    "PB9:UART3_RX" : 4,
    "PB9:UART3_TX" : 4,
    "PB10:I2C3_SCL" : 3,
    "PB10:UART3_CTS" : 4,
    "PB10:UART3_RTS" : 4,
    "PB11:I2C3_SDA" : 3,
    "PB11:UART3_CTS" : 4,
    "PB11:UART3_RTS" : 4,
    "PB13:SPI2_SCK" : 2,
    "PB13:UART4_RX" : 3,
    "PB13:UART4_TX" : 3,
    "PB14:SPI2_MOSI" : 2,
    "PB14:UART4_RX" : 3,
    "PB14:UART4_TX" : 3,
    "PB15:I2C4_SDA" : 2,
    "PB15:UART2_RX" : 3,
    "PB15:UART2_TX" : 3,
    "PB16:I2C4_SCL" : 2,
    "PB16:UART2_RX" : 3,
    "PB16:UART2_TX" : 3,
    "PB17:SPI2_CS" : 2,
    "PB18:SPI2_MISO" : 2,
    "PC0:UART3_RX" : 4,
    "PC0:UART3_TX" : 4,
    "PC1:UART3_RX" : 4,
    "PC1:UART3_TX" : 4,
    "PC2:I2C4_SCL" : 4,
    "PC3:I2C4_SDA" : 4,
    "PC4:I2C3_SDA" : 4,
    "PC5:UART4_RX" : 4,
    "PC5:UART4_TX" : 4,
    "PC6:UART4_RX" : 4,
    "PC6:UART4_TX" : 4,
    "PC7:UART4_RX" : 4,
    "PC7:UART4_TX" : 4,
    "PC8:I2C4_SDA" : 4,
    "PC8:UART4_CTS" : 3,
    "PC8:UART4_RTS" : 3,
    "PC9:UART4_CTS" : 3,
    "PC9:UART4_RTS" : 3,
    "PC14:I2C3_SCL" : 4,
    "PC15:UART4_RX" : 4,
    "PC15:UART4_TX" : 4,
    "PC16:I2C3_SCL" : 4,
    "PC17:I2C3_SDA" : 4,
    "PC18:I2C4_SCL" : 4,
    "PC19:I2C6_SCL" : 3,
    "PC19:PWM4_OUT" : 2,
    "PC20:I2C6_SDA" : 3,
    "PC20:PWM3_OUT" : 2,
    "PC21:I2C5_SCL" : 3,
    "PC21:PWM2_OUT" : 2,
    "PC22:CAN1_TX" : 6,
    "PC23:CAN1_RX" : 6,
    "PC24:CAN2_TX" : 6,
    "PC25:CAN2_RX" : 6,
    "PC25:I2C5_SDA" : 3,
    "PC25:PWM1_OUT" : 2,
    "PC26:CAN1_TX" : 4,
    "PC26:I2C5_SCL" : 3,
    "PC27:CAN1_RX" : 4,
    "PC27:I2C5_SDA" : 3,
    "PC28:CAN2_TX" : 4,
    "PC28:I2C6_SCL" : 3,
    "PC29:CAN2_RX" : 4,
    "PC29:I2C6_SDA" : 3,
    "PD21:UART1_RX" : 4,
    "PD21:UART1_TX" : 4,
    "PD22:CAN1_TX" : 3,
    "PD22:UART1_RX" : 4,
    "PD22:UART1_TX" : 4,
    "PD23:UART1_CTS" : 4,
    "PD23:UART1_RTS" : 4,
    "PD24:UART1_CTS" : 4,
    "PD24:UART1_RTS" : 4,
    "PD25:CAN1_RX" : 3,
    "PD26:CAN2_TX" : 3,
    "PD27:CAN2_RX" : 3,
    "PD29:GPT1_CLK" : 3,
    "PD29:UART2_CTS" : 4,
    "PD29:UART2_RTS" : 4,
    "PD30:UART2_CTS" : 4,
    "PD30:UART2_RTS" : 4,
    "PD31:UART2_RX" : 4,
    "PD31:UART2_TX" : 4,
    "PE0:GPT1_CAPTURE1" : 3,
    "PE0:UART2_RX" : 4,
    "PE0:UART2_TX" : 4,
    "PE1:GPT1_CAPTURE2" : 3,
    "PE2:PWM4_OUT" : 1,
    "PE3:CAN1_TX" : 4,
    "PE3:GPT1_COMPARE1" : 3,
    "PE3:I2C5_SCL" : 2,
    "PE3:PWM3_OUT" : 1,
    "PE4:CAN1_RX" : 4,
    "PE4:GPT1_COMPARE2" : 3,
    "PE4:I2C5_SDA" : 2,
    "PE4:PWM2_OUT" : 1,
    "PE5:GPT1_COMPARE3" : 3,
    "PE5:PWM1_OUT" : 1,
    "PE6:I2C1_SCL" : 2,
    "PE6:SPI1_SCK" : 0,
    "PE6:UART3_RX" : 1,
    "PE6:UART3_TX" : 1,
    "PE7:I2C1_SDA" : 2,
    "PE7:SPI1_MOSI" : 0,
    "PE7:UART3_RX" : 1,
    "PE7:UART3_TX" : 1,
    "PE8:I2C2_SCL" : 2,
    "PE8:SPI1_MISO" : 0,
    "PE8:UART3_CTS" : 1,
    "PE8:UART3_RTS" : 1,
    "PE9:I2C2_SDA" : 2,
    "PE9:SPI1_CS" : 0,
    "PE9:UART3_CTS" : 1,
    "PE9:UART3_RTS" : 1,
    "PE10:I2C3_SCL" : 2,
    "PE10:SPI2_SCK" : 0,
    "PE10:UART4_RX" : 1,
    "PE10:UART4_TX" : 1,
    "PE11:I2C3_SDA" : 2,
    "PE11:SPI2_MOSI" : 0,
    "PE11:UART4_RX" : 1,
    "PE11:UART4_TX" : 1,
    "PE12:I2C4_SCL" : 2,
    "PE12:SPI2_MISO" : 0,
    "PE12:UART4_CTS" : 1,
    "PE12:UART4_RTS" : 1,
    "PE13:I2C4_SDA" : 2,
    "PE13:SPI2_CS" : 0,
    "PE13:UART4_CTS" : 1,
    "PE13:UART4_RTS" : 1,
    "PE14:I2C1_SCL" : 0,
    "PE14:SPI1_SCK" : 3,
    "PE15:I2C1_SDA" : 0,
    "PE15:SPI1_MOSI" : 3,
    "PE16:I2C2_SCL" : 0,
    "PE16:SPI1_MISO" : 3,
    "PE17:I2C2_SDA" : 0,
    "PE17:SPI1_CS" : 3,
    "PE18:GPT2_CLK" : 2,
    "PE18:I2C3_SCL" : 0,
    "PE18:PWM4_OUT" : 1,
    "PE18:SPI2_SCK" : 3,
    "PE19:GPT3_CLK" : 2,
    "PE19:I2C3_SDA" : 0,
    "PE19:PWM3_OUT" : 1,
    "PE19:SPI2_MOSI" : 3,
    "PE20:I2C4_SCL" : 0,
    "PE20:PWM2_OUT" : 1,
    "PE20:SPI2_MISO" : 3,
    "PE21:I2C4_SDA" : 0,
    "PE21:PWM1_OUT" : 1,
    "PE21:SPI2_CS" : 3,
    "PE22:SPI3_SCK" : 1,
    "PE22:UART1_RX" : 0,
    "PE22:UART1_TX" : 0,
    "PE23:SPI3_MOSI" : 1,
    "PE23:UART1_RX" : 0,
    "PE23:UART1_TX" : 0,
    "PE24:GPT1_COMPARE3" : 3,
    "PE24:SPI3_MISO" : 1,
    "PE24:UART2_RX" : 0,
    "PE24:UART2_TX" : 0,
    "PE25:GPT1_COMPARE2" : 3,
    "PE25:SPI3_CS" : 1,
    "PE25:UART2_RX" : 0,
    "PE25:UART2_TX" : 0,
    "PE26:CAN2_TX" : 4,
    "PE26:GPT1_CAPTURE2" : 3,
    "PE26:UART1_CTS" : 1,
    "PE26:UART1_RTS" : 1,
    "PE26:UART3_RX" : 0,
    "PE26:UART3_TX" : 0,
    "PE27:CAN2_RX" : 4,
    "PE27:GPT1_CLK" : 3,
    "PE27:UART1_CTS" : 1,
    "PE27:UART1_RTS" : 1,
    "PE27:UART3_RX" : 0,
    "PE27:UART3_TX" : 0,
    "PE28:GPT1_COMPARE1" : 3,
    "PE28:I2C6_SCL" : 4,
    "PE28:UART2_CTS" : 1,
    "PE28:UART2_RTS" : 1,
    "PE28:UART4_RX" : 0,
    "PE28:UART4_TX" : 0,
    "PE29:GPT1_CAPTURE1" : 3,
    "PE29:I2C6_SDA" : 4,
    "PE29:UART2_CTS" : 1,
    "PE29:UART2_RTS" : 1,
    "PE29:UART4_RX" : 0,
    "PE29:UART4_TX" : 0,
}

# IOMUXC ALT mode of the GPIO function where it is not ALT5: the GPIO1_IO00..15 pads have their
# GPIO at ALT0 (imx8mp-pinfunc.h); every other pad has it at ALT5
IOMUX_gpio_alt = {"PA%u" % n: 0 for n in range(16)}

# GPIO -> (IOMUXC mux register offset, pad control register offset)
IOMUX_map = {
    "PA0" : (0x014, 0x274),   # GPIO1_IO00
    "PA1" : (0x018, 0x278),   # GPIO1_IO01
    "PA2" : (0x01C, 0x27C),   # GPIO1_IO02
    "PA3" : (0x020, 0x280),   # GPIO1_IO03
    "PA4" : (0x024, 0x284),   # GPIO1_IO04
    "PA5" : (0x028, 0x288),   # GPIO1_IO05
    "PA6" : (0x02C, 0x28C),   # GPIO1_IO06
    "PA7" : (0x030, 0x290),   # GPIO1_IO07
    "PA8" : (0x034, 0x294),   # GPIO1_IO08
    "PA9" : (0x038, 0x298),   # GPIO1_IO09
    "PA10" : (0x03C, 0x29C),   # GPIO1_IO10
    "PA11" : (0x040, 0x2A0),   # GPIO1_IO11
    "PA12" : (0x044, 0x2A4),   # GPIO1_IO12
    "PA13" : (0x048, 0x2A8),   # GPIO1_IO13
    "PA14" : (0x04C, 0x2AC),   # GPIO1_IO14
    "PA15" : (0x050, 0x2B0),   # GPIO1_IO15
    "PA16" : (0x054, 0x2B4),   # ENET_MDC
    "PA17" : (0x058, 0x2B8),   # ENET_MDIO
    "PA18" : (0x05C, 0x2BC),   # ENET_TD3
    "PA19" : (0x060, 0x2C0),   # ENET_TD2
    "PA20" : (0x064, 0x2C4),   # ENET_TD1
    "PA21" : (0x068, 0x2C8),   # ENET_TD0
    "PA22" : (0x06C, 0x2CC),   # ENET_TX_CTL
    "PA23" : (0x070, 0x2D0),   # ENET_TXC
    "PA24" : (0x074, 0x2D4),   # ENET_RX_CTL
    "PA25" : (0x078, 0x2D8),   # ENET_RXC
    "PA26" : (0x07C, 0x2DC),   # ENET_RD0
    "PA27" : (0x080, 0x2E0),   # ENET_RD1
    "PA28" : (0x084, 0x2E4),   # ENET_RD2
    "PA29" : (0x088, 0x2E8),   # ENET_RD3
    "PB0" : (0x08C, 0x2EC),   # SD1_CLK
    "PB1" : (0x090, 0x2F0),   # SD1_CMD
    "PB2" : (0x094, 0x2F4),   # SD1_DATA0
    "PB3" : (0x098, 0x2F8),   # SD1_DATA1
    "PB4" : (0x09C, 0x2FC),   # SD1_DATA2
    "PB5" : (0x0A0, 0x300),   # SD1_DATA3
    "PB6" : (0x0A4, 0x304),   # SD1_DATA4
    "PB7" : (0x0A8, 0x308),   # SD1_DATA5
    "PB8" : (0x0AC, 0x30C),   # SD1_DATA6
    "PB9" : (0x0B0, 0x310),   # SD1_DATA7
    "PB10" : (0x0B4, 0x314),   # SD1_RESET_B
    "PB11" : (0x0B8, 0x318),   # SD1_STROBE
    "PB12" : (0x0BC, 0x31C),   # SD2_CD_B
    "PB13" : (0x0C0, 0x320),   # SD2_CLK
    "PB14" : (0x0C4, 0x324),   # SD2_CMD
    "PB15" : (0x0C8, 0x328),   # SD2_DATA0
    "PB16" : (0x0CC, 0x32C),   # SD2_DATA1
    "PB17" : (0x0D0, 0x330),   # SD2_DATA2
    "PB18" : (0x0D4, 0x334),   # SD2_DATA3
    "PB19" : (0x0D8, 0x338),   # SD2_RESET_B
    "PB20" : (0x0DC, 0x33C),   # SD2_WP
    "PC0" : (0x0E0, 0x340),   # NAND_ALE
    "PC1" : (0x0E4, 0x344),   # NAND_CE0_B
    "PC2" : (0x0E8, 0x348),   # NAND_CE1_B
    "PC3" : (0x0EC, 0x34C),   # NAND_CE2_B
    "PC4" : (0x0F0, 0x350),   # NAND_CE3_B
    "PC5" : (0x0F4, 0x354),   # NAND_CLE
    "PC6" : (0x0F8, 0x358),   # NAND_DATA00
    "PC7" : (0x0FC, 0x35C),   # NAND_DATA01
    "PC8" : (0x100, 0x360),   # NAND_DATA02
    "PC9" : (0x104, 0x364),   # NAND_DATA03
    "PC10" : (0x108, 0x368),   # NAND_DATA04
    "PC11" : (0x10C, 0x36C),   # NAND_DATA05
    "PC12" : (0x110, 0x370),   # NAND_DATA06
    "PC13" : (0x114, 0x374),   # NAND_DATA07
    "PC14" : (0x118, 0x378),   # NAND_DQS
    "PC15" : (0x11C, 0x37C),   # NAND_RE_B
    "PC16" : (0x120, 0x380),   # NAND_READY_B
    "PC17" : (0x124, 0x384),   # NAND_WE_B
    "PC18" : (0x128, 0x388),   # NAND_WP_B
    "PC19" : (0x12C, 0x38C),   # SAI5_RXFS
    "PC20" : (0x130, 0x390),   # SAI5_RXC
    "PC21" : (0x134, 0x394),   # SAI5_RXD0
    "PC22" : (0x138, 0x398),   # SAI5_RXD1
    "PC23" : (0x13C, 0x39C),   # SAI5_RXD2
    "PC24" : (0x140, 0x3A0),   # SAI5_RXD3
    "PC25" : (0x144, 0x3A4),   # SAI5_MCLK
    "PC26" : (0x240, 0x4A0),   # HDMI_DDC_SCL
    "PC27" : (0x244, 0x4A4),   # HDMI_DDC_SDA
    "PC28" : (0x248, 0x4A8),   # HDMI_CEC
    "PC29" : (0x24C, 0x4AC),   # HDMI_HPD
    "PD0" : (0x148, 0x3A8),   # SAI1_RXFS
    "PD1" : (0x14C, 0x3AC),   # SAI1_RXC
    "PD2" : (0x150, 0x3B0),   # SAI1_RXD0
    "PD3" : (0x154, 0x3B4),   # SAI1_RXD1
    "PD4" : (0x158, 0x3B8),   # SAI1_RXD2
    "PD5" : (0x15C, 0x3BC),   # SAI1_RXD3
    "PD6" : (0x160, 0x3C0),   # SAI1_RXD4
    "PD7" : (0x164, 0x3C4),   # SAI1_RXD5
    "PD8" : (0x168, 0x3C8),   # SAI1_RXD6
    "PD9" : (0x16C, 0x3CC),   # SAI1_RXD7
    "PD10" : (0x170, 0x3D0),   # SAI1_TXFS
    "PD11" : (0x174, 0x3D4),   # SAI1_TXC
    "PD12" : (0x178, 0x3D8),   # SAI1_TXD0
    "PD13" : (0x17C, 0x3DC),   # SAI1_TXD1
    "PD14" : (0x180, 0x3E0),   # SAI1_TXD2
    "PD15" : (0x184, 0x3E4),   # SAI1_TXD3
    "PD16" : (0x188, 0x3E8),   # SAI1_TXD4
    "PD17" : (0x18C, 0x3EC),   # SAI1_TXD5
    "PD18" : (0x190, 0x3F0),   # SAI1_TXD6
    "PD19" : (0x194, 0x3F4),   # SAI1_TXD7
    "PD20" : (0x198, 0x3F8),   # SAI1_MCLK
    "PD21" : (0x19C, 0x3FC),   # SAI2_RXFS
    "PD22" : (0x1A0, 0x400),   # SAI2_RXC
    "PD23" : (0x1A4, 0x404),   # SAI2_RXD0
    "PD24" : (0x1A8, 0x408),   # SAI2_TXFS
    "PD25" : (0x1AC, 0x40C),   # SAI2_TXC
    "PD26" : (0x1B0, 0x410),   # SAI2_TXD0
    "PD27" : (0x1B4, 0x414),   # SAI2_MCLK
    "PD28" : (0x1B8, 0x418),   # SAI3_RXFS
    "PD29" : (0x1BC, 0x41C),   # SAI3_RXC
    "PD30" : (0x1C0, 0x420),   # SAI3_RXD
    "PD31" : (0x1C4, 0x424),   # SAI3_TXFS
    "PE0" : (0x1C8, 0x428),   # SAI3_TXC
    "PE1" : (0x1CC, 0x42C),   # SAI3_TXD
    "PE2" : (0x1D0, 0x430),   # SAI3_MCLK
    "PE3" : (0x1D4, 0x434),   # SPDIF_TX
    "PE4" : (0x1D8, 0x438),   # SPDIF_RX
    "PE5" : (0x1DC, 0x43C),   # SPDIF_EXT_CLK
    "PE6" : (0x1E0, 0x440),   # ECSPI1_SCLK
    "PE7" : (0x1E4, 0x444),   # ECSPI1_MOSI
    "PE8" : (0x1E8, 0x448),   # ECSPI1_MISO
    "PE9" : (0x1EC, 0x44C),   # ECSPI1_SS0
    "PE10" : (0x1F0, 0x450),   # ECSPI2_SCLK
    "PE11" : (0x1F4, 0x454),   # ECSPI2_MOSI
    "PE12" : (0x1F8, 0x458),   # ECSPI2_MISO
    "PE13" : (0x1FC, 0x45C),   # ECSPI2_SS0
    "PE14" : (0x200, 0x460),   # I2C1_SCL
    "PE15" : (0x204, 0x464),   # I2C1_SDA
    "PE16" : (0x208, 0x468),   # I2C2_SCL
    "PE17" : (0x20C, 0x46C),   # I2C2_SDA
    "PE18" : (0x210, 0x470),   # I2C3_SCL
    "PE19" : (0x214, 0x474),   # I2C3_SDA
    "PE20" : (0x218, 0x478),   # I2C4_SCL
    "PE21" : (0x21C, 0x47C),   # I2C4_SDA
    "PE22" : (0x220, 0x480),   # UART1_RXD
    "PE23" : (0x224, 0x484),   # UART1_TXD
    "PE24" : (0x228, 0x488),   # UART2_RXD
    "PE25" : (0x22C, 0x48C),   # UART2_TXD
    "PE26" : (0x230, 0x490),   # UART3_RXD
    "PE27" : (0x234, 0x494),   # UART3_TXD
    "PE28" : (0x238, 0x498),   # UART4_RXD
    "PE29" : (0x23C, 0x49C),   # UART4_TXD
}

# pin:function -> (input select register offset, value), for inputs that need it
IOMUX_daisy = {
    "PB0:I2C5_SCL" : (0x5C4, 0x0),
    "PB0:UART1_RX" : (0x5E8, 0x0),
    "PB1:I2C5_SDA" : (0x5C8, 0x0),
    "PB1:UART1_RX" : (0x5E8, 0x1),
    "PB2:I2C6_SCL" : (0x5CC, 0x0),
    "PB2:UART1_RTS" : (0x5E4, 0x0),
    "PB3:I2C6_SDA" : (0x5D0, 0x0),
    "PB3:UART1_RTS" : (0x5E4, 0x1),
    "PB4:I2C4_SCL" : (0x5BC, 0x0),
    "PB4:UART2_RX" : (0x5F0, 0x0),
    "PB5:I2C4_SDA" : (0x5C0, 0x0),
    "PB5:UART2_RX" : (0x5F0, 0x1),
    "PB6:I2C1_SCL" : (0x5A4, 0x0),
    "PB6:UART2_RTS" : (0x5EC, 0x0),
    "PB7:I2C1_SDA" : (0x5A8, 0x0),
    "PB7:UART2_RTS" : (0x5EC, 0x1),
    "PB8:I2C2_SCL" : (0x5AC, 0x0),
    "PB8:UART3_RX" : (0x5F8, 0x0),
    "PB9:I2C2_SDA" : (0x5B0, 0x0),
    "PB9:UART3_RX" : (0x5F8, 0x1),
    "PB10:I2C3_SCL" : (0x5B4, 0x0),
    "PB10:UART3_RTS" : (0x5F4, 0x0),
    "PB11:I2C3_SDA" : (0x5B8, 0x0),
    "PB11:UART3_RTS" : (0x5F4, 0x1),
    "PB13:SPI2_SCK" : (0x568, 0x0),
    "PB13:UART4_RX" : (0x600, 0x0),
    "PB14:SPI2_MOSI" : (0x570, 0x0),
    "PB14:UART4_RX" : (0x600, 0x1),
    "PB15:I2C4_SDA" : (0x5C0, 0x1),
    "PB15:UART2_RX" : (0x5F0, 0x2),
    "PB16:I2C4_SCL" : (0x5BC, 0x1),
    "PB16:UART2_RX" : (0x5F0, 0x3),
    "PB17:SPI2_CS" : (0x574, 0x0),
    "PB18:SPI2_MISO" : (0x56C, 0x0),
    "PC0:UART3_RX" : (0x5F8, 0x2),
    "PC1:UART3_RX" : (0x5F8, 0x3),
    "PC2:I2C4_SCL" : (0x5BC, 0x2),
    "PC3:I2C4_SDA" : (0x5C0, 0x2),
    "PC4:I2C3_SDA" : (0x5B8, 0x1),
    "PC5:UART4_RX" : (0x600, 0x2),
    "PC6:UART4_RX" : (0x600, 0x3),
    "PC7:UART4_RX" : (0x600, 0x4),
    "PC8:I2C4_SDA" : (0x5C0, 0x3),
    "PC8:UART4_RTS" : (0x5FC, 0x0),
    "PC9:UART4_RTS" : (0x5FC, 0x1),
    "PC14:I2C3_SCL" : (0x5B4, 0x1),
    "PC15:UART4_RX" : (0x600, 0x5),
    "PC16:I2C3_SCL" : (0x5B4, 0x2),
    "PC17:I2C3_SDA" : (0x5B8, 0x2),
    "PC18:I2C4_SCL" : (0x5BC, 0x3),
    "PC19:I2C6_SCL" : (0x5CC, 0x1),
    "PC20:I2C6_SDA" : (0x5D0, 0x1),
    "PC21:I2C5_SCL" : (0x5C4, 0x1),
    "PC23:CAN1_RX" : (0x54C, 0x0),
    "PC25:CAN2_RX" : (0x550, 0x0),
    "PC25:I2C5_SDA" : (0x5C8, 0x1),
    "PC26:I2C5_SCL" : (0x5C4, 0x3),
    "PC27:CAN1_RX" : (0x54C, 0x3),
    "PC27:I2C5_SDA" : (0x5C8, 0x3),
    "PC28:I2C6_SCL" : (0x5CC, 0x3),
    "PC29:CAN2_RX" : (0x550, 0x3),
    "PC29:I2C6_SDA" : (0x5D0, 0x3),
    "PD21:UART1_RX" : (0x5E8, 0x2),
    "PD22:UART1_RX" : (0x5E8, 0x3),
    "PD23:UART1_RTS" : (0x5E4, 0x2),
    "PD24:UART1_RTS" : (0x5E4, 0x3),
    "PD25:CAN1_RX" : (0x54C, 0x1),
    "PD27:CAN2_RX" : (0x550, 0x1),
    "PD29:GPT1_CLK" : (0x59C, 0x0),
    "PD29:UART2_RTS" : (0x5EC, 0x2),
    "PD30:UART2_RTS" : (0x5EC, 0x3),
    "PD31:UART2_RX" : (0x5F0, 0x4),
    "PE0:GPT1_CAPTURE1" : (0x594, 0x0),
    "PE0:UART2_RX" : (0x5F0, 0x5),
    "PE1:GPT1_CAPTURE2" : (0x598, 0x0),
    "PE3:I2C5_SCL" : (0x5C4, 0x2),
    "PE4:CAN1_RX" : (0x54C, 0x2),
    "PE4:I2C5_SDA" : (0x5C8, 0x2),
    "PE6:I2C1_SCL" : (0x5A4, 0x1),
    "PE6:SPI1_SCK" : (0x558, 0x0),
    "PE6:UART3_RX" : (0x5F8, 0x4),
    "PE7:I2C1_SDA" : (0x5A8, 0x1),
    "PE7:SPI1_MOSI" : (0x560, 0x0),
    "PE7:UART3_RX" : (0x5F8, 0x5),
    "PE8:I2C2_SCL" : (0x5AC, 0x1),
    "PE8:SPI1_MISO" : (0x55C, 0x0),
    "PE8:UART3_RTS" : (0x5F4, 0x2),
    "PE9:I2C2_SDA" : (0x5B0, 0x1),
    "PE9:SPI1_CS" : (0x564, 0x0),
    "PE9:UART3_RTS" : (0x5F4, 0x3),
    "PE10:I2C3_SCL" : (0x5B4, 0x3),
    "PE10:SPI2_SCK" : (0x568, 0x1),
    "PE10:UART4_RX" : (0x600, 0x6),
    "PE11:I2C3_SDA" : (0x5B8, 0x3),
    "PE11:SPI2_MOSI" : (0x570, 0x1),
    "PE11:UART4_RX" : (0x600, 0x7),
    "PE12:I2C4_SCL" : (0x5BC, 0x4),
    "PE12:SPI2_MISO" : (0x56C, 0x1),
    "PE12:UART4_RTS" : (0x5FC, 0x2),
    "PE13:I2C4_SDA" : (0x5C0, 0x4),
    "PE13:SPI2_CS" : (0x574, 0x1),
    "PE13:UART4_RTS" : (0x5FC, 0x3),
    "PE14:I2C1_SCL" : (0x5A4, 0x2),
    "PE14:SPI1_SCK" : (0x558, 0x1),
    "PE15:I2C1_SDA" : (0x5A8, 0x2),
    "PE15:SPI1_MOSI" : (0x560, 0x1),
    "PE16:I2C2_SCL" : (0x5AC, 0x2),
    "PE16:SPI1_MISO" : (0x55C, 0x1),
    "PE17:I2C2_SDA" : (0x5B0, 0x2),
    "PE17:SPI1_CS" : (0x564, 0x1),
    "PE18:I2C3_SCL" : (0x5B4, 0x4),
    "PE18:SPI2_SCK" : (0x568, 0x2),
    "PE19:I2C3_SDA" : (0x5B8, 0x4),
    "PE19:SPI2_MOSI" : (0x570, 0x2),
    "PE20:I2C4_SCL" : (0x5BC, 0x5),
    "PE20:SPI2_MISO" : (0x56C, 0x2),
    "PE21:I2C4_SDA" : (0x5C0, 0x5),
    "PE21:SPI2_CS" : (0x574, 0x2),
    "PE22:UART1_RX" : (0x5E8, 0x4),
    "PE23:UART1_RX" : (0x5E8, 0x5),
    "PE24:UART2_RX" : (0x5F0, 0x6),
    "PE25:UART2_RX" : (0x5F0, 0x7),
    "PE26:GPT1_CAPTURE2" : (0x598, 0x1),
    "PE26:UART1_RTS" : (0x5E4, 0x4),
    "PE26:UART3_RX" : (0x5F8, 0x6),
    "PE27:CAN2_RX" : (0x550, 0x2),
    "PE27:GPT1_CLK" : (0x59C, 0x1),
    "PE27:UART1_RTS" : (0x5E4, 0x5),
    "PE27:UART3_RX" : (0x5F8, 0x7),
    "PE28:I2C6_SCL" : (0x5CC, 0x2),
    "PE28:UART2_RTS" : (0x5EC, 0x4),
    "PE28:UART4_RX" : (0x600, 0x8),
    "PE29:GPT1_CAPTURE1" : (0x594, 0x1),
    "PE29:I2C6_SDA" : (0x5D0, 0x2),
    "PE29:UART2_RTS" : (0x5EC, 0x5),
    "PE29:UART4_RX" : (0x600, 0x9),
}

ADC1_map = {
}
