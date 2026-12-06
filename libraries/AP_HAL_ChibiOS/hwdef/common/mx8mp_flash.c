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
  flash API for the NXP i.MX 8M Plus Cortex-M7 (replaces flash.c)

  The M7 has no flash of its own. Its "flash" is the DDR window that U-Boot
  loads the firmware into (MX8MP_FLASH_BASE, BOARD_FLASH_SIZE KB), split
  into 128 KB pages so the bootloader can keep the first one and program
  the rest like STM32 flash: erasing fills a page with 0xFF and writing
  copies the data. Every change is written back from the data cache, so
  the next stage (or the instruction fetch after a jump) sees it in DDR.

  The window is lost on power-off. A firmware uploaded through the
  bootloader lasts until then; the one in the Linux boot partition is
  loaded again at the next power-on.
 */
#include "hal.h"
#include "flash.h"
#include <string.h>

#define MX8MP_FLASH_PAGE_SIZE   (128U * 1024U)
#define MX8MP_FLASH_NUM_PAGES   ((BOARD_FLASH_SIZE * 1024U) / MX8MP_FLASH_PAGE_SIZE)

static void clean_dcache(uint32_t addr, uint32_t len)
{
    const uint32_t start = addr & ~31U;
    SCB_CleanDCache_by_Addr((uint32_t *)start, (int32_t)((addr + len) - start));
}

uint32_t stm32_flash_getpageaddr(uint32_t page)
{
    if (page >= MX8MP_FLASH_NUM_PAGES) {
        return 0;
    }
    return MX8MP_FLASH_BASE + page * MX8MP_FLASH_PAGE_SIZE;
}

uint32_t stm32_flash_getpagesize(uint32_t page)
{
    (void)page;
    return MX8MP_FLASH_PAGE_SIZE;
}

uint32_t stm32_flash_getnumpages(void)
{
    return MX8MP_FLASH_NUM_PAGES;
}

bool stm32_flash_erasepage(uint32_t page)
{
    const uint32_t addr = stm32_flash_getpageaddr(page);
    if (addr == 0) {
        return false;
    }
    memset((void *)addr, 0xFF, MX8MP_FLASH_PAGE_SIZE);
    clean_dcache(addr, MX8MP_FLASH_PAGE_SIZE);
    return true;
}

bool stm32_flash_write(uint32_t addr, const void *buf, uint32_t count)
{
    const uint32_t end = MX8MP_FLASH_BASE + MX8MP_FLASH_NUM_PAGES * MX8MP_FLASH_PAGE_SIZE;
    if (addr < MX8MP_FLASH_BASE || count > end - addr) {
        return false;
    }
    memcpy((void *)addr, buf, count);
    clean_dcache(addr, count);
    return memcmp((const void *)addr, buf, count) == 0;
}

void stm32_flash_keep_unlocked(bool set)
{
    (void)set;
}

bool stm32_flash_ispageerased(uint32_t page)
{
    const uint32_t addr = stm32_flash_getpageaddr(page);
    if (addr == 0) {
        return false;
    }
    const uint32_t *p = (const uint32_t *)addr;
    for (uint32_t i = 0; i < MX8MP_FLASH_PAGE_SIZE / 4U; i++) {
        if (p[i] != 0xFFFFFFFFU) {
            return false;
        }
    }
    return true;
}

void stm32_flash_protect_flash(bool bootloader, bool protect)
{
    (void)bootloader;
    (void)protect;
}

void stm32_flash_unprotect_flash(void)
{
}

void stm32_flash_set_NRST_MODE(uint8_t nrst_mode)
{
    (void)nrst_mode;
}

#ifndef HAL_BOOTLOADER_BUILD
bool stm32_flash_recent_erase(void)
{
    return false;
}
#endif
