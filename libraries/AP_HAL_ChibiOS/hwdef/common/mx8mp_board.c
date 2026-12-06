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
