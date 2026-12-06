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
  board start-up for the NXP i.MX 8M Plus Cortex-M7 (replaces board.c)

  The MPU and the caches are set up by the port's __cpu_init(). Here only
  the M7's clock root and gates are configured (Linux owns the PLLs), and
  the pads listed in hwdef.dat are programmed in the IOMUXC.
 */
#include "hal.h"
#include "board.h"
#include "stm32_util.h"
#include "watchdog.h"
#include <string.h>

#ifndef HAL_IOMUX_TABLE
#define HAL_IOMUX_TABLE
#endif

struct mx8mp_iomux {
    uint16_t mux_off;
    uint8_t  mode;
    uint16_t pad_off;
    uint16_t pad_ctl;
    uint16_t sel_off;
    uint8_t  sel_val;
};

static const struct mx8mp_iomux iomux_table[] = { HAL_IOMUX_TABLE };

#ifndef HAL_GPIO_OUTPUT_TABLE
#define HAL_GPIO_OUTPUT_TABLE
#endif

// GPIO pads driven by the M7 from the start (chip selects and the like)
struct mx8mp_gpio_out {
    mx8mp_gpio_t *port;
    uint8_t pad;
    uint8_t level;
};

// the table ends with a NULL port
static const struct mx8mp_gpio_out gpio_out_table[] = { HAL_GPIO_OUTPUT_TABLE { NULL, 0, 0 } };

/*
  12 byte serial number: the 64 bit unique ID from the OCOTP shadow
  registers (TESTER0/TESTER1), padded with zero. The OCOTP clock gate is
  requested for the M7 by mx8mp_clock_init().
 */
#define OCOTP_BASE      0x30350000U
#define OCOTP_TESTER0   (*(volatile uint32_t *)(OCOTP_BASE + 0x410U))
#define OCOTP_TESTER1   (*(volatile uint32_t *)(OCOTP_BASE + 0x420U))
unsigned char mx8mp_udid[12] __attribute__((aligned(4)));

/*
  runs before .data/.bss are set up: register writes only
 */
void __early_init(void)
{
    mx8mp_clock_init();

    // a TCM bootloader may have left WDOG3 running with a short timeout
    stm32_watchdog_pat();
}

void __late_init(void)
{
    halInit();
    chSysInit();

    stm32_watchdog_save_reason();
#ifndef HAL_BOOTLOADER_BUILD
    stm32_watchdog_clear_reason();
#endif
#if CH_CFG_USE_HEAP == TRUE
    malloc_init();
#endif
}

/*
  called from halInit()
 */
void boardInit(void)
{
    const uint32_t uid[3] = { OCOTP_TESTER0, OCOTP_TESTER1, 0 };
    memcpy(mx8mp_udid, uid, sizeof(mx8mp_udid));

    // initial output levels first, so that a pad never shows a wrong level
    // when it becomes an output below
    for (const struct mx8mp_gpio_out *g = gpio_out_table; g->port != NULL; g++) {
        if (g->level) {
            g->port->DR |= (1U << g->pad);
        } else {
            g->port->DR &= ~(1U << g->pad);
        }
    }
    for (uint32_t i = 0; i < sizeof(iomux_table) / sizeof(iomux_table[0]); i++) {
        const struct mx8mp_iomux *m = &iomux_table[i];
        mx8mp_iomuxc_set(m->mux_off, m->mode, m->pad_off, m->pad_ctl,
                         m->sel_off, m->sel_val);
    }
    for (const struct mx8mp_gpio_out *g = gpio_out_table; g->port != NULL; g++) {
        g->port->GDIR |= (1U << g->pad);
    }
    HAL_BOARD_INIT_HOOK_CALL
}

/*
  Fault record for the A53 side. A fault handler that loops forever leaves the
  M7 dead with interrupts blocked, and nothing on Linux can tell why. Instead
  the handlers call this: it writes the stacked context and the fault status
  registers into shared memory, which is not cached on the M7 and which Linux
  can read (devmem2 0x550FF200), and restarts the M7 alone through the System
  Reset Controller, so the flight controller comes back within seconds.

  Layout (32-bit words at 0x550FF200, 68 bytes):
   [0]  magic "FLT1" (0x31544C46), written last: valid only when set
   [1]  IPSR: exception number (3 HardFault, 4 MemManage, 5 BusFault,
        6 UsageFault), or 0xFFFF for chSysHalt()/panic
   [2]  CFSR   [3] HFSR   [4] BFAR   [5] MMFAR
   [6]  stacked PC  [7] stacked LR  [8] stacked xPSR
        (for 0xFFFF: [6] = caller of the halt hook, [7] = 0, [8] = 0)
   [9]  EXC_RETURN (0 for halt)
   [10..11] first 8 chars of the thread name (zero padded, may not end in NUL)
   [12] number of faults recorded since the record was last cleared
   [13..16] first 16 chars of the chSysHalt() reason string (zero padded;
        empty for CPU faults)
  Linux clears word 0 after reading to rearm the counter.
 */
#define MX8MP_FAULT_RECORD ((volatile uint32_t *)0x550FF200U)
#define MX8MP_FAULT_MAGIC  0x31544C46U   /* "FLT1" */
#define MX8MP_FAULT_IPSR_HALT 0xFFFFU

static void __attribute__((noreturn)) mx8mp_fault_write(uint32_t ipsr, uint32_t pc, uint32_t lr, uint32_t xpsr,
                              uint32_t exc_return, const char *reason)
{
    volatile uint32_t *r = MX8MP_FAULT_RECORD;
    const uint32_t count = (r[0] == MX8MP_FAULT_MAGIC) ? r[12] + 1U : 1U;
    char name[8] = {0};
    char why[16] = {0};
#if CH_CFG_USE_REGISTRY
    thread_t *tp = chThdGetSelfX();
    if (tp != NULL) {
        const char *n = chRegGetThreadNameX(tp);
        if (n != NULL) {
            strncpy(name, n, sizeof(name));
        }
    }
#endif
    if (reason != NULL) {
        strncpy(why, reason, sizeof(why));
    }
    r[0] = 0;
    r[1] = ipsr;
    r[2] = SCB->CFSR;
    r[3] = SCB->HFSR;
    r[4] = SCB->BFAR;
    r[5] = SCB->MMFAR;
    r[6] = pc;
    r[7] = lr;
    r[8] = xpsr;
    r[9] = exc_return;
    memcpy((void *)&r[10], name, sizeof(name));
    r[12] = count;
    memcpy((void *)&r[13], why, sizeof(why));
    __DSB();
    r[0] = MX8MP_FAULT_MAGIC;
    __DSB();
    NVIC_SystemReset();
    for (;;) {
    }
}

void mx8mp_fault_reset(uint32_t exc_return) __attribute__((noreturn));
void mx8mp_fault_reset(uint32_t exc_return)
{
    /* bit 2 of EXC_RETURN: the frame is on the process stack (thread mode) */
    const uint32_t *frame = (exc_return & 4U) ? (const uint32_t *)__get_PSP()
                                              : (const uint32_t *)__get_MSP();
    mx8mp_fault_write(__get_IPSR(), frame[6], frame[5], frame[7], exc_return, NULL);
}

/*
  chSysHalt() (ChibiOS assertion, port halts, AP_HAL::panic in the bootloader)
  ends in an endless loop with interrupts off: record it and reset too.
  Called from CH_CFG_SYSTEM_HALT_HOOK.
 */
void mx8mp_halt_reset(const char *reason) __attribute__((noreturn));
void mx8mp_halt_reset(const char *reason)
{
    mx8mp_fault_write(MX8MP_FAULT_IPSR_HALT, (uint32_t)__builtin_return_address(0),
                      0, 0, 0, reason);
}
