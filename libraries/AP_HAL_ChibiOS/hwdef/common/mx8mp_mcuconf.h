/*
 * This file is free software: you can redistribute it and/or modify it
 * under the terms of the GNU General Public License as published by the
 * Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This file is distributed in the hope that it will be useful, but
 * WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
 * See the GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License along
 * with this program.  If not, see <http://www.gnu.org/licenses/>.
 */
/*
  ChibiOS driver configuration for the NXP i.MX 8M Plus Cortex-M7
  (os/hal/ports/IMX8M). Linux on the Cortex-A53s owns the PLLs and most
  peripherals; see the port's hal_lld.h.
 */
#pragma once

#define MIMX8MP_MCUCONF

/*
 * HAL driver system settings: M7 root on SYS_PLL1 (800 MHz). Only the M7's
 * own clock root and gates are touched.
 */
#ifndef MX8MP_NO_INIT
#define MX8MP_NO_INIT                       FALSE
#endif
#define MX8MP_M7CLK_MUX                     4U
#define MX8MP_M7CLK                         800000000U

/*
 * ST driver: GPT1, tick-less at 1 MHz (CH_CFG_ST_FREQUENCY in chconf.h).
 */
#define MX8MP_ST_IRQ_PRIORITY               4

/*
 * SERIAL driver: the hwdef generator writes STM32_SERIAL_USE_<UART> for
 * every UART in SERIAL_ORDER.
 */
#if defined(STM32_SERIAL_USE_UART1)
#define MX8MP_SERIAL_USE_UART1              STM32_SERIAL_USE_UART1
#endif
#if defined(STM32_SERIAL_USE_UART2)
#define MX8MP_SERIAL_USE_UART2              STM32_SERIAL_USE_UART2
#endif
#if defined(STM32_SERIAL_USE_UART3)
#define MX8MP_SERIAL_USE_UART3              STM32_SERIAL_USE_UART3
#endif
#if defined(STM32_SERIAL_USE_UART4)
#define MX8MP_SERIAL_USE_UART4              STM32_SERIAL_USE_UART4
#endif
#define MX8MP_SERIAL_UART_IRQ_PRIORITY      12

/*
 * Serial queues: RPMsg messages carry up to 496 bytes each, more than the
 * 256 byte default; there is RAM to spare.
 */
#define SERIAL_BUFFERS_SIZE                 1024

/*
 * RPMsg link to Linux (SDR1, MX8MP_SERIAL_USE_RPMSG1 comes from the hwdef
 * generator): polling thread above the UART threads, like the main loop's.
 */
#define MX8MP_RPMSG_THREAD_PRIORITY         181

/*
 * SPI driver: ECSPI1..3 are SPID1..SPID3. The hwdef generator writes
 * MX8MP_SPI_USE_ECSPI<n> TRUE for every SPI<n> bus of the hwdef (and sets
 * HAL_USE_SPI FALSE when it has no SPIDEV lines). Interrupt driven, no DMA.
 */
#ifndef MX8MP_SPI_USE_ECSPI1
#define MX8MP_SPI_USE_ECSPI1                FALSE
#endif
#ifndef MX8MP_SPI_USE_ECSPI2
#define MX8MP_SPI_USE_ECSPI2                FALSE
#endif
#ifndef MX8MP_SPI_USE_ECSPI3
#define MX8MP_SPI_USE_ECSPI3                FALSE
#endif
#define MX8MP_SPI_IRQ_PRIORITY              10

/*
 * I2C driver: I2C1..I2C4 are I2CD1..I2CD4. The hwdef generator writes
 * MX8MP_I2C_USE_I2C<n> TRUE for every bus of I2C_ORDER (and HAL_USE_I2C is
 * FALSE without any). Interrupt driven, no DMA.
 */
#ifndef MX8MP_I2C_USE_I2C1
#define MX8MP_I2C_USE_I2C1                  FALSE
#endif
#ifndef MX8MP_I2C_USE_I2C2
#define MX8MP_I2C_USE_I2C2                  FALSE
#endif
#ifndef MX8MP_I2C_USE_I2C3
#define MX8MP_I2C_USE_I2C3                  FALSE
#endif
#ifndef MX8MP_I2C_USE_I2C4
#define MX8MP_I2C_USE_I2C4                  FALSE
#endif
#define MX8MP_I2C_IRQ_PRIORITY              10
#if MX8MP_I2C_USE_I2C1 || MX8MP_I2C_USE_I2C2 ||                             \
    MX8MP_I2C_USE_I2C3 || MX8MP_I2C_USE_I2C4
#undef HAL_USE_I2C
#define HAL_USE_I2C                         TRUE
#else
#undef HAL_USE_I2C
#define HAL_USE_I2C                         FALSE
#endif

/*
 * Drivers this port does not have (yet).
 */
#define HAL_USE_ADC                         FALSE
#define HAL_USE_PWM                         FALSE
#define HAL_USE_ICU                         FALSE
#define HAL_USE_CAN                         FALSE
#define HAL_USE_SDC                         FALSE
#define HAL_USE_RTC                         FALSE
#define HAL_USE_WDG                         FALSE
#define HAL_USE_GPT                         FALSE
#define HAL_USE_UART                        FALSE
#define HAL_USE_SIO                         FALSE
#define HAL_USE_USB                         FALSE
#define HAL_USE_SERIAL_USB                  FALSE
#define HAL_USE_EFL                         FALSE
#undef HAL_USE_MAC
#define HAL_USE_MAC                         FALSE

/*
 * ArduPilot's ChibiOS HAL names the core clock after the STM32 RCC.
 */
#define STM32_SYS_CK                        MX8MP_M7CLK
#define STM32_HCLK                          MX8MP_M7CLK
