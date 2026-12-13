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
  watchdog for the NXP i.MX 8M Plus Cortex-M7 (replaces watchdog.c)

  WDOG3 is the M7's own watchdog: with SRC_M7RCR.WDOG3_RST_OPTION = 0 (the
  reset default) a timeout resets only the M7, Linux on the A53s keeps
  running. Its enable bit is write-once: if a bootloader already started
  it, it can only be fed and re-timed. The reset cause and the persistent
  data live in a no-init RAM area that a M7-only reset leaves alone.
 */
#include "hal.h"
#include "watchdog.h"
#include "stm32_util.h"
#include <string.h>

#define WDOG3_BASE  0x302A0000U
#define WDOG_WCR    (*(volatile uint16_t *)(WDOG3_BASE + 0x0U))
#define WDOG_WSR    (*(volatile uint16_t *)(WDOG3_BASE + 0x2U))
#define WDOG_WRSR   (*(volatile uint16_t *)(WDOG3_BASE + 0x4U))
#define WDOG_WMCR   (*(volatile uint16_t *)(WDOG3_BASE + 0x8U))

#define WCR_WDBG    (1U << 1)
#define WCR_WDE     (1U << 2)
#define WCR_SRS     (1U << 4)
#define WCR_WDA     (1U << 5)
#define WRSR_TOUT   (1U << 1)

#define PERSIST_MAGIC 0x4D58384DU   // "MX8M"
#define PERSIST_WORDS 32U

// survives an M7-only reset: DDR is not re-initialised and the C start-up
// code only touches .data and .bss
static struct {
    uint32_t magic;
    uint32_t reset_reason;      // WRSR at the last start
    uint32_t sw_reset;          // set by a software reboot
    uint32_t data[PERSIST_WORDS];
} persist __attribute__((section(".ram0")));

static bool watchdog_enabled;
static uint32_t saved_reason;

void stm32_watchdog_init(void)
{
    uint32_t wt = STM32_WDG_TIMEOUT_MS / 500U;   // 0.5 s steps

    if (wt < 1U) {
        wt = 1U;
    }
    if (wt > 256U) {
        wt = 256U;
    }
    mx8mp_clock_enable(MX8MP_ROOT_WDOG, MX8MP_CCGR_WDOG3);
    WDOG_WMCR = 0;
    WDOG_WCR = (uint16_t)(((wt - 1U) << 8) | WCR_WDA | WCR_SRS | WCR_WDE | WCR_WDBG);
    stm32_watchdog_pat();
    watchdog_enabled = true;
}

bool stm32_watchdog_enabled(void)
{
    return watchdog_enabled;
}

void stm32_watchdog_pat(void)
{
    // with the watchdog off (DISABLE_WATCHDOG) leave WDOG3 alone: its clock
    // may be gated, and an access to a gated peripheral stalls the bus
    if (!watchdog_enabled) {
        return;
    }
    WDOG_WSR = 0x5555U;
    WDOG_WSR = 0xAAAAU;
}

void stm32_watchdog_save_reason(void)
{
    if (persist.magic != PERSIST_MAGIC) {
        memset(&persist, 0, sizeof(persist));
        persist.magic = PERSIST_MAGIC;
    }
    mx8mp_clock_enable(MX8MP_ROOT_WDOG, MX8MP_CCGR_WDOG3);   // WRSR needs the clock
    saved_reason = WDOG_WRSR;
    persist.reset_reason = saved_reason;
}

void stm32_watchdog_clear_reason(void)
{
    persist.sw_reset = 0;
}

bool stm32_was_watchdog_reset(void)
{
    return (saved_reason & WRSR_TOUT) != 0U;
}

bool stm32_was_software_reset(void)
{
    return persist.sw_reset != 0U;
}

void stm32_watchdog_save(const uint32_t *data, uint32_t nwords)
{
    if (nwords > PERSIST_WORDS) {
        nwords = PERSIST_WORDS;
    }
    memcpy(persist.data, data, nwords * sizeof(uint32_t));
}

void stm32_watchdog_load(uint32_t *data, uint32_t nwords)
{
    if (nwords > PERSIST_WORDS) {
        nwords = PERSIST_WORDS;
    }
    memcpy(data, persist.data, nwords * sizeof(uint32_t));
}
