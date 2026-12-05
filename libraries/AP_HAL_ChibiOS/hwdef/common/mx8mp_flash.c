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

  The M7 has no flash of its own: the firmware is copied into a DDR window
  by the A53 side and persistent storage has to go through Linux. There
  are no pages to erase or program.
 */
#include "flash.h"

uint32_t stm32_flash_getpageaddr(uint32_t page)
{
    (void)page;
    return 0;
}

uint32_t stm32_flash_getpagesize(uint32_t page)
{
    (void)page;
    return 0;
}

uint32_t stm32_flash_getnumpages(void)
{
    return 0;
}

bool stm32_flash_erasepage(uint32_t page)
{
    (void)page;
    return false;
}

bool stm32_flash_write(uint32_t addr, const void *buf, uint32_t count)
{
    (void)addr;
    (void)buf;
    (void)count;
    return false;
}

void stm32_flash_keep_unlocked(bool set)
{
    (void)set;
}

bool stm32_flash_ispageerased(uint32_t page)
{
    (void)page;
    return false;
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
