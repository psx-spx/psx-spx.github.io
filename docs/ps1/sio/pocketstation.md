#   Pocketstation
[Pocketstation Overview](#pocketstation-overview)<br/>
[Pocketstation I/O Map](#pocketstation-io-map)<br/>
[Pocketstation Official Sony Register Names](#pocketstation-official-sony-register-names)<br/>
[Pocketstation Memory Map](#pocketstation-memory-map)<br/>
[Pocketstation IO Video and Audio](#pocketstation-io-video-and-audio)<br/>
[Pocketstation IO Interrupts and Buttons](#pocketstation-io-interrupts-and-buttons)<br/>
[Pocketstation IO Timers and Real-Time Clock](#pocketstation-io-timers-and-real-time-clock)<br/>
[Pocketstation IO Infrared](#pocketstation-io-infrared)<br/>
[Pocketstation IO Memory-Control](#pocketstation-io-memory-control)<br/>
[Pocketstation IO Communication Ports](#pocketstation-io-communication-ports)<br/>
[Pocketstation IO Power Control](#pocketstation-io-power-control)<br/>
[Pocketstation Official Sony Kernel and SWI Reference](#pocketstation-official-sony-kernel-and-swi-reference)<br/>
[Pocketstation SWI Function Summary](#pocketstation-swi-function-summary)<br/>
[Pocketstation SWI Misc Functions](#pocketstation-swi-misc-functions)<br/>
[Pocketstation SWI Communication Functions](#pocketstation-swi-communication-functions)<br/>
[Pocketstation SWI Execute Functions](#pocketstation-swi-execute-functions)<br/>
[Pocketstation SWI Date/Time/Alarm Functions](#pocketstation-swi-datetimealarm-functions)<br/>
[Pocketstation SWI Flash Functions](#pocketstation-swi-flash-functions)<br/>
[Pocketstation SWI Useless Functions](#pocketstation-swi-useless-functions)<br/>
[Pocketstation BU Command Summary](#pocketstation-bu-command-summary)<br/>
[Pocketstation BU Standard Memory Card Commands](#pocketstation-bu-standard-memory-card-commands)<br/>
[Pocketstation BU Basic Pocketstation Commands](#pocketstation-bu-basic-pocketstation-commands)<br/>
[Pocketstation BU Custom Pocketstation Commands](#pocketstation-bu-custom-pocketstation-commands)<br/>
[Pocketstation File Header/Icons](#pocketstation-file-headericons)<br/>
[Pocketstation File Images](#pocketstation-file-images)<br/>
[Pocketstation XBOO Cable](#pocketstation-xboo-cable)<br/>



##   Pocketstation Overview
#### Sony's Pocketstation (SCPH-4000) (1998)
The Pocketstation is a memory card with built-in LCD screen and buttons. Aside
from storing data, it can also be used as a miniature handheld console.<br/>

```
  CPU        ARM7TDMI (32bit RISC Processor) (variable clock, max 7.995MHz)
  Memory     2Kbytes SRAM (battery backed), 16Kbytes BIOS ROM, 128Kbytes FLASH
  Display    32x32 pixel LCD (black and white) (without any grayscales)
  Sound      Mini Speaker "(12bit PCM) x 1 unit" / "8bit PCM with 12bit range"
  Controls   5 input buttons, plus 1 reset button
  Infrared   Bi-directional (IrDA based)
  Connector  Playstation memory card interface
  RTC        Battery backed Real-Time Clock with time/date function
  Supply     CR2032 Battery (3VDC) (used in handheld mode, and for SRAM/RTC)
    _________
   / _______ \
  | |       | |
  | |  LCD  | |                                __
  | |_______| |                Side Views     | _|
  |\_________/|                               || <-------- Button Cover
  |   O       |          (Closed)      (Open) ||
  | O   O   O |    ____________          _____||  .------- Reset Button
  |   O       |   | LCD  \____ |        | LCD \|__|_
  |___________|   |___________||        |___________| <--- Memory card plug
```

#### The RTC Problem
The main problem of the Pocketstation seems to be that it tends to reset the
RTC to 1st January 1999 with time 00:00:00 whenever possible.<br/>
The BIOS contains many RTC-reset functions, buttons, flags, communication
commands, parameters, exceptions, sounds, and animations. It seems as if Sony
actually wanted the Time/Date to be destroyed as often as possible.<br/>
The only possible reason for doing this is that the clock hardware is so
inaccurate that Sony must have decided to hide the problem in software, by
erasing the RTC values before the user could notice time inaccuracies.<br/>

#### CPU Specs
For details on the ARM7TDMI CPU's opcodes and exceptions, check GBATEK at,<br/>
<http://problemkaputt.de/gbatek.htm> (or .txt)<br/>
The GBA uses an ARM7TDMI CPU, too.<br/>

Thanks to Exophase, Orion, Fezzik, Dr.Hell for Pocketstation info.<br/>



##   Pocketstation I/O Map
#### Memory and Memory-Control Registers
```
  00000000h RAM        (2KB RAM) (first 512 bytes reserved for kernel)
  02000000h FLASH1     Flash ROM (virtual file-mapped addresses in this region)
  04000000h BIOS_ROM      Kernel and GUI (16KB)
  06000000h F_CTRL        Control of Flash ROM
  06000004h F_STAT        Flash Remap Status (R)
  06000008h F_BANK_FLG    FLASH virtual bank mapping enable flags(16 bits)(R/W)
  0600000Ch F_WAIT1       waitstates...?
  06000010h F_WAIT2       Flash Control (waitstate, write enable, busy flag) (R/W)
  06000100h F_BANK_VAL    FLASH virtual bank mapping addresses (16 words) (R/W)
  06000300h F_EXTRA       Extra FLASH (256 bytes, including below F_SN, F_CAL)
  06000300h F_SN_LO       Extra FLASH Serial Number LSBs (nocash: 6BE7h)
  06000302h F_SN_HI       Extra FLASH Serial Number MSBs (nocash: 426Ch)
  06000304h F_?           Extra FLASH Unknown ?          (nocash: 05CAh)
  06000306h F_UNUSED1     Extra FLASH Unused halfword    (nocash: FFFFh)
  06000308h F_CAL         Extra FLASH LCD Calibration    (nocash: 001Ah)
  0600030Ah F_UNUSED2     Extra FLASH Unused halfword    (nocash: FFFFh)
  0600030Ch F_?           Extra FLASH Unknown ?          (nocash: 0010h)
  0600030Eh F_UNUSED3     Extra FLASH Unused halfword    (nocash: FFFFh)
  06000310h F_UNUSED4     Extra FLASH (310..3FFh) (FFFFh-filled or mostly zero)
  08000000h FLASH2        Flash ROM (128KB) (physical addresses in this region)
  08002A54h F_KEY1        Flash Unlock Address 1 (W)
  080055AAh F_KEY2        Flash Unlock Address 2 (W)
```
#### Interrupts and Timers
```
  0A000000h INT_LATCH     Interrupt hold (R)
  0A000004h INT_INPUT     Interrupt Status (R)
  0A000008h INT_MASK_READ Read Interrupt Mask (R)
  0A000008h INT_MASK_SET  Set Interrupt Mask (W)
  0A00000Ch INT_MASK_CLR  Clear Interrupt Mask (W)
  0A000010h INT_ACK       Clear Interrupt hold (W)
  0A800000h T0_RELOAD     Timer 0 Maximum value
  0A800004h T0_COUNT      Timer 0 Current value
  0A800008h T0_MODE       Timer 0 Mode
  0A800010h T1_RELOAD     Timer 1 Maximum value
  0A800014h T1_COUNT      Timer 1 Current value
  0A800018h T1_MODE       Timer 1 Mode
  0A800020h T2_RELOAD     Timer 2 Maximum value
  0A800024h T2_COUNT      Timer 2 Current value
  0A800028h T2_MODE       Timer 2 Mode
  0B000000h CLK_MODE      Clock control (CPU and Timer Speed) (R/W)
  0B000004h CLK_STOP      Clock stop (Sleep Mode)
  0B800000h RTC_MODE      RTC Mode
  0B800004h RTC_ADJUST    RTC Adjust
  0B800008h RTC_TIME      RTC Time (R)
  0B80000Ch RTC_DATE      RTC Date (R)
```
#### Communication Ports, Audio/Video
```
  0C000000h COM_MODE      Com Mode
  0C000004h COM_STAT1     Com Status Register 1 (byte transferred, /SEL level)
  0C000008h COM_DATA      Com RX Data (R) and TX Data (W)
  0C000010h COM_CTRL1     Com Control Register 1
  0C000014h COM_STAT2     Com Status Register 2 (Bit0=Ready)
  0C000018h COM_CTRL2     Com Control Register 2
  0C800000h IRDA_MODE     Infrared Control (R/W)
  0C800004h IRDA_DATA     Infrared TX Data
  0C80000Ch IRDA_MISC     Infrared Unknown/Reserved
  0D000000h LCD_MODE      Video Control (R/W)
  0D000004h LCD_CAL       Video Calibration (?)
  0D000100h LCD_VRAM      Video RAM (80h bytes; 32x32bit) (R/W)
  0D800000h IOP_CTRL      IOP control
  0D800004h IOP_STAT      Reads as zero (R)
  0D800004h IOP_STOP      Set IOP_DATA bits (W)
  0D800008h IOP_START     Clear IOP_DATA bits (W)
  0D80000Ch IOP_DATA      Read IOP bits (R) (not used by bios)
  0D800010h DAC_CTRL      DAC Control (R/W)
  0D800014h DAC_DATA      DAC data
  0D800020h BATT_CTRL     Battery Monitor Control
```
BIOS and FLASH can be read only in 16bit and 32bit units (not 8bit).<br/>
Upon reset, BIOS ROM is mirrored to address 00000000h (instead of RAM).<br/>
See the official register names below for which I/O ports are (R), (W), or (R/W).<br/>
I/O ports are usually accessed at 32bit width. Some ports are occasionally
accessed at 16bit width instead. The F\_SN registers are a special case: they
seem to require 16bit access (not 32bit).<br/>

#### Memory Access Time
Memory Access Time for Opcode Fetch:<br/>
```
  WRAM        1 cycle (for ARM and THUMB)
  FLASH       2 cycles (for ARM), or 1 cycle (for THUMB)
  BIOS        2 cycles (for ARM), or 1 cycle (for THUMB), same as FLASH
```
Memory Access Time for Data Read/Write:<br/>
```
  WRAM (and some F_xxx ports)                    1 cycle
  VIRT/PHYS/XTRA_FLASH, BIOS, VRAM, I/O          2 cycles
```
For data access, it doesn't matter if the access is 8bit, 16bit, or 32bit. This
is unlike opcode fetch, where 16bit/thumb can be faster than 32bit/arm. There
seem to be no timing differences for sequential/non-sequential access.<br/>
Additional memory waitstates can be added via F\_WAIT2, and maybe also via
F\_WAIT1.<br/>

#### Invalid/Unused Memory Locations
```
  00000800h-00FFFFFFh  Mirrors of 00000000h-000007FFh (2K RAM)
  01000000h-01FFFFFFh  Invalid (read causes data abort) (unused 16MB area)
  020xxxxxh-0201FFFFh  Invalid (read causes data abort) (disabled FLASH banks)
  02020000h-02FFFFFFh  Invalid (read causes data abort) (no Virt FLASH mirrors)
  03000000h-03FFFFFFh  Invalid (read causes data abort) (unused 16MB area)
  04004000h-04FFFFFFh  Mirrors of 04000000h-04003FFFh (16K BIOS)
  05000000h-05FFFFFFh  Invalid (read causes data abort)
  06000014h-060000FFh  No register (reads zero, keeps no written value) (F_xxx)
  06000140h-060002FFh  No register (reads zero, keeps no written value) (F_xxx)
  06000400h-06FFFFFFh  No register (reads zero, keeps no written value) (F_xxx)
  07000000h-07FFFFFFh  Invalid (read causes data abort) (unused 16MB area)
  08020000h-08FFFFFFh  Mirrors of 08000000h-0801FFFFh (128K Physical FLASH)
  09000000h-09FFFFFFh  Invalid (read causes data abort) (unused 16MB area)
  0A00000Ch-0A7FFFFFh  Mirrors of 0A000008h-0A00000Bh (INT_MASK_READ) (I_xxx)
  0A80000Ch            Mirror of 0A800000h-0A800003h (T0_RELOAD) (T0_xxx)
  0A80001Ch            Mirror of 0A800000h-0A800003h (T0_RELOAD) (T1_xxx)
  0A80002Ch            Mirror of 0A800000h-0A800003h (T0_RELOAD) (T2_xxx)
  0A800030h-0AFFFFFFh  Mirrors of 0A800000h-0A800003h (T0_RELOAD) (T_xxx)
  0B000004h-0B7FFFFFh  Mirrors of 0B000000h-0B000003h (CLK_MODE) (CLK_xxx)
  0B800010h-0BFFFFFFh  Mirrors of 0B800008h-0B80000Bh (RTC_TIME)
  0C00000Ch-0C00000Fh  Reads 00000002h during a card transfer (COM_xxx)
  0C00001Ch-0C7FFFFFh  Reads 00000002h during a card transfer, as 0C00000Ch (COM_xxx)
  0C800008h-0CFFFFFFh  Mirrors of 0C800000h-0C800007h (IRDA_MODE, IRDA_DATA)
  0D000008h-0D0000FFh  No register (reads last word read from LCD_VRAM) (LCD_xxx)
  0D000180h-0D7FFFFFh  No register (reads last word read from LCD_VRAM) (LCD_xxx)
  0D800018h            Reads zero, at least while DAC_CTRL is zero (DAC_xxx)
  0D80001Ch            Reads zero, at least while DAC_CTRL is zero (DAC_xxx)
  0D800024h-0DFFFFFFh  No register (reads zero, keeps no written value) (BATT_xxx)
  0E000000h-FFFFFFFFh  Invalid (read causes data abort) (unused 3872MB area)
```

#### Unsupported 8bit Reads
```
  02000000h-0201FFFFh VIRT_FLASH   ;\
  04000000h-04FFFFFFh BIOS_ROM     ; "garbage_byte" (see below)
  06000300h-060003FFh EXTRA_FLASH  ;
  08000000h-08FFFFFFh PHYS_FLASH   ;/
  0A800001h-0AFFFFFFh Timer area, odd addresses (with A0=1) mirror to 0A800001h
  0B800001h-0BFFFFFFh RTC area, odd addresses (with A0=1) mirror to ...?
```

#### Unsupported 16bit Reads
```
  0B800002h-0BFFFFFEh RTC area, odd addresses (with A1=1) mirror to 0B80000Ah
```
For example, BU Command 5Bh with FUNC 01h sends memory by 16bit reads. So for
RTC\_DATE, it returns the upper halfword of RTC\_TIME in bit16-31. Use FUNC 00h to
get the date.<br/>

#### garbage\_byte (for unsupported 8bit reads)
The "garbage\_byte" depends on the LSBs of the read address, prefetched opcodes,
and recent data fetches:<br/>
```
  garbage_word = (prefetch OR (ramdata AND FFFFFFD0h))
  garbage_byte = (garbage_word shr (8*(addr and 3))) AND FFh
```
For ARM code, the "prefetch" is the 2nd next opcode after the LDRB:<br/>
```
  prefetch.bit0-31  = [curr_arm_opcode_addr+8]    ;-eg. from arm LDRB
```
For THUMB code, the "prefetch" is the 2nd next opcode after the LDRB, combined
with the most recent ARM opcode prefetch. It doesn't matter if the 2nd next
opcode is word-aligned or not. The ARM prefetch comes eg. from the BX opcode
that switched from ARM to THUMB mode, and may get changed on interrupts:<br/>
```
  prefetch.bit0-15  = [recent_arm_opcode_addr+8]  ;-eg. from arm BX to thumb
  prefetch.bit16-31 = [curr_thumb_opcode_addr+4]  ;-eg. from thumb LDRB
```
The "ramdata" is related to the most recent RAM read, eg. from POP or LDR
opcodes that have read data from RAM. Writes to RAM, and literal pool reads
from FLASH, don't affect it:<br/>
```
  ramdata.bit0-31   = [recent_ram_read_addr]      ;-eg. from LDR/POP from RAM
```
There might be more, unknown things that affect the garbage. Examples are
opcode fetches from RAM instead of FLASH, partial 8bit/16bit data reads from
RAM, reads from I/O areas, the current CPU clock speed, or unpredictable things
like temperature.<br/>
Note: The garbage\_byte is "used" by the pocketstation "Rockman" series games.<br/>



##   Pocketstation Official Sony Register Names
The register descriptions above are the community reverse-engineered view. Sony's
official *PDA Hardware Specification* (Developer Reference v2.2, November 1998)
documents the same registers under canonical names, with reset values and
bit-field names. The tables below cross-reference the official names against the
addresses and the informal names used above, resolving several formerly-unknown
registers. Bit fields are listed LSB-first.<br/>

#### Memory and Flash control

| Address | Official name | Access | Reset | Informal name | Bit fields |
|---|---|---|---|---|---|
| 06000000h | REGRemap | R/W | 0 | F_CTRL | 0 GENREM (1=after-remap, RAM over ROM vectors), 1 FLASHVIR (1=enable virtual flash) |
| 06000004h | FLASHREMAPStatus | R | 0 | F_STAT | 0 MULTIPLE, 1 NOACTIVE, 2 DABORT, 3 FABORT (auto-clears on read) |
| 06000008h | FLASHACTIVEBlocks | R/W | 0 | F_BANK_FLG | 0..15 IS0..IS15 (1=physical block mapped into virtual region) |
| 06000010h | FLASHDataController | R/W | 14h | F_WAIT2 | 0 ENPRG, 1 LOCK, 2 BUSY (R), 3 STDBY, 4 WAIT, 5 LOADPAGE, 6 LOADSGN |
| 06000100h-0600013Ch | FLASHVIRTUALAddr0..15 | R/W | 0 | F_BANK_VAL | 0..3 VIRTUALADDR (virtual base = 02000000h + VIRTUALADDR&lt;&lt;13) |

The reverse-engineered F\_WAIT1 (0600000Ch) is not present in the official register
list. FLASHDataController.BUSY (bit2) flags flash-write completion, and WAIT (bit4)
inserts one wait cycle for flash access at the 8MHz system clock.<br/>

#### Interrupt controller

| Address | Official name | Access | Informal name | Function |
|---|---|---|---|---|
| 0A000000h | INTStatus | R | INT_LATCH | Latched-and-masked interrupt status |
| 0A000004h | INTRawStatus | R | INT_INPUT | Raw interrupt signal levels |
| 0A000008h | INTEnableSet | R/W | INT_MASK_SET / INT_MASK_READ | Write 1=enable; read=current mask |
| 0A00000Ch | INTEnableReset | W | INT_MASK_CLR | Write 1=disable interrupt |
| 0A000010h | INTSourceClear | W | INT_ACK | Write 1=clear interrupt source |

All five registers share one bit layout (interrupt "source numbers"):<br/>
```
  Bit  Symbol   Vector  Type           Source
  0    EXT0IRQ  IRQ     Level          Enter / Fire button
  1    EXT1IRQ  IRQ     Level          Right button
  2    EXT2IRQ  IRQ     Level          Left button
  3    EXT3IRQ  IRQ     Level          Down button
  4    EXT4IRQ  IRQ     Level          Up button
  5    EXT5IRQ  IRQ     Level          Unused
  6    SPIIRQ   FIQ     Positive edge  Synchronous Serial Comms (PSX COM port)
  7    TC0IRQ   IRQ     Positive edge  Timer 0
  8    TC1IRQ   IRQ     Positive edge  Timer 1
  9    RTCIRQ   IRQ     Positive edge  Real-time clock
  10   VOLIRQ   IRQ     Positive edge  Low-voltage detection
  11   BATIRQ   IRQ     Double edge    PS interface power line (docking)
  12   IFIRQ    IRQ     Double edge    Infrared Communications module
  13   TC2FIQ   FIQ     Positive edge  Timer 2
```
Docking (BATIRQ) and infrared (IFIRQ) are double-edged hardware interrupt
sources: by design, they fire on both the rising and the falling transition. The
kernel uses IRQ-11 to detect both docking and undocking. This confirms that it
relies on a real hardware feature, not on switch bounce as the INT\_INPUT.11
description below speculates.<br/>

#### Counters / timers (three channels)

| Address (T0/T1/T2) | Official name | Access | Reset | Informal name | Bit fields |
|---|---|---|---|---|---|
| 0A800000h/10h/20h | TIMER[0..2]Load | R/W | 0000FFFFh | T_RELOAD | 0..15 TL (initial count) |
| 0A800004h/14h/24h | TIMER[0..2]Value | R | 0000FFFFh | T_COUNT | 0..15 TV (current count) |
| 0A800008h/18h/28h | TIMER[0..2]Control | R/W | 0 | T_MODE | 0-1 CLKDIV (0=div2, 1=div32, 2=div512, 3=undef), 2 ENTIMER |

#### System clock / power management

| Address | Official name | Access | Informal name | Bit fields |
|---|---|---|---|---|
| 0B000000h | PMFrequency | R/W | CLK_MODE | 0-3 FREQ (0=32.768KHz ... 7=4MHz, 8+=8MHz), 4 LOCK (R, PLL locked) |
| 0B000004h | PMStandby | W | CLK_STOP | 0 STDBY (1=enter stand-by) |

#### Real-time clock

| Address | Official name | Access | Reset | Informal name | Bit fields |
|---|---|---|---|---|---|
| 0B800000h | RTCControl | R/W | 0 | RTC_MODE | 0 PRGSEL (0=1Hz normal, 1=4KHz program mode), 1-3 CNTSEL (0=sec..6=year, 7=none) |
| 0B800004h | RTCInc | W | 0 | RTC_ADJUST | 0 INCCNT (1=increment selected counter) |
| 0B800008h | RTCClock | R | 04000000h | RTC_TIME | 0-6 SEC, 8-14 MIN, 16-21 HOUR, 24-26 DAY (1=Sun..7=Sat); BCD |
| 0B80000Ch | RTCCalendar | R | 00980101h | RTC_DATE | 0-5 DATE, 8-12 MONTH, 16-23 YEAR; BCD |

RTCCalendar's reset value 00980101h corresponds to 1998-01-01 (BCD). The 4KHz
"program mode" (PRGSEL=1) is what the RTC\_MODE description below calls
"pausing" the RTC. In that mode RTCInc steps the CNTSEL-selected counter.<br/>

#### Infrared Communications module

| Address | Official name | Access | Reset | Informal name | Bit fields |
|---|---|---|---|---|---|
| 0C800000h | IFStaticControl | R/W | 2h | IRDA_MODE | 0 IFMODE (0=rx,1=tx), 1 STDBY, 2 BGEN (0=enable 40KHz gen), 3 BFLT (0=enable filter) |
| 0C800004h | IFDynamicControl | R/W | 0 | IRDA_DATA | 0 T_EN (1=enable transmit output waveform) |

#### Liquid crystal display

| Address | Official name | Access | Informal name | Bit fields |
|---|---|---|---|---|
| 0D000000h | LCDControl | R/W | LCD_MODE | 0-2 DISMOD (region select), 3 CPEN (charge pump), 4-5 FR (0=off, 1=64Hz, 2=32Hz, 3=16Hz), 6 DISON, 7 ROT |
| 0D000100h-0D00017Ch | BackPlane0..31 | R/W | LCD_VRAM | 0..31 FP0..FP31 (one 32-pixel scanline per word) |

#### General-purpose IO ports

| Address | Official name | Access | Informal name | Bit fields |
|---|---|---|---|---|
| 0D800000h | PIOControl | R/W | IOP_CTRL | 0-3 P0DIR..P3DIR (0=input, 1=output); BIOS sets 0Fh on reset |
| 0D800004h | PIOSetOutputData | W | IOP_STOP | drive high: 1 PIO1 (LED off), 5 PIO5 (speaker stand-by), 6 PIO6 (IR high output) |
| 0D800008h | PIOClearOutputData | W | IOP_START | drive low: 1 PIO1 (LED on), 5 PIO5 (speaker active), 6 PIO6 (IR low output) |
| 0D80000Ch | PIOReadInputData | R | IOP_DATA | 0-3 PIO0..PIO3, 4 PIO4 (1=docked to PSX; reads 0 if PSX is off) |

PIO0/PIO2/PIO3 are bi-directional but unused; the LED is on PIO1 (active low), the
speaker stand-by/active switch is PIO5, and the IR module output-level select is
PIO6. PIO4 is the read-only PlayStation-connection sense line (interrupt source 11).<br/>

#### Sound

| Address | Official name | Access | Informal name | Bit fields |
|---|---|---|---|---|
| 0D800010h | DACControl | R/W | DAC_CTRL | 0 STDBY (0=stand-by, 1=active) |
| 0D800014h | DACData | W | DAC_DATA | 6-15 DACV (10bit two's complement; bits 0-5 = 0) |

DACData.DACV is a 10-bit signed value: +maximum = 1FFh, center = 000h, -maximum =
200h (in the bit6-15 field).<br/>

#### Low-voltage detection

| Address | Official name | Access | Reset | Informal name | Bit fields |
|---|---|---|---|---|---|
| 0D800020h | LVDControl | R/W | 3h | BATT_CTRL | 0 BGSTBY (band-gap standby, also gates LCD ref voltage), 1 COMPSTBY (comparator standby), 2 AUTCNT (auto 1-second low-voltage detection) |



##   Pocketstation Memory Map
#### Overall Memory Map
```
  00000000h RAM      RAM (2K)   (or mirror of BIOS ROM upon reset)
  02000000h FLASH1   Flash ROM  (virtual file-mapped addresses in this region)
  04000000h BIOS_ROM BIOS (16K) (Kernel and GUI)
  06000300h F_SN...  Seems to contain a bunch of additional FLASH bytes?
  08000000h FLASH2   Flash ROM  (128K) (physical addresses in this region)
  0D000100h LCD_VRAM Video RAM  (128 bytes) (32x32 pixels, 1bit per pixel)
```

#### 00000000h..000001FFh - Kernel RAM
The first 200h bytes of RAM are reserved for the kernel.<br/>
```
  0000000h 20h  Exception handler opcodes (filled with LDR R15,[$+20h] opcodes)
  0000020h 20h  Exception handler addresses (in ARM state, no THUMB bit here)
  0000040h 80h  Sector buffer (and BU command parameter work space)
  00000C0h 8    ComFlags (see GetPtrToComFlags(), SWI 06h for details)
  00000C8h 2    BU Command FUNC3 Address (see GetPtrToFunc3addr() aka SWI 17h)
  00000CAh 1    Value from BU Command_50h, reset by SWI 05h (sense_auto_com)
  00000CBh 2    Not used
  00000CDh 1    Old Year (BCD, 00h..99h) (for sensing wrapping to new century)
  00000CEh 1    Alternate dir_index (when [0D0h]=0) (see SWI 15h and SWI 16h)
  00000CFh 1    Current Century (BCD, 00h..99h) (see GetBcdDate() aka SWI 0Dh)
  00000D0h 2    Current dir_index (for currently executed file, or 0=GUI)
  00000D2h 2    New dir_index (PrepareExecute(flag,dir_index,param), SWI 08h)
  00000D4h 4    New param     (PrepareExecute(flag,dir_index,param), SWI 08h)
  00000D8h 8    Alarm Setting        (see GetPtrToAlarmSetting() aka SWI 13h)
  00000E0h 4    Pointer to SWI table (see GetPtrToPtrToSwiTable() aka SWI 14h)
  00000E4h 3x4  Memory Card BU Command variables
  00000F0h 1    Memory Card FLAG byte (bit3=new_card, bit2=write_error)
  00000F1h 1    Memory Card Error offhold (0=none, 1=once)
  00000F2h 6    Not used
  00000F8h 4x4  Callback Addresses (set via SetCallbacks(index,proc), SWI 01h)
  0000108h 4    Snapshot ID (0xh,00h,"SE")
  000010Ch 74h  IRQ and SWI stack (stacktop at 180h)
  0000180h 80h  FIQ stack (stacktop at 200h)
```
One can modify that memory, but usually shouldn't. If one does, one must at least
back up the old values, and restore them before returning control to the GUI or to
other executables. Otherwise, the only way to restore the original values would
be to press the Reset button, which would erase the RTC time/date.<br/>

#### 00000200h..000007FFh - User RAM and User stack (stacktop at 800h)
This region can be freely used by the game. The memory is zerofilled when the
game starts.<br/>

#### 02000000h - FLASH1 - Flash ROM (virtual file-mapped addresses in this region)
This region usually contains the currently selected file, including its title and
icon sectors. The file is mapped to continuous addresses at 2000000h and up, and
is executed in this region.<br/>

#### 08000000h - FLASH2 - Flash ROM (128K) (physical addresses in this region)
This region is used by the BIOS when reading the memory card directory, and when
writing data to the FLASH memory. The banking granularity is 2000h bytes (one
memory card block). The hardware therefore cannot map Replacement Sectors, which
may be specified in the Broken Sector List.<br/>

#### 04000000h - BIOS ROM (16K) - Kernel and GUI
```
  4000000h 1E00h Begin of Kernel (usually 1E00h bytes)
  4000014h 4     BCD Date in YYYYMMDDh format (19981023h for ALL versions)
  4001DFCh 4     Core Kernel Version  (usually "C061" or "C110")
  4001E00h 2200h Begin of GUI (usually 2200h bytes)
  4003FFCh 4     Japanese GUI Version (usually "J061" or "J110")
```
The "110" version contains some patches, but preserves the same function
addresses as the "061" version. Still, software should not expect the BIOS to
contain any code/data at fixed locations, except maybe the GUI version
string.<br/>
Kernel functions can be accessed via SWI Opcodes, and, from the PSX-side, via
BU Commands.<br/>

#### Bus-Width Restrictions
FLASH and BIOS ROM can be read only in 16bit and 32bit units. 8bit reads return a
garbage byte (see Unsupported 8bit Reads). The official Sony hardware
specification says that I/O ports must be accessed in 32bit units, except
FLASHWriteSgn0 and FLASHWriteSgn1, which are accessed in 16bit units. RAM can be
freely read/written in 8bit, 16bit, and 32bit units.<br/>

#### Waitstates
The cycle counts under Memory Access Time above say that the width of a data
access makes no difference. The official Sony hardware specification disagrees
for BIOS ROM and FLASH. It says that both are 16bit devices: 16bit reads need no
wait cycles at 4MHz or less, and one wait cycle at 8MHz, and 32bit reads take
twice as many cycles as 16bit reads. RAM is a 32bit device, read and written in
8bit, 16bit and 32bit units without wait cycles.<br/>
The wait cycles are set by software. The specification describes F\_WAIT2.bit4 as
the wait cycle bit for FLASH, and doesn't mention F\_WAIT1. SWI 04h writes
00000010h to both registers for the 8MHz setting, and 00000000h otherwise.<br/>



##   Pocketstation IO Video and Audio
#### 0D000000h - LCD\_MODE - LCD control word (R/W)
```
  0-2  Draw mode; turns off parts of the screen (for reducing power consumption);
         0: All 32 rows on      ;\
         1: First 8 rows on     ;
         2: Second 8 rows on    ;
         3: Third 8 rows on     ;
         4: Fourth 8 rows on    ;
         5: First 16 rows on    ;
         6: Middle 16 rows on   ;
         7: Bottom 16 rows on   ;/
  3    CPEN      (0=LCD power off, screen fades out, 1=Normal)
  4-5  Refresh rate
         0: Makes a single blue (yes, blue, yes, on a black/white display)
            line appear at the top or middle of the screen - don't use!
         1: 64Hz (official)
         2: 32Hz
         3: 16Hz (results in less intensity on black pixels)
  6    Display active                (0=Off, 1=On)
  7    Rotate display by 180 degrees (0=For Handheld Mode, 1=For Docked Mode)
  8-31 Unknown (should be zero)
```
Software should usually set LCD\_MODE.7 equal to INT\_INPUT.Bit11 (docking flag).
In handheld mode, the button-side is facing towards the player. In Docked mode
(when the Pocketstation is inserted into the PSX controller port), the
button-side is facing towards the PSX, so the screen coordinates become
vice-versa. The Rotation flag undoes this.<br/>

#### 0D000004h - LCD\_CAL - LCD Calibration (maybe contrast or so?)
Upon reset, the kernel sets LCD\_CAL = F\_CAL AND 0000003Fh. Aside from that,
it doesn't use LCD\_CAL.<br/>

#### 0D000100h..D00017Fh - LCD\_VRAM - 32x32 pixels, 1bit color depth (R/W)
This region consists of 32 words (32bit values),<br/>
```
  [D000100h]=Top, through [D00017Ch]=Bottom-most scanline
```
The separate scanlines consist of 32bit each,<br/>
```
  Bit0=Left, through Bit31=Right-most Pixel (0=White, 1=Black)
```
The upper-left pixel is [D000100h].Bit0 if the Rotate bit in LCD\_MODE.7 is set
up in the conventional way. If it is set the opposite way, then the upper-left
pixel is [D00017Ch].Bit31.<br/>
The LCD\_VRAM area isn't mirrored within 0D000180h..0D7FFFFFh. Reading that
region, or 0D000008h..0D0000FFh, returns the last word that was read from
LCD\_VRAM. Bit16-31 of LCD\_MODE and LCD\_CAL do also return bit16-31 of that word,
so software should ignore them (seen with 16bit reads, not tested with 32bit
reads).<br/>

#### 0D800010h - DAC\_CTRL - Audio Control (R/W)
```
  0     Audio Enable    (0=Off, 1=On)
  1-31  Unknown, usually zero
```
Note: Aside from the bit in DAC\_CTRL, audio must be also enabled/disabled via
IOP\_STOP/IOP\_START bit5. According to the official Sony hardware specification,
DAC\_CTRL.0 is the stand-by bit of the D/A converter, and IOP bit5 is the separate
stand-by bit of the speaker.<br/>

#### 0D800014h - DAC\_DATA - Audio D/A Converter
The official Sony devref names this register DACData and defines the output as a
10bit two's complement value DACV in bit6-15 (bit0-5 should be zero):<br/>
```
  0-5   Should be zero (per official devref)
  6-15  DACV - Signed 10bit output level (+max=1FFh, center=000h, -max=200h)
  16-31 Probably unused, usually sign-expanded from bit15
```
The earlier reverse-engineered guess placed the level in bit8-15 (8bit); the
official 10bit bit6-15 definition supersedes it.<br/>
The Pocketstation doesn't have any square wave or noise generator, nor a sound
DMA channel. So the output levels must be written to DAC\_DATA by software. This
is usually done via Timer1/IRQ-8. High audio frequencies cause a high CPU load.
To reduce it, Timer2/FIQ-13 may be the much better choice, because the FIQ
handler doesn't need to push r8-r12.<br/>
For example, to produce a 1kHz square wave, the register must be toggled
high/low at 2kHz rate. If desired, multiple channels can be mixed by software.
High frequencies and multiple voices may require high CPU speed settings, and
thus increase battery consumption. According to the official Sony hardware
specification, the audio unit itself needs another 10.5mA (about twice as much as
the CPU at 4MHz).<br/>



##   Pocketstation IO Interrupts and Buttons
#### 0A000004h - INT\_INPUT - Raw Interrupt Signal Levels (R)
```
  Bit   Type    Meaning
  0     IRQ     Button Fire     (0=Released, 1=Pressed)
  1     IRQ     Button Right    (0=Released, 1=Pressed)
  2     IRQ     Button Left     (0=Released, 1=Pressed)
  3     IRQ     Button Down     (0=Released, 1=Pressed)
  4     IRQ     Button Up       (0=Released, 1=Pressed)
  5     -       Not used
  6     FIQ (!) COM             (Byte transferred, or /SEL went low, see COM_CTRL1)
  7     IRQ     Timer 0
  8     IRQ     Timer 1
  9     IRQ     RTC (square wave) (usually 1Hz) (when RTC paused: 4096Hz)
  10    IRQ     Battery Low     (0=Normal, 1=Battery Low)
  11    IRQ     Docked ("IOP")  (0=Undocked, 1=Docked to PSX) (via VCC Pin)
  12    IRQ     Infrared Rx
  13    FIQ (!) Timer 2
  14-15 N/A     Not used
```
The buttons are usually read directly from this register, rather than being
configured to trigger IRQs. The exception is Sleep mode, where the Fire Button
IRQ is usually used to wake up. Bit9-11 are also often read from this
register.<br/>
According to the official Sony hardware specification, the direction keys are
separate, independent buttons. So, unlike on a joystick or DPAD, Left/Right (and
Up/Down) can probably be pressed simultaneously.<br/>

#### 0A000008h - INT\_MASK\_SET - Set Interrupt Mask (W)
#### 0A00000Ch - INT\_MASK\_CLR - Clear Interrupt Mask (W)
#### 0A000008h - INT\_MASK\_READ - Read Interrupt Mask (R)
```
  INT_MASK_SET  Enable Interrupt Flags         (0=No change, 1=Enable)   (W)
  INT_MASK_CLR  Disable Interrupt Flags        (0=No change, 1=Disable)  (W)
  INT_MASK_READ Current Interrupt Enable Flags (0=Disabled, 1=Enabled)   (R)
```
The locations of the separate bits are the same as in INT\_INPUT (see there).<br/>

#### 0A000000h - INT\_LATCH - Interrupt Request Flags (R)
#### 0A000010h - INT\_ACK - Acknowledge Interrupts (W)
```
  INT_LATCH Latched Interrupt Requests   (0=None, 1=Interrupt Request)   (R)
  INT_ACK   Clear Interrupt Requests     (0=No change, 1=Acknowledge)    (W)
```
The locations of the separate bits are the same as in INT\_INPUT (see there).<br/>
The official Sony hardware specification gives the trigger type of each source.
The buttons (bit0-4) and the unused bit5 are level-triggered: buttons request an interrupt for as long
as the button is held. Bit6-10 and bit13 are triggered on the rising edge. Bit11
(Docked) and bit12 (IR) are triggered on both edges.<br/>
The Timer and RTC request bits do also get set when the corresponding interrupt
is disabled in INT\_MASK, and stay set until they are acknowledged.<br/>
The button bits are not latched: They are set in INT\_LATCH only while the button
is held down and its interrupt is enabled. Releasing the button, or disabling the
interrupt, clears the bit without acknowledge. Acknowledging doesn't clear it
while the button is held down.<br/>

Reading at 0A00000Ch and up mirrors to 0A000008h.<br/>
When enabling IRQs for the buttons, the IRQ handler gets executed again and again
for as long as the button is held down (the main program is stuck during that
time). To avoid that, games do disable the interrupt of the pressed button in the
IRQ handler, and re-enable it later on (eg. once per frame). INT\_INPUT can be
still used for polling the buttons.<br/>



##   Pocketstation IO Timers and Real-Time Clock
#### Timer and RTC interrupts
```
  INT_INPUT.7     Timer 0 IRQ    ;used as 30Hz frame rate IRQ by GUI
  INT_INPUT.8     Timer 1 IRQ    ;used as Audio square wave IRQ by GUI
  INT_INPUT.13    Timer 2 FIQ (this one via FIQ vector, not IRQ vector)
  INT_INPUT.9     RTC IRQ (usually 1Hz) (or 4096Hz when RTC paused)
```

#### 0A800000h - T0\_RELOAD - Timer 0 Reload Value
#### 0A800010h - T1\_RELOAD - Timer 1 Reload Value
#### 0A800020h - T2\_RELOAD - Timer 2 Reload Value
```
  0-15  Reload Value (when timer becomes less than zero)
```
Writes to this register are ignored if the timer isn't stopped. If it is stopped,
then the write does also set the current value (Tx\_COUNT). Games do stop the
timer, set the reload value, and then restart the timer.<br/>

#### 0A800004h - T0\_COUNT - Timer 0 Current value
#### 0A800014h - T1\_COUNT - Timer 1 Current value
#### 0A800024h - T2\_COUNT - Timer 2 Current value
```
  0-15  Current value (decrementing) (read only, writes are ignored)
```
Timer interrupts: The timers automatically raise interrupts if they're enabled.
There's no need to set any other bit for IRQs, but the respective interrupts must
be enabled in INT\_MASK.<br/>

#### 0A800008h - T0\_MODE - Timer 0 Control
#### 0A800018h - T1\_MODE - Timer 1 Control
#### 0A800028h - T2\_MODE - Timer 2 Control
```
  0-1  Timer Divider (0=Div2, 1=Div32, 2=Div512, 3=Div2 too)
  2    Timer Enable  (0=Stop, 1=Decrement)
  3-15 Unknown (should be zero)
```
Timers are clocked by the System Clock (usually 4MHz, when CLK\_MODE=7), divided
by the above divider setting. Note that the System Clock changes when changing
the CPU speed via CLK\_MODE, so Timer Divider and/or Timer Reload must be
adjusted accordingly.<br/>

#### 0B800000h - RTC\_MODE - RTC control word
```
  0    Pause RTC (0=Run/1Hz, 1=Pause/4096Hz)
  1-3  Select value to be modified via RTC_ADJUST
  4-31 Not used?
```
The selection bits can be:<br/>
```
  00h = Second        ;\
  01h = Minute        ;
  02h = Hour          ; used in combination with RTC_ADJUST
  03h = Day of Week   ; while RTC is paused
  04h = Day           ;
  05h = Month         ;
  06h = Year          ;/
  07h = None          ;-usually used when RTC isn't paused
```
When paused, the RTC IRQ bit in INT\_INPUT.9 runs at 4096Hz (instead of 1Hz).<br/>

#### 0B800004h - RTC\_ADJUST - Modify value (write only)
Increments the parameter that is currently selected in RTC\_MODE. According to the
official Sony hardware specification, the value 00000001h must be written twice to
increment the parameter once. The BIOS does it that way, and waits until
INT\_INPUT.9 is high before each such pair of writes.<br/>

#### 0B800008h - RTC\_TIME - Real-Time Clock Time (read only) (R)
```
  0-7   Seconds     (00h..59h, BCD)
  8-15  Minutes     (00h..59h, BCD)
  16-23 Hours       (00h..23h, BCD)
  24-31 Day of week (1=Sunday, ..., 7=Saturday)
```
According to the official Sony hardware specification, reading RTC\_TIME can return
wrong values if the RTC gets incremented at the same time. The specification
recommends to repeat reading until the same value was read twice, and the BIOS does
that.<br/>

#### 0B80000Ch - RTC\_DATE - Real-Time Clock Date (read only) (R)
```
  0-7   Day     (01h..31h, BCD)
  8-12  Month   (01h..12h, BCD)
  16-23 Year    (00h..99h, BCD)
  24-31 Unknown? (this is NOT used as century)
```
Reading RTC\_DATE requires the same read/retry method as RTC\_TIME (see
there). Note: The century is stored in battery-backed RAM (in the reserved
kernel RAM region) rather than in the RTC\_DATE register. The whole date,
including century, can be read via SWI 0Dh, GetBcdDate().<br/>



##   Pocketstation IO Infrared
The BIOS doesn't contain any IR functions, aside from doing some basic
initialization and power-down stuff.<br/>
IR is used in:<br/>

- Final Fantasy 8's Chocobo World (press Left/Right in the Map screen to go to
  the IR menu)
- Metal Gear Solid Integral (press Up in the main screen)
- PDA Remote 1 & 2 (one-directional TV remote control)

#### 0C800000h - IRDA\_MODE - Infrared control (official: IFStaticControl) (R/W)
```
  0    IFMODE  Transfer Direction      (0=Receive, 1=Transmit)
  1    STDBY   Module stand-by         (0=Active, 1=Stand-by) (nocash: "Disable IRDA")
  2    BGEN    40KHz pulse generator   (0=Enable generation, 1=Disable)
  3    BFLT    Input waveform filter   (0=Enable filter, 1=Disable)
  4-31 Unknown (should be zero)
```
The official Sony devref resolves bit2/bit3: they are BGEN (40KHz subcarrier pulse
generator enable) and BFLT (receive waveform filter enable), not the previously
guessed IR\_SEND\_READY/IR\_RECV\_READY. Reset value is 00000002h (STDBY set). Note
the active-low sense: writing 0 enables the generator/filter.<br/>

#### 0C800004h - IRDA\_DATA - Infrared TX Data
```
  0    Transmit Data in Send Direction (0=LED Off, 1=LED On)
  1-31 Unknown (should be zero)
```
Bits are usually encoded as long or short ON pulses, separated by short OFF
pulses. A long pulse is usually twice as long as a short one.<br/>

#### 0C80000Ch - IRDA\_MISC
Reportedly reserved. Reading 0C800008h and up returns the values of IRDA\_MODE and
IRDA\_DATA, repeated every 8 bytes, so this address probably mirrors
IRDA\_DATA.<br/>

#### INT\_INPUT.12 - IRQ - Infrared RX Interrupt
Triggered on both rising and falling edges of incoming data. The interrupt
handler usually reads the current counter value from one of the timers (Timer 0,
1, or 2, depending on the game) to determine the length of the incoming IR
pulse.<br/>

#### IR Notes
IR hardware usually adapts itself to the normal light conditions. If it receives
an IR signal for a longer period, then it may treat that as the normal light
conditions (ie. as "OFF" state). To avoid that, one would usually send a group of
ON-OFF-ON-OFF pulses, instead of a single long ON pulse:<br/>
```
   ___------------------___  One HIGH bit sent as SINGLE-LONG-ON pulse   (BAD)
   ___-_-_-_-_-_-_-_-_-____  One HIGH bit sent as MULTIPLE-ON-OFF pulses (OK)
```
According to the official Sony hardware specification, the hardware does that
automatically when IRDA\_MODE.Bit2=0 (with 40KHz, or with 1/25 of the system clock
if that is less than 1MHz).<br/>

Bit4 of Port 0D80000Ch (IOP\_DATA) isn't IR related, it's the docking flag. See
IOP\_DATA in
[Pocketstation IO Power Control](#pocketstation-io-power-control).<br/>



##   Pocketstation IO Memory-Control
#### 06000000h - F\_CTRL - Memory Map Register (official: REGRemap)
```
  0     GENREM   Switch to "after remap" mode  (1=RAM replaces ROM vectors at 0)
  1     FLASHVIR Enable virtual flash mapping  (1=enable) (see F_BANK_xxx)
  2-31  Unknown/unused
```
Written values are:<br/>
```
  00000000h  Used when disabling all virtual flash banks
  00000001h  Used before setting new virtual bank values
  00000002h  Used after setting virtual bank enable bits
  03h        Replace ROM at 00000000h by RAM (used after reset)
```
Per the official Sony devref these are bit0 GENREM (RAM-remap) and bit1 FLASHVIR
(virtual flash enable), so 02h enables virtual flash mapping and 03h additionally
remaps RAM over the ROM vectors at 00000000h.<br/>
The GUI additionally reads from this register (after writing 02h), and hangs in an
endless loop if bit0 was zero. That works because writing bit0=0 has no effect.
According to the official Sony hardware specification, switching back to ROM at
00000000h isn't supported (except by Reset).<br/>

#### 06000004h F\_STAT - Flash Remap Status (official: FLASHREMAPStatus) (R)
```
  0     MULTIPLE  Multiple blocks assigned to the same virtual base address
  1     NOACTIVE  No virtual base address was specified
  2     DABORT    Data access to an unmapped virtual flash region (data abort)
  3     FABORT    Instruction fetch from an unmapped virtual flash region
  4-31  Unused
```
Read-only; reflects validation of the virtual-flash settings when REGRemap.FLASHVIR
is set, and is automatically cleared on read. The kernel issues a dummy read from
this address (before setting F\_CTRL to 00000001h).<br/>

#### 06000008h F\_BANK\_FLG  ;FLASH virtual bank mapping enable flags (16 bits)(R/W)
```
  0-15   Enable physical banks 0..15 in virtual region (0=Disable, 1=Enable)
  16-31  Unknown (should be zero)
```

#### 06000100h F\_BANK\_VAL  ;FLASH virtual bank mapping addresses (16 words)(R/W)
This region contains 16 words, the first word at 06000100h for physical bank 0,
the last word at 0600013Ch for physical bank 15. Each word is:<br/>
```
  0-3    Virtual bank number
  4-31   Should be 0
```
Unused physical banks are usually mapped to 0Fh (and are additionally disabled
in the F\_BANK\_FLG register).<br/>

#### 0600000Ch F\_WAIT1     ;waitstates...?
```
  0..3   Unknown/not tested
  4      hangs hardware? but that bit is used in some cases!
  5..31  Unknown/not tested
```
Unknown, seems to control some kind of memory waitstates for FLASH (or maybe
RAM or BIOS ROM). Normally it is set to the following values:<br/>
```
  F_WAIT1=00000000h when CPU Speed = 00h..07h
  F_WAIT1=00000010h when CPU Speed = 08h..0Fh
```
Note: The kernel's Docking/Undocking IRQ-11 handler additionally does this:
"F\_WAIT1=min(08h,(CLK\_MODE AND 0Fh))" (in the "110" version). That is a bug. What
it actually wants to do is to read the current F\_WAIT.Bit4 setting.<br/>
Reading F\_WAIT1 returned 00000004h after the kernel had written 00000000h, ie.
the same value as when reading F\_WAIT2.<br/>

<a id="06000010h-f_wait2-waitstates-and-flash-write-control-and-status"></a>

#### 06000010h F\_WAIT2     ;FLASH control/status (official: FLASHDataController) (R/W)
```
  0      ENPRG    Flash write enable     (0=Disable, 1=Enable)
  1      LOCK     Write protect          (0=Normal, 1=Protect) (hangs hardware?)
  2      BUSY     Write status           (0=Busy, 1=Ready)     (R)
  3      STDBY    Flash stand-by         (0=Normal, 1=Stand-by) (hangs hardware?)
                   (needs 10ms for resuming normal operation)
  4      WAIT     Flash waitstate        (0=None, 1=One; should be 1 at 8MHz)
  5      LOADPAGE Sector write enable    (0=Disable, 1=Enable)
                   (makes WRAM and F_xxx as slow as other memory; 0=1 cycle, 1=2 cycles)
  6      LOADSGN  Serial number write enable (0=Disable, 1=Enable) (hangs hardware?)
  7      no effect?
  8..31  Unknown/not tested
```
Normally it is set to the following values:<br/>
```
  F_WAIT2=00000000h when CPU Speed = 00h..07h  ;\same as F_WAIT1
  F_WAIT2=00000010h when CPU Speed = 08h..0Fh  ;/
```
In SWI 0Fh and SWI 10h it is also set to:<br/>
```
  F_WAIT2=00000021h  ;SWI 10h, FlashWritePhysical(sector,src)
  F_WAIT2=00000041h  ;SWI 0Fh, FlashWriteSerial(serial_number)
```
Before completion, those SWIs do additionally,<br/>
```
  wait until reading returns F_WAIT2.Bit2 = 1
  and then set F_WAIT2=00000000h
```

#### 08002A54h - F\_KEY1 - Flash Unlock Address 1 (W)
#### 080055AAh - F\_KEY2 - Flash Unlock Address 2 (W)
Unlocks FLASH memory for writing. The complete flowchart for writing sector
data (or header values) is:<br/>
```
  if write_sector                               ;\
    F_WAIT2=00000021h                           ; write enable or so
  if write_header                               ;
    F_WAIT2=00000041h                           ;/
  [80055AAh]=FFAAh                              ;\
  [8002A54h]=FF55h                              ; unlock flash
  [80055AAh]=FFA0h                              ;/
  if write_sector                               ;\
    for i=0 to 3Fh                              ;
      [8000000h+sector*80h+i*2]=src[i*2]        ; write data
  if write_header                               ;
    [8000000h]=new F_SN_LO value                ;
    [8000002h]=new F_SN_HI value                ;
    [8000008h]=new F_CAL value                  ;/
  first, wait 4000 clock cycles                 ;\wait
  then, wait until F_WAIT2.Bit2=1               ;/
  F_WAIT2=00000000h                             ;-write disable or so
```
During the write operation, one must not read data or opcodes from FLASH
memory. The above code must therefore be executed either in RAM, or in BIOS ROM
(see SWI 03h, SWI 0Fh, SWI 10h).<br/>

#### 06000300h - F\_SN\_LO - Serial Number LSBs
#### 06000302h - F\_SN\_HI - Serial Number MSBs
#### 06000308h - F\_CAL - Calibration value for LCD
```
  0-15  Data
```
This seems to be an additional "header" region of the FLASH memory (in addition
to the 128K of data).<br/>

- The F\_SN registers contain a serial number, which is unique for each
  Pocketstation (according to the official Sony hardware specification).
  The two LO/HI registers must be read by separate 16bit
  LDRH opcodes, not by a single 32bit LDR opcode.
- The F\_CAL register contains a 6bit calibration value for LCD\_CAL. It is
  uncertain if that is the contrast.

The BIOS uses only the above 3 halfwords. The whole region is 100h bytes in size
(06000300h..060003FFh). Aside from the serial number and F\_CAL, one unit has a few
more nonzero halfwords: 0611h at 304h, 0010h at 30Ch, 5400h at 37Eh, 0052h at
380h, 0007h at 388h, and 5500h at 3FEh. Their meaning is unknown.<br/>
Note: Metal Gear Solid Integral uses F\_SN as some kind of copy protection. The
game refuses to run and displays "No copy" if F\_SN is different from when the
pocketstation file was initially created.<br/>

#### F\_BANK\_VAL and F\_BANK\_FLG Notes
The physical bank number (p) is used as array index, and the virtual bank number
(v) is stored in that location, ie. table[p]=v. This is the reverse of what one
may expect. For example, on an 80386 CPU it would be table[v]=p.<br/>
Due to the table[p]=v assignment, a physical block cannot be mirrored to
multiple virtual blocks. Mapping multiple physical blocks to the same virtual
block isn't possible: According to the official Sony hardware specification, the
hardware does then reject the whole mapping, ie. it clears F\_CTRL.Bit1, and sets
F\_STAT.Bit0.<br/>



##   Pocketstation IO Communication Ports
#### 0C000000h - COM\_MODE - Com Mode
```
  0     Data Output Enable  (0=None/HighZ, 1=Output Data Bits)
  1     /ACK Output Level   (0=None/HighZ, 1=Output LOW)
  2     Unknown (should be set when expecting a NEW command...?)
  3-31  Unknown (should be zero)
```

#### 0C000008h - COM\_DATA - Com RX/TX Data
```
  0-7   Data (Write: to be transmitted to PSX, Read: received from PSX)
  8-31  Not used (zero when reading)
```

<a id="0c000004h-com_stat1-com-status-register-1-bit1error"></a>

#### 0C000004h - COM\_STAT1 - Com Status Register 1
```
  0     Byte transferred (1=Yes) (cleared when /SEL goes high, and also somehow
                         before the next byte, without using COM_CTRL2)
  1     /SEL Level       (0=Selected, 1=Not selected)
  2-31  Unknown
```
The kernel aborts the transfer if Bit1 becomes set. And, at the end of each
command, it waits until Bit1 is set (or until undocking).<br/>
Aside from that, the kernel issues a dummy read at the end of each command, the
purpose of that is unknown. When receiving the 1st command byte, the kernel
doesn't abort immediately, but retries up to 30 times.<br/>
Aside from the above error flag, one should check if INT\_INPUT.11 becomes zero
during transfer (which indicates undocking).<br/>

#### 0C000014h - COM\_STAT2 - Com Status Register 2 (Bit0=Ready)
```
  0     Ready flag    (0=Busy, 1=Ready) (when 8bits have been transferred)
  1     Selected flag (0=No, 1=/SEL went low)
  2-31  Unknown
```
Each flag reads as zero when it is disabled in COM\_CTRL1. The flags stay set
until they are acknowledged via COM\_CTRL2 (reading COM\_DATA doesn't clear
them).<br/>

#### 0C000010h - COM\_CTRL1 - Com Control Register 1
```
  0     Enable Ready flag    (COM_STAT2.0) and its interrupt (INT_INPUT.6)
  1     Enable Selected flag (COM_STAT2.1) and its interrupt (INT_INPUT.6)
  2-31  Unknown (should be zero)
```
Used values are:<br/>
```
  00000000h = Both disabled
  00000002h = Interrupt when /SEL goes low    ;used when waiting for a new command
  00000003h = Both enabled                    ;used during a command
```

#### 0C000018h - COM\_CTRL2 - Com Control Register 2
```
  0     Acknowledge Ready flag    (COM_STAT2.0) (1=Acknowledge)
  1     Acknowledge Selected flag (COM_STAT2.1) (1=Acknowledge)
  2-31  Unknown (should be zero)
```
Used values are:<br/>
```
  00000001h = used before AND after each byte-transfer
  00000003h = used after LAST byte of command (and when init/reset)
```

<a id="int_input6-fiq-com-for-the-com_registers-via-sel-pin"></a>

#### INT\_INPUT.6  FIQ (!) COM    (Byte transferred, or /SEL went low, see COM\_CTRL1)
```
  (via FIQ vector, not IRQ vector)
```

#### INT\_INPUT.11 IRQ Docked ("IOP")  (0=Undocked, 1=Docked to PSX)
Senses the supply voltage from the PSX. Becomes zero when Undocked (and also when
the PSX is switched off).<br/>
The IRQ is triggered on both 0-to-1 and 1-to-0 transitions, the Kernel uses it for
sensing both docking and undocking. The IRQ-11 handler performs a delay before it
checks the new INT\_INPUT.11 setting. The delay skips the unstable switch bounce
period, and allows the signal to stabilize.<br/>
#### IOP\_START/IOP\_STOP.Bit1
Red LED (IOP\_START=On, IOP\_STOP=Off). The GUI switches the LED on during the
transfer notified by BU Command 5Dh, and off when it is finished. The kernel
switches it off upon docking/undocking. The libmcx function McxSetLED does also
control the LED, see BU Command 5Ch. For details on IOP\_START/IOP\_STOP see
[Pocketstation IO Power Control](#pocketstation-io-power-control).<br/>

#### Opcode E6000010h (The Undefined Instruction) - Write chr(r0) to TTY
This opcode is used by the SN Systems emulator to write chr(r0) to a TTY style
text window. r0 can be ASCII characters 20h and up, or 0Ah for CRLF.<br/>
Using that opcode is not a good idea, because the default BIOS undef instruction
handler simply runs into an endless loop. Games that are using it (eg. Break-Thru
by Jason) won't work on real hardware, unless the game changes the undef
instruction vector at [04h] in Kernel RAM. It can do that in two ways:<br/>

- Replace the vector by a MOVS R15,R14 opcode (ignore exception and return to
  next opcode).
- Add exception handling that outputs the character via IR or via some cable
  connection.

An uninitialized FUNC3 accidentally destroys [04h], so first init the FUNC3
handler via SWI 17h, before trying to change [04h]. SWI 05h may reset FUNC3,
causing the problem to reappear.<br/>
It would be much more stable to write TTY characters to an unused I/O port, eg.
06000014h..060000FFh or 0D000008h..0D0000FFh (these addresses do neither trap
data aborts, nor do writes reach existing ports).<br/>



##   Pocketstation IO Power Control
#### 0B000000h - CLK\_MODE - Clock control (CPU and Timer Speed) (R/W)
```
  0-3  Clock Ratio (01h..08h, see below) (usually 7 = 3.99MHz)    (R/W)
  4    Clock Change State (0=Busy, 1=Ready)                       (Read-only)
  5-31 Not used (zero when reading)
```
Changes the CPU clock and the Timer clock. The Timer clock is usually one half of
the CPU clock, or less, depending on the Timer Divider. Possible values are:<br/>
```
  00h = 0.032768 MHz      ;-official (used by a few games) (don't use with SWI 04h)
  01h = 0.063488 MHz      ;\
  02h = 0.126976 MHz      ;
  03h = 0.253952 MHz      ; 31*8000h / 1,2,4,8,16
  04h = 0.507904 MHz      ;
  05h = 1.015808 MHz      ;/
  06h = 1.998848 MHz      ;\
  07h = 3.997696 MHz      ; 61*8000h * 1,2,4
  08h = 7.995392 MHz      ;/
  09h..0Fh = same as 08h  ;-aliases
```
Before changing CLK\_MODE, F\_WAIT1 and F\_WAIT2 should be adjusted accordingly
(see there for details). Many memory regions have waitstates, so the full CPU
speed can be reached mainly with code/data in WRAM.<br/>
For emulator authors: Some Pocketstation software expects bit 4 of CLK\_MODE to go
from 0 to 1, rather than just polling it until it's 1. Emulating bit 4 as always
being 1 can very likely break such software.<br/>

#### 0B000004h - CLK\_STOP - Clock stop (Sleep Mode)
Stops the CPU until an interrupt occurs. The pocketstation has neither a
power-switch nor a standby button, so the closest thing to "power off" is to
enter sleep mode. Software should do that when the user hasn't pressed buttons
for 1-2 seconds. This applies only in handheld mode, not when docked to the PSX,
where it's using the PSX power supply instead of the battery.<br/>
```
  0    Stop Clock (1=Stop)
  1-31 Not used
```
Reading this address returned 00000017h with CLK\_MODE=07h, ie. apparently the
CLK\_MODE value. According to the
official Sony hardware specification, wakeup is possible only by IRQ-0 (Fire
Button), IRQ-9 (RTC), IRQ-10 (Battery Low), and IRQ-11 (Docking).<br/>
Wakeup is usually done by IRQ-0 (Fire Button) and IRQ-11 (Docking). If alarm is
enabled, then the GUI also enables IRQ-9 (RTC), and compares RTC\_TIME against
the alarm setting each time when it wakes up.<br/>
Before writing to CLK\_STOP, one should do:<br/>
```
  DAC_CTRL=0                         ;\disable sound
  IOP_STOP=20h                       ;/
  LCD_MODE=0                         ;-disable video
  IRDA_MODE=2                        ;-disable infrared (if it was used)
  BATT_CTRL=BATT_CTRL AND FFFFFFFCh  ;-as done by GUI (most games use BATT_CTRL=4)
  INT_MASK_SET=801h                  ;-enable Docking/Fire wakeup interrupts
```
The GUI uses CLK\_STOP only for Standby purposes, not for waiting for its 30Hz
"frame rate" timer 0 interrupt. That isn't possible: CLK\_STOP disables the system
clock completely, and thus stops Timer0-2 (only the RTC and LCD keep
running).<br/>

<a id="0d800000h-iop_ctrl-configures-whatever-rw"></a>

#### 0D800000h - IOP\_CTRL - IOP Direction (official: PIOControl) (R/W)
```
  0-3  Direction for IOP_DATA bit0..3 (0=Input, 1=Output)
  4-31 Unknown/Unused (seems to be always zero)
```
Set to 0000000Fh by BIOS upon reset. Aside from that, the BIOS does never use that
register. Many games set it to 00000002h (only LED as output) before entering
sleep mode.<br/>

#### 0D800004h - IOP\_STAT (R) - Read Current bits? -- No, seems to be always 0
#### 0D800004h - IOP\_STOP (W) - Set IOP\_DATA Bits
#### 0D800008h - IOP\_START (W) - Clear IOP\_DATA Bits
These two ports are accessing a single register. Writing "1" bits to
IOP\_STOP sets bits in that register, and writing "1" bits to IOP\_START clears
bits. Writing "0" bits to either port leaves those bits unchanged:<br/>
```
  0    Not connected, STARTED by Kernel upon reset
  1    Red LED (START=On, STOP=Off)
  2    Not connected, STARTED by Kernel upon reset
  3    Not connected, STARTED by Kernel upon reset
  4    Docking flag (input, read via IOP_DATA)
  5    Speaker Enable (START=On, STOP=Off)
  6    Infrared mode (START=40KHz/Remote control, STOP=IrDA), STOPPED by Kernel upon reset
  7-31 Not used
```
The connected devices are as listed in the official Sony hardware specification.
Only Bit1, Bit5, and Bit6 need to be changed.<br/>
Sound is usually disabled by setting IOP\_STOP=00000020h. IOP\_STAT is rarely
used. However, one piece of code in the BIOS disables sound by setting
IOP\_STOP=IOP\_STAT OR 00000020h. That is probably nonsense. It was probably
intended to keep bits stopped if they are already stopped, which would happen
anyway.<br/>
That code reads as if 0D800004h returned the current status of the register.
However, 0D800004h and 0D800008h both read as zero, also while the LED bit is
set. The official Sony hardware specification lists them as write-only.<br/>

#### 0D80000Ch - IOP\_DATA (R)
```
  0    Not connected
  1    Red LED (0=On, 1=Off)
  2    Not connected
  3    Not connected
  4    Docked (0=No, or PSX switched off, 1=Docked to a powered PSX)
  5-31 Not used (seems to be always zero)
```
Not used by the BIOS. Many games use Bit4 to sense if the Pocketstation is
docked.<br/>
Bit4 was once reported as an IR connection flag. The official Sony hardware
specification says that PIO4 is the power line from the PSX, so the bit is 1
while the Pocketstation is docked in a powered PSX.<br/>

#### 0D800020h - BATT\_CTRL - Low-Voltage Detection Control (official: LVDControl)
The official Sony devref names this LVDControl (reset value 00000003h):<br/>
```
  0     BGSTBY    Band-gap standby   (1=stand-by) (also gates the LCD reference voltage)
  1     COMPSTBY  Comparator standby (1=stand-by)
  2     AUTCNT    Automatic low-voltage detection (1=active, 1-second intervals)
  3-31  Unused
```
Upon reset, and upon leaving sleep mode, the BIOS sets BATT\_CTRL=00000000h.
Before entering sleep mode, it sets BATT\_CTRL=BATT\_CTRL AND FFFFFFFCh. That
leaves the value at 00000000h, ie. it doesn't reduce the power consumption. Most
games do instead set BATT\_CTRL=00000004h (or 00000007h) before entering sleep
mode, ie. the battery is checked only once per second.<br/>

#### Battery Low Interrupt
```
  INT_INPUT.10    IRQ     Battery Low     (0=Normal, 1=Battery Low)
```
Can be used to sense if the battery is low. If so, one may disable sound output
and/or reduce the CPU speed to increase the remaining battery lifetime. Official
battery lifetimes (for continuous use, with LCD enabled) are:<br/>
```
  Sleep mode   0.15mA   1000 hours
  0.032MHz     0.46mA   330 hours
  1MHz         2.10mA   45 hours
  2MHz         3.20mA   19 hours
  4MHz         5.50mA   4 hours
  Extra consumption: Audio 10.5mA, LED 4mA, IR transmit 3mA (IrDA) or 25mA (Remote)
```
The pocketstation can be also powered through the VCC pin, ie. when docked to the
PSX. It then works even if the battery is empty, or without battery.<br/>



##   Pocketstation Official Sony Kernel and SWI Reference
The SWI documentation below is the community reverse-engineered view of the
actual BIOS. Sony's official *PDA Kernel Specification* (Developer Reference 1.5,
November 1998) documents the same kernel under canonical names. The official SWI
numbers are identical to the numbers used below (the official decimal number
equals the hex number here), and the official names, arguments and return values
are tabulated here for cross-reference.<br/>

#### Official system call table

| SWI | Official name | Arguments | Return value | Reverse-engineered name |
|---|---|---|---|---|
| 0 | Software reset | - | - | Reset |
| 1 | Set user callback | r0 = interrupt type (0=software, 1=IRQ, 2=FIQ, 3=file-transfer display), r1 = callback address | previous callback address | SetCallbacks |
| 2 | Invoke user callback | none (r0-r10 passed through) | callback return value | CustomSwi2 |
| 3 | Write to flash memory (relative sectors) | r0 = destination (relative sector), r1 = source | 0=ok, 1=fail | FlashWriteVirtual |
| 4 | Set system clock frequency | r0 = frequency (1=62kHz ... 7=4MHz, 8=8MHz) | previous frequency | SetCpuSpeed |
| 5 | Switch kernel mode | none | - | SenseAutoCom (RE: "purpose unknown") |
| 6 | Get PDA status | none | address of status buffer | GetPtrToComFlags |
| 8 | Application block number control | r0 = get/set, r1 = block number (1-15), r2 = application argument | get/set block number | PrepareExecute |
| 9 | Terminate/suspend application | r0 = restart method (0=coldstart, 1=resume), r1 = parameter | - | DoExecute |
| 10 | Read serial number | none | serial number | FlashReadSerial |
| 11 | Terminate file transfer with PlayStation | none | - | ClearComFlagsBit10 |
| 12 | Write real-time clock | r0 = year/month/day, r1 = day-of-week/hour/minute/second (BCD) | - | SetBcdDateTime |
| 13 | Read calendar | none | BCD YYYYMMDD | GetBcdDate |
| 14 | Read clock | none | BCD DDHHMMSS (DD: 1-7 = Sun-Sat) | GetBcdTime |
| 15 | Write serial number | r0 = serial number (32-bit) | - | FlashWriteSerial |
| 16 | Write flash memory (absolute number) | r0 = destination (absolute sector), r1 = source | 0=ok, 1=fail | FlashWritePhysical |
| 17 | Control PlayStation communication | r0 = 0 (stopped) / 1 (started) | - | SetComOnOff |
| 18 | Get application status | r0 = block number (1-15) | 0=coldstart, 1=resume | TestSnapshot |
| 19 | Get user interface status | none | address of UI status buffer | GetPtrToAlarmSetting |
| 20 | Get system call table | none | address where the table address is stored | GetPtrToPtrToSwiTable |
| 22 | Get application block number | none | block number of active application | GetDirIndex |
| 24 | Get PDA application flag | r0 = block number (1-15) | flag (byte at FAT offset 126) | FlashReadWhateverByte |

The official spec documents only this public subset. SWI numbers 7, 21 and 23 are
absent from it but exist in the BIOS. They are the internal, undocumented calls
covered by the reverse-engineered entries below (ChangeAutoDocking,
MakeAlternateDirIndex, GetPtrToFunc3addr).<br/>
One detail confirms the numbering: the official "Get PDA application flag" reads
"offset 126 of the FAT", and the reverse-engineered FlashReadWhateverByte reads
sector offset 7Eh, which is the same number (126 = 0x7E).<br/>
Note on swi 4: in spec version 1.4 and earlier, argument 0 selected 32KHz, but
that was found to malfunction and was removed in 1.5. To select 32KHz, write
PMFrequency.FREQ = 0 directly instead.<br/>

#### Official PDA status buffer (swi 6) (kernel spec v1.5)

This is the official layout of the status word whose address swi 6 returns. It
is the same word as the reverse-engineered "ComFlags" documented under
[SWI 06h](#pocketstation-swi-communication-functions) below, with the same meaning
of the bits. The reverse-engineered view does additionally describe bits that are
missing in the official specification.<br/>
```
  0   Write to flash memory         (0=Enabled, 1=Disabled)
  1   Speaker output                (0=Enabled, 1=Disabled)
  2   LED light                     (0=Enabled, 1=Disabled)
  3   Transmit infrared             (0=Enabled, 1=Disabled)
  8   Insertion/removal from PS     (0=Inactive, 1=Active)
  9   Communication with PS         (0=Not possible, 1=Possible)
  10  File transfer status with PS  (0=Exited, 1=In transfer)
  11  PDA application exited         (0=No, 1=Yes)
```
Bits 0-3 are initialized to Enabled, and set to Disabled when the PDA is inserted
into the PlayStation. The PlayStation application re-enables a device only if its
current draw is within budget, so a PDA application must check this status before
using a device.<br/>
The insertion/removal flag (bit 8) is cleared by swi 5. The communication flag
(bit 9) is controlled by swi 17. The application-exited flag (bit 11) is set when
the PlayStation application requests termination.<br/>

#### Official user-interface status buffer (swi 19)

swi 19 returns the address of a 64-bit user-interface status buffer (this is the
buffer the reverse-engineered docs call the "Alarm Setting"). Its layout is:<br/>
```
  47-32  Font data starting address  (relative to 0x4000000)
  23     Clock setting flag          (0=Not set, 1=Set)
  22-20  Area code                   (0=Japan, 1=North America, 2=Europe)
  19-18  Speaker volume              (0=high, 1=low, 2=off)
  17     Keylock                     (0=Off, 1=On)
  16     Alarm                       (0=Off, 1=On)
  15-8   Alarm hour                  (2-digit BCD)
  7-0    Alarm minute                (2-digit BCD)
```
Audio output is scaled to 1/4 when the speaker volume shown on the clock screen
is set to Low, and left unchanged when set to High.<br/>

#### File transfer control callback (swi 1, interrupt type 3)

The PlayStation library (libmcx) notifies a PDA application when a data transfer
starts and completes, by invoking the callback registered with swi 1 (interrupt
type 3). Parameters are passed in r0:<br/>
```
  23-16  Transfer direction  (0=PDA->PS, 1=PS->PDA)
  15-8   Transfer control    (0=Start, non-0=Stop)
  7-0    Timeout interval    (number of seconds)
```
The companion "device entry callback" (declared in the file header, called from
libmcx) receives a 32-bit status whose low bits are: 0 Read, 1 Write, 2 Data
transfer error, 3 Parameter passing, 4 Data transfer finished.<br/>

#### Initial settings after reset

Per the kernel spec, immediately after a reset the kernel leaves the PDA with
PIO01 configured as an output port, the system clock at 4MHz, the low-voltage
detector active, and the LCD turned on at a 64Hz frame rate. All other device
registers are left in their reset states. When an application starts, communication
with the PlayStation is disabled and must be restarted with swi 17 (and will not
start at all if the PDA is not inserted in the PlayStation).<br/>

#### Start-up application font data

The kernel ships a built-in bitmap font used by the "Start-up Application" (the
clock/selector GUI). Its base address is the value returned in bits 47-32 of the
swi 19 user-interface status buffer. The official appendix lists every glyph as
DCD words with pixel images, in two categories: fontdata88 (8x8 glyphs, two words
each) and fontdata48 (4x8 glyphs, one word each; for fontdata48 the high-order
byte is reserved and must be masked when used as font data).<br/>



##   Pocketstation SWI Function Summary
#### SWI Function Summary
BIOS functions can be called via SWI opcodes, from both ARM and THUMB mode. In
ARM mode, the SWI function number is in the lower 8bit of the 24bit field. This
is unlike for example the GBA, where it'd be in the upper 8bit.<br/>
Parameters (if any) are passed in r0,r1,r2. The return value is stored in r0.
All other registers are left unchanged.<br/>
```
  SWI 00h - Reset()   ;don't use            out: everything destroyed
  SWI 01h - SetCallbacks(index,proc)        out: old proc
  SWI 02h - CustomSwi2(r0..r6,r8..r10)      out: r0
  SWI 03h - FlashWriteVirtual(sector,src)   out: 0=okay, 1=failed
  SWI 04h - SetCpuSpeed(speed)              out: old_speed
  SWI 05h - SenseAutoCom()                  out: garbage
  SWI 06h - GetPtrToComFlags()              out: ptr (usually 0C0h)
  SWI 07h - ChangeAutoDocking(flags.16-18)  out: incoming flags AND 70000h
  SWI 08h - PrepareExecute(flag,dir_index,param)  out: dir_index (new or old)
  SWI 09h - DoExecute(snapshot_saving_flag) out: r0=r0 (failed) or r0=param
  SWI 0Ah - FlashReadSerial()               out: F_SN
  SWI 0Bh - ClearComFlagsBit10()            out: new [ComFlags] (with bit10=0)
  SWI 0Ch - SetBcdDateTime(date,time)       out: garbage (RTC_DATE/10000h)
  SWI 0Dh - GetBcdDate()                    out: date (with century in MSBs)
  SWI 0Eh - GetBcdTime()                    out: time and day-of-week
  SWI 0Fh - FlashWriteSerial(serial_number) out: garbage (r0=0) ;old BIOS only!
  SWI 10h - FlashWritePhysical(sector,src)  out: 0=okay, 1=failed
  SWI 11h - SetComOnOff(flag)               out: garbage retadr to swi handler
  SWI 12h - TestSnapshot(dir_index)         out: 0=normal, 1=MCX1 with 1,0,"SE"
  SWI 13h - GetPtrToAlarmSetting()          out: ptr to alarm_setting
  SWI 14h - GetPtrToPtrToSwiTable()         out: ptr-to-ptr to swi_table
  SWI 15h - MakeAlternateDirIndex(flag,dir_index)  out: alt_dir_index (new/old)
  SWI 16h - GetDirIndex()                   out: dir_index (or alternate)
  SWI 17h - GetPtrToFunc3addr()             out: ptr to func3 address
  SWI 18h - FlashReadWhateverByte(sector)   out: [8000000h+sector*80h+7Eh]
  SWI 19h..FFh - garbage
  SWI 100h..FFFFFFh - mirrors of SWI 00h..FFh
```
The BIOS uses the same memory region for SWI and IRQ stacks, so both may not
occur simultaneously, otherwise one stack would be destroyed by the other.
Normally that is no problem:<br/>

- The CPU automatically disables IRQs during SWI execution.
- The default IRQ handlers don't use SWIs.
- Hooked IRQ handlers shouldn't use SWIs either.



##   Pocketstation SWI Misc Functions
#### SWI 01h - SetCallbacks(index,proc)
```
  r0=0  Set SWI 02h callback               (r1=proc, or r1=0=reset/default)
  r0=1  Set IRQ callback                   (r1=proc, or r1=0=none/default)
  r0=2  Set FIQ callback                   (r1=proc, or r1=0=none/default)
  r0=3  Set Download Notification callback (r1=proc, or r1=0=none/default) (J110)
```
All callbacks are called via BX opcodes (ie. proc.bit0 can be set for THUMB
code). SetCallbacks returns the old proc value (usually zero). The callbacks
are automatically reset to zero when (re-)starting an executable, or when
returning control to the GUI, so there's no need to restore the values by
software.<br/>

#### IRQ and FIQ Callbacks
Registers r0,r1,r12 are pushed by the kernel's FIQ/IRQ handlers, so the
callbacks can use those registers without needing to push them. The FIQ handler
can additionally use r8..r11 without pushing them, because the CPU uses a
separate set of r8..r12 registers in FIQ mode. The kernel does nevertheless push
r12 in FIQ mode, without reason. Available stack is 70h bytes for the FIQ
callback, and 64h bytes for the IRQ callback.<br/>
The callbacks don't receive any incoming parameters, and don't need to respond
with a return value. The callback should return to the FIQ/IRQ handler via
normal BX r14. It should not try to return to User mode.<br/>
After the IRQ callback, the kernel IRQ handler processes these interrupts:<br/>

- IRQ-11 (IOP), which mainly handles docking/undocking.
- IRQ-9 (RTC), which increments the century if the year wrapped from 99h to 00h.

Before the FIQ callback, the kernel FIQ handler processes IRQ-6 (COM). If
ComFlags.Bit9 is set, this handles bu\_cmd's. Both IRQs and FIQs are disabled,
and the main program is stopped, until the bu\_cmd finishes, or until a joypad
command is identified as irrelevant. Among other things, that means that
sound/timer IRQs aren't processed during that time, so audio output may become
distorted when docked.<br/>
When docked, the FIQ callback should consist of only a handful of opcodes. For
example, it may contain a simple noise or square wave generator, or a software
based sound "DMA" function. It should not contain more time-consuming code like
sound envelope processing, otherwise IRQ-6 (COM) cannot be executed fast enough
to handle incoming commands.<br/>

#### SWI 02h - CustomSwi2(r0..r6,r8..r10)      out: r0
Calls the SWI2 callback function, which can be set via SWI 01h. The default
callback address is 00000000h, so by default it behaves identically to SWI
00h. Any parameters can be passed in r0..r6 and r8..r10. The other registers
aren't passed to the callback function. A return value can be stored in r0. All
other registers are pushed/popped by the swi handler, as usual. Available
space on the swi stack is 38h bytes.<br/>
SWI2 can be useful to execute code in privileged mode, eg. to initialize FIQ
registers r8..r12 for a FIQ based sound engine. That usually isn't possible
otherwise, because the main program runs in non-privileged user mode.<br/>

#### SWI 04h - SetCpuSpeed(speed)              out: old\_speed
Changes the CPU speed. The BIOS uses it with values in range 01h..07h. Value 00h
must not be used here (see official note above). Values 08h..0Fh do all select
8MHz.<br/>
Before setting the new speed, the function sets F\_WAIT1 and F\_WAIT2 to
00000000h (or to 00000010h if speed.bit3=1). After changing the speed (by
writing the parameter to CLK\_MODE) it does wait until the new speed is applied
(by waiting for CLK\_MODE.bit4 to become one, Ready). The function returns the old
value of CLK\_MODE, anded with 0Fh.<br/>



##   Pocketstation SWI Communication Functions
Communication (aka BU Commands, received from the PSX via the memory card slot)
can be handled by the pocketstation's kernel even while a game is running.
However, communications are initially disabled when starting a game, so the
game should enable them via SWI 11h, and/or via calling SWI 05h once per frame.<br/>

#### SWI 11h - SetComOnOff(flag)
Can be used to enable/disable communication. It'd be a good idea to enable it
when starting an executable, because it is initially disabled. Otherwise the PSX
cannot communicate with the Pocketstation while the game is running.<br/>
When flag=0, the function disables communication:<br/>

- Initializes the COM\_registers.
- Disables IRQ-6 (COM).
- Clears ComFlags.9.

When flag=1, the function enables communication:<br/>

- Initializes the COM\_registers.
- Enables IRQ-6 (COM).
- Sets ComFlags.9 (when docked), or clears ComFlags.9 (when undocked).
- Sets FAST cpu\_speed=7 (only when docked).

The function returns garbage (r0=retadr to swi\_handler).<br/>

#### SWI 06h - GetPtrToComFlags()
Returns a pointer to the ComFlags word in RAM, which contains several
communication related flags. The flags are modified either upon
docking/undocking, or upon receiving certain bu\_cmd's. The ComFlags word
consists of the following bits:<br/>
```
  0     FLASH writing disabled     ;\set when docked, cleared when undocked,
  1     Speaker disabled           ; and modified by BU Commands 5Eh/5Fh
  2     LED disabled               ;
  3     Infrared transmit disabled ;/
  4-7   Not used (should be zero)
  8     IRQ-11 (IOP) occurred  (set by irq handler, checked/cleared by SWI 05h)
  9     Communication Enabled And Docked (0=No, 1=Yes; prevents DoExecute)
  10    Reject writes to Broken Sector Region (sector 16..55)     (0=No, 1=Yes)
  11    Start file request (set by bu_cmd_59h, processed by GUI, not by Kernel)
  12-15 Not used (should be zero)
  16    Automatically power-down DAC audio on insert/removal      (0=No, 1=Yes)
  17    Automatically power-down IRDA infrared on insert/removal  (0=No, 1=Yes)
  18    Automatically adjust LCD screen rotate on insert/removal  (0=No, 1=Yes)
  19-27 Not used (should be zero)
  28    Indicates if a standard bu_cmd (52h/53h/57h) was received (0=No, 1=Yes)
  29    Set date/time request  (set by bu_cmd FUNC0, processed by BIOS)
  30    Destroy RTC and Start GUI request  (set by bu_cmd_59h, dir_index=FFFEh)
  31    Not used (should be zero)
```
Bit16-18 can be changed via SWI 07h, ChangeAutoDocking(flags). Bit10 can be
cleared by SWI 0Bh, ClearComFlagsBit10().<br/>

#### SWI 07h - ChangeAutoDocking(flags.16-18)
```
  0-15  Not used (should be zero)
  16    Automatically power-down DAC audio on insert/removal     (0=No, 1=Yes)
  17    Automatically power-down IRDA infrared on insert/removal (0=No, 1=Yes)
  18    Automatically adjust LCD screen rotate on insert/removal (0=No, 1=Yes)
  19-31 Not used (should be zero)
```
Copies bit16-18 of the incoming parameter to ComFlags.16-18, specifying how the
kernel IRQ-11 (IOP) handler shall process docking/undocking from the PSX
cartridge slot. The function returns the incoming flags value ANDed with
70000h.<br/>

#### SWI 0Bh - ClearComFlagsBit10()
Resets ComFlags.Bit10, ie. enables bu\_cmd\_57h (write\_sector) to write to the
Broken Sector region in FLASH memory (sector 16..55). SWI 0Bh returns the
current ComFlags value (the new value, with bit10=0).<br/>
Aside from calling SWI 0Bh, ComFlags.10 is also automatically cleared upon
IRQ-11 (IOP) (docking/undocking). ComFlags.10 can get set/cleared by the
Download Notification callback.<br/>

#### SWI 05h - SenseAutoCom()
Checks if docking/undocking has occurred, by examining ComFlags.8, which gets
set by the kernel IRQ-11 (IOP) handler. If that flag was set, then the function
does the following:<br/>

- Resets ComFlags.8.
- Resets FUNC3=0000h and [0CAh]=00h (both only if docked, not when undocked).
- Enables communication, no matter if docked or undocked. This is equivalent to
  SetComOnOff(1), which sets/clears ComFlags.9.

The function returns garbage (r0=whatever).<br/>
The GUI is calling SWI 05h once per frame. The official purpose is to make the
Pocketstation ready for memory card communication when it was inserted in the PSX.
It's a good idea to reset FUNC3 and to enable communication, although that'd be
required only when docked, not when undocked. However, SWI 05h is doing that
only on (un-)docking transitions, not when it was already docked. In general,
it'd make more sense to do proper initializations via SWI 11h and SWI 17h than
trusting SWI 05h to do the job. The only possibly useful effect is that SWI 05h
does set/clear ComFlags.9 when docked/undocked.<br/>

#### SWI 17h - GetPtrToFunc3addr()
Returns a pointer to a halfword in RAM which contains the FUNC3 address (for
bu\_cmd\_5bh and bu\_cmd\_5ch). The address is only 16bit, originated at 02000000h
in FLASH, so it can be only in the first 64K of the file. Bit0 can be set for
THUMB code.<br/>
The default address is zero, which behaves bugged: It accidentally sets
[00000004h]=00000000h, ie. it replaces the Undefined Instruction exception
vector by an "andeq r0,r0,r0" opcode. Due to that NOP-like opcode, any Undefined
Instruction exceptions will run into the SWI vector at [00000008h], and
randomly execute an SWI function. With some bad luck that may execute one of
the FlashWrite functions and destroy the saved files.<br/>
Although setting 0000h acts bugged, one should restore that setting before
returning control to the GUI or other executables. Otherwise the address would
still point to the FUNC3 address of the old unloaded executable, which is worse
than the bugged effect.<br/>
The FUNC3 address is automatically reset to 0000h when (if) SWI 05h
(SenseAutoCom) senses new docking.<br/>

#### Download Notification callback
Can be used to mute sound during communication, see SWI 01h,
SetCallbacks(index,proc), and BU Command 5Dh for details.<br/>



##   Pocketstation SWI Execute Functions
#### SWI 08h - PrepareExecute(flag,dir\_index,param)
dir\_index should be 0=GUI, or 1..15=First block of game. When calling
DoExecute, param is passed to the entrypoint of the game or GUI in r0 register
(see notes on GUI &lt;param\> values below). For games, param may be
interpreted in whatever way.<br/>
When flag=0, the function simply returns the dir\_index value that was stored by an
earlier call (or zero if there was none since the last DoExecute), not the
currently executed file (checked in the "110" version). When flag=1,
the new dir\_index and param values are stored in Kernel RAM, for being used by
DoExecute. The values are stored only if dir\_index=0 (GUI), or if dir\_index
belongs to a file with "SC" and "MCX0" or "MCX1" IDs in its title sector. If
dir\_index was accepted, then the new dir\_index value is returned, otherwise the
old dir\_index is returned.<br/>

#### GUI &lt;param\> values - for PrepareExecute(1,0,param)
PrepareExecute(1,0,param) prepares to execute the GUI (rather than a file).
When executing the GUI, &lt;param\> consists of the following destructive
bits:<br/>
```
  0-7  Command number (see below, MSBs=Primary command, LSBs=another dir_index)
  8    Do not store Alarm setting in Kernel RAM (0=Normal, 1=Don't store)
  9-31 Not used (should be zero)
```
The command numbers can be:<br/>
```
  Command 0xh --> Erase RTC time/date
  Command 1xh --> Enter GUI Time Screen with speaker symbol
  Command 20h --> Enter GUI Time Screen with alarm symbol
  Command 2xh --> Prompt for new Date/Time, then start dir_index (x)
  Command 3xh --> Enter GUI File Selection Screen, with dir_index (x) selected
  Command xxh --> Erase RTC time/date (same as Command 0xh)
```
For Command 2xh and 3xh, the lower 4bit of the command (x) must be a valid
dir\_index of the 1st block of a pocketstation executable, otherwise the BIOS
erases the RTC time/date.<br/>
When bit8 is set, the user can still change the alarm setting, but the changes
are ignored. Bit8 can be useful in BU Command 59h, after FUNC2 was used for
changing alarm.<br/>

#### SWI 09h - DoExecute(), or DoExecute(snapshot\_saving\_flag) for MCX1
Allows to return control to the GUI (when dir\_index=0), or to start an
executable (when dir\_index=1..15). Prior to calling DoExecute, parameters
should be set via PrepareExecute(1,dir\_index,param). When not doing that,
DoExecute would simply restart the current executable, which may be a desired
effect in some cases.<br/>
The "snapshot\_saving\_flag" is used only for special (MCX1) files, see Snapshot
Notes for details. It can be omitted for normal (MCX0) files.<br/>
Caution: DoExecute fails (and returns r0=unchanged) when ComFlags.9=1. That
setting indicates that communications are enabled, and that the Pocketstation is
believed to be docked to the PSX. ComFlags.9 can be forcefully cleared by
calling SetComOnOff(0), or it can be updated according to the current
docking-state by calling SetComOnOff(1) or SenseAutoCom().<br/>

#### SWI 16h - GetDirIndex()
Returns the dir\_index for the currently executed file. That value is zero if no
file is executed, ie. if the function is called by the GUI. In that case, the
function returns the "alternate" dir\_index instead (as set via SWI 15h).<br/>

#### SWI 15h - MakeAlternateDirIndex(flag,dir\_index)  out: alt\_dir\_index (new/old)
Applies the specified dir\_index as "alternate" dir\_index, which can then be
retrieved via SWI 16h for whatever purpose. The dir\_index is applied only when
flag=1, and only if dir\_index is 0=none, or if it is equal to the dir\_index of
the currently executed file. Attempts to make other files the "alternate" one
are rejected. If successful, the new dir\_index is returned, otherwise the old
dir\_index is returned (eg. if flag=0, or if the index was rejected).<br/>

#### SWI 12h - TestSnapshot(dir\_index)
Tests if the specified file contains a load-able snapshot, ie. if it does have
the "SC" and "MCX1" IDs in the title sector, and the 01h,00h,"SE" ID in the
snapshot header. If so, it returns r0=1, and otherwise returns r0=0.<br/>

#### Snapshot Notes (MCX1 Files)
Snapshots are somewhat automatically loaded/saved when calling DoExecute:<br/>
If the old file (the currently executed file) contains "SC" AND "MCX1" IDs in
the title sector, then the User Mode CPU registers and User RAM at 200h..7FFh
are automatically saved in the file's snapshot region in FLASH memory, with the
snapshot\_saving\_flag being applied as bit0 of the 0xh,00h,"SE" ID of the
snapshot header.<br/>
If the new file (specified in dir\_index) contains load-able snapshot data, then
the BIOS starts the saved snapshot data, instead of restarting the executable at
its entrypoint. The data is load-able if the file has "SC" and "MCX1" IDs in the
title sector, and the 01h,00h,"SE" ID in the snapshot region.<br/>
The snapshot loader is bugged (at least in the "110" version):<br/>

- It loads User RAM from the wrong sectors: User RAM is saved to offset
  200h..7FFh of the snapshot region, but gets loaded from offset 000h..5FFh. So
  the data is moved by 200h bytes, and the old content of 600h..7FFh (including
  the user stack) is lost.
- It jumps directly to the User Mode return address without resetting the SWI
  stack. When loading the snapshot from within the GUI, 34h bytes (of 74h bytes)
  remain allocated on that stack until starting another file or the GUI.



##   Pocketstation SWI Date/Time/Alarm Functions
#### SWI 0Ch - SetBcdDateTime(date,time)
Sets the time and date, the parameters have the same format as SWI 0Dh
and SWI 0Eh return values (see there). The SWI 0Ch return value contains only
garbage (r0=RTC\_DATE/10000h).<br/>

#### SWI 0Dh - GetBcdDate()
```
  0-7   Day     (01h..31h, BCD)
  8-12  Month   (01h..12h, BCD)
  16-31 Year    (0000h..9999h, BCD)
```
Returns the current date. The lower 24bit are read from RTC\_DATE. The century
in the upper 8bit is read from Kernel RAM.<br/>

#### SWI 0Eh - GetBcdTime()
```
  0-7   Seconds     (00h..59h, BCD)
  8-15  Minutes     (00h..59h, BCD)
  16-23 Hours       (00h..23h, BCD)
  24-31 Day of week (1=Sunday, ..., 7=Saturday)
```
Returns the current time and day of week, read from RTC\_TIME.<br/>

#### SWI 13h - GetPtrToAlarmSetting()
Returns a pointer to a 64bit value in Kernel RAM. The upper word (Bit32-63)
isn't actually used by the BIOS, except that the bu\_cmd FUNC2 does transfer
the whole 64bits. The meaning of the separate bits is:<br/>
```
  0-7   Alarm Minute    (00h..59h, BCD)
  8-15  Alarm Hour      (00h..23h, BCD)
  16    Alarm Enable    (0=Off, 1=On)
  17    Button Lock     (0=Normal, 1=Lock) (pressing all 5 buttons in GUI)
  18-19 Volume Shift    (0=Normal/Loud, 1=Medium/Div4, 2=Mute/Off)
  20-22 Not used        (should be zero)
  23    RTC Initialized (0=Not yet, 1=Yes, was initialized from within GUI)
  24-31 Not used        (should be zero)
  32-63 Pointer to 8x8 BIOS Charset (characters "0"..."9" plus strange symbols)
```
The RTC hardware doesn't have a hardware-based alarm feature. Instead, the
alarm values must be compared with the current time by software. Alarm is
handled only by the GUI portion of the BIOS. The Kernel doesn't do any alarm
handling, so alarm won't occur while a game is executed, unless the game
contains code that handles alarm.<br/>
Games are usually using only the lower 16bit of the charset address, ORed with
04000000h (although the full 32bit is stored in RAM).<br/>
```
  CHR(00h..09h) = Digits "0..9"
  CHR(0Ah) = Space " "
  CHR(0Bh) = Colon ":"
  CHR(0Ch) = Button Lock (used by Final Fantasy 8's Chocobo World)
  CHR(0Dh) = Speaker Medium; or loud if followed by chr(0Eh)
  CHR(0Eh) = Speaker Loud; to be appended to chr(0Dh)
  CHR(0Fh) = Speaker Off
  CHR(10h) = Battery Low (used by PocketMuuMuu's Cars)
  CHR(11h) = Alarm Off
  CHR(12h) = Alarm On
  CHR(13h) = Memory Card symbol
```



##   Pocketstation SWI Flash Functions
#### SWI 10h - FlashWritePhysical(sector,src)
Writes 80h-bytes at src to the physical sector number (0..3FFh, originated at
08000000h), and does then compare the written data with the source data.
Returns 0=okay, or 1=failed.<br/>

#### SWI 03h - FlashWriteVirtual(sector,src)
The sector number (0..3FFh) is a virtual sector number (originated at
02000000h). The function uses the F\_BANK\_VAL settings to translate it to a
physical sector number, and then writes the 80h-bytes at src to that location
(via the FlashWritePhysical function). Returns 0=okay, or 1=failed. The return
value is 1 if the write failed, or if the sector number exceeded the filesize aka
the virtually mapped memory region.<br/>

#### SWI 0Ah - FlashReadSerial()
Returns the 32bit value from the two 16bit F\_SN registers (see F\_SN for
details).<br/>

#### SWI 0Fh - FlashWriteSerial(serial\_number)    ;old BIOS only!
Changes the 32bit F\_SN value in the "header" region of the FLASH memory. The
function also rewrites the F\_CAL value, but it simply rewrites the old value,
so it's left unchanged. The function isn't used by the BIOS, and no game was found
that uses it. No return value (always returns r0=0).<br/>
This function is supported by the old "061" version BIOS only. On the newer
"110" version, the function is padded with jump opcodes which hang the CPU in
endless loops.<br/>

#### SWI 18h - FlashReadWhateverByte(sector)
Returns [8000000h+sector\*80h+7Eh] AND 00FFh. In the directory sectors, that
byte is usually zero; it is the application/data ID flag set by libmcx
McxExecFlag (see BU Command 57h).<br/>



##   Pocketstation SWI Useless Functions
#### SWI 00h - Reset()   ;don't use, destroys RTC settings
Reboots the pocketstation, similar to when pressing the Reset button. Don't
use it, for two reasons.<br/>
First, the BIOS bootcode resets the RTC registers and the alarm/century settings
in RAM, without any good reason. The new values are Time 00:00:00, Date 01 Jan
1999, and Alarm 00:00 disabled. After reset, the user would need to re-enter
these values.<br/>
Second, the function is rather unstable. It jumps to address 00000000h in RAM,
which should usually redirect to 04000000h in ROM. However, most pocketstation
games are programmed in C language, usually without much understanding of
whether/why/how to initialize pointers. So there's a good probability that one
of the recently executed games has accidentally destroyed the reset vector at
[00000000h] in battery-backed RAM.<br/>

#### SWI 14h - GetPtrToPtrToSwiTable()
Returns a pointer to a word in RAM, which contains another pointer which
usually points to the SWI table in ROM. Changing that word could be used for
setting up a custom SWI table in FLASH or in RAM, although that is not very
useful. When doing that, one must restore the original setting before returning
control to the GUI or to another executable. The setting isn't automatically
restored.<br/>

#### SWI service routine
The default SWI service routine is shown below. It relies on two details that
are explained after the listing.<br/>
```arm
push {r1-r12, lr} @ Backup SVC-mode registers
mrs r12, spsr     @ Old CPSR in r12
nop

@ Check if we were previously in Thumb mode
@ And adjust LR accordingly to fetch the SWI comment field
tst r12, #0x20
subeq lr, #2
sub lr, #2

@ Fetch the comment field
ldrh r12, [lr]
and r12, #0xFF

@ Load function pointer for SWI handler and call it
mov lr, #0xE0 ; Pointer to SWI table in LR
ldr r11, [lr]
add r11, r11, r12, lsl #2 @ r11 = &swi_table[comment]
ldr r11, [r11] @ Get function pointer
mov lr, pc     @ Set LR to return address
bx r11         @ Call SWI handler

@ Restore SVC regs, return from SWI service routine and restore SPSR into CPSR
pop {r1-r12, pc}^
```
It's important that the SWI service routine uses a 16-bit load to fetch the
comment field, as most memory on the Pocketstation can't be safely read using
`ldrb`. Any custom handler needs to do the same, otherwise it won't work on real
hardware.<br/>
For emulator developers: The last `pop` relies on an ldm edge case (S bit set
with r15 in rlist). It restores registers properly and then does CPSR =
SPSR.<br/>

##   Pocketstation BU Command Summary
The Pocketstation supports the standard Memory Card commands (Read Sector,
Write Sector, Get Info), plus a couple of special commands. As on normal memory
cards, the address byte is 81h plus the Multi Tap slot in the low nibble (81h
for a directly connected card).<br/>

#### BU Command Summary
```
  50h  Change a FUNC 03h related value or so
  51h  N/A
  52h  Standard Read Sector command
  53h  Standard Get ID command
  54h  N/A
  55h  N/A
  56h  N/A
  57h  Standard Write Sector command
  58h  Probe PDA connection status (reply 01h,01h)
  59h  Prepare File Execution with Dir_index, and Parameter
  5Ah  Get Dir_index, ComFlags, F_SN, Date, and Time
  5Bh  Execute Function and transfer data from Pocketstation to PSX
  5Ch  Execute Function and transfer data from PSX to Pocketstation
  5Dh  Execute Custom Download Notification Function   ;via SWI 01h with r0=3
  5Eh  Get-and-Send ComFlags.bit1,3,2
  5Fh  Get-and-Send ComFlags.bit0
```
Commands 5Bh and 5Ch can use the following functions:<br/>
```
  FUNC 00h - Get or Set Date/Time           ;sceMcxDevRtc
  FUNC 01h - Get or Set Memory Block        ;sceMcxDevMem
  FUNC 02h - Get or Set Alarm/Flags         ;sceMcxDevUifs
  FUNC 03h - Custom Function 3              ;via SWI 17h, GetPtrToFunc3addr()
  FUNC 80h..FFh - Custom Functions 80h..FFh ;via Function Table in File Header
```
Sony calls FUNC 00h..02h the reserved device numbers (RTC read/write, PDA memory
read/write, and user interface status read/write), and the FUNC 80h..FFh table
in the file header the device entry table.<br/>
Sony calls the Pocketstation "PDA". The names below are the functions in Sony's
PSX-side PDA library (libmcx) that send each command:<br/>
```
  50h  Not sent by any libmcx function
  52h  McxExecFlag (read directory frame)
  53h  McxGetInfo (undocumented)
  57h  McxExecFlag (write directory frame)
  58h  McxCardType (via undocumented McxGetMcxInfo)
  59h  McxGetApl, McxExecApl
  5Ah  McxAllInfo
  5Bh  McxReadDev, McxGetTime, McxGetMem, McxGetSerial, McxGetUIFS
  5Ch  McxWriteDev, McxSetTime, McxSetMem, McxSetLED, McxSetUIFS
  5Dh  McxShowTrans, McxHideTrans
  5Eh  McxCurrCtrl
  5Fh  McxFlashAcs
```



##   Pocketstation BU Standard Memory Card Commands
For general info on the three standard memory card commands (52h, 53h, 57h),
and for info on the FLAG response value, see:<br/>
[Memory Card Read/Write Commands](controllersandmemorycards/memory-card-read-write-commands.md#memory-card-readwrite-commands)<br/>

#### BU Command 52h (Read Sector)
Works much as on normal memory cards, except that, on the Pocketstation, the
Read Sector command returns 00h as dummy values, instead of the "(pre)" dummies
that occur on normal memory cards.<br/>
The Read Sector command does reproduce the delay that occurs between the 5Ch and
5Dh bytes, similar to normal original Sony memory cards. Maybe original cards
did actually do something during that delay period. The pocketstation BIOS simply
spends the time in a wait loop, maybe for compatibility with original
cards.<br/>

#### BU Command 53h (Get ID)
The Get ID command (53h) returns exactly the same values as normal original
Sony memory cards. libmcx sends it in the undocumented McxGetInfo function.<br/>

#### BU Command 57h (Write Sector)
The normal responses of the Write Sector command are 47h="G"=Good,
4Eh="N"=BadChecksum, and FFh=BadSector. The Pocketstation has two additional
error codes (see below for details):<br/>
```
  FDh Reject write to write-protected Broken Sector region (sector 16..55)
  FEh Reject write to Directory Entries of currently executed file
```
FDh takes precedence over the checksum result: a write to a protected sector
returns FDh even when its checksum is bad.<br/>
And, like Read Sector, it returns 00h instead of "(pre)" as dummy values.<br/>

#### McxExecFlag (Directory Byte 7Eh)
libmcx uses the standard Read and Write Sector commands only in
McxExecFlag(block,exec) ("Set the PDA application / data ID flag"), with
block=1..15. It reads that directory frame with command 52h, sets byte 7Eh to
the flag value and byte 7Fh to the new XOR checksum, and writes the frame back
with command 57h. The
Pocketstation can read that byte via SWI 18h.<br/>

#### Write Error Code FEh (Directory Entries of currently executed file)
The FEh error code is intended to prevent the PSX bootmenu (or other PSX games)
from deleting the currently executed file. Deleting it would crash the
pocketstation once the deleted region gets overwritten by a new file.<br/>
The PSX bootmenu and normal PSX games do not recognize the new FEh error code.
The pocketstation does therefore additionally set FLAG.3 (new card), which
should be understood by all PSX programs.<br/>
The FEh error code occurs only on directory sectors of the file, not on its
data blocks. However, other PSX games should never modify files that belong to
other games. So there should be no compatibility problem with other PSX
programs that aren't aware of the file containing currently executed code.<br/>
However, the game that has created the executable pocketstation file must be
aware of that situation. If the file is broken into a Pocketstation Executable
region and a PSX Gameposition region, then it may modify the Gameposition data
even while the Executable is running. If the PSX wants to overwrite the
executable then it must first ensure that it isn't executed. One way is to
retrieve the dir\_index of the currently executed file via BU Command 5Ah, and to
compare it against the first block number in the file's FCB at the PSX side. For
file handle "fd", the first block is found at "[104h]+fd\*2Ch+24h" in PSX
memory.<br/>

#### Write Error Code FDh (write-protected Broken Sector region, sector 16..55)
The write-protection is enabled by ComFlags.bit10, which can be set/cleared via
BU Command 5Dh. That bit should be set before writing Pocketstation executables.
The reason is that the Virtual Memory banking granularity is 2000h bytes. This
allows to map whole blocks only, but cannot map single sectors, which would be
required for files with broken sector replacements.<br/>
Unlike Error FEh, this error code doesn't set FLAG.3 for notifying normal PSX
programs about the error. That is no problem, since normally Error FDh should
never occur, because ComFlags.10 is usually zero. For more info on ComFlags.10,
see SWI 0Bh aka ClearComFlagsBit10(), and BU Command 5Dh.<br/>



##   Pocketstation BU Basic Pocketstation Commands
#### BU Command 50h (Change a FUNC 03h related value or so)
```
  Send Reply Comment
  81h  N/A   Memory Card Access
  50h  FLAG  Send Command 50h
  VAL  00h   Send new [0CAh], receive length of following data (00h)
```
SWI 05h resets that value together with the FUNC 03h address, but the kernel and
GUI never read it (in the "110" version), so the command has no effect.<br/>
Not sent by any libmcx function.<br/>

#### BU Command 58h (Probe PDA connection status)
```
  Send Reply Comment
  81h  N/A   Memory Card Access
  58h  FLAG  Send Command 58h
  (0)  02h   Send dummy/zero, receive length of following data (02h)
  (0)  01h   Send dummy/zero, receive whatever value           (01h)
  (0)  01h   Send dummy/zero, receive another value            (01h)
```
Sent by libmcx McxCardType ("Probe PDA connection status"), via the
undocumented McxGetMcxInfo, which stores the two reply bytes after the length
byte. McxCardType returns success when a PDA was detected, and McxErrInvalid
for a plain memory card. McxErrInvalid also means a communication failure, so
LibRef says to retry before concluding it is a memory card.<br/>

#### BU Command 59h (Prepare File Execution with Dir\_index, and Parameter)
```
  Send Reply Comment
  81h  N/A   Memory Card Access
  59h  FLAG  Send Command 59h
  (0)  06h   Send dummy/zero, receive length of following data (06h)
  NEW  OLD   Send new dir_index.8-15, receive old dir_index.8-15
  NEW  OLD   Send new dir_index.0-7, receive old dir_index.0-7
  PAR  (0)   Send exec_parameter.0-7, receive dummy/zero
  PAR  (0)   Send exec_parameter.8-15, receive dummy/zero
  PAR  (0)   Send exec_parameter.16-23, receive dummy/zero
  PAR  (0)   Send exec_parameter.24-31, receive dummy/zero
```
The new dir\_index can be the following:<br/>
```
  0000h..000Fh --> Request to Start GUI or File (with above parameter bits)
  0010h..FFFDh --> Not used, acts same as FFFFh (see below)
  FFFEh --> Request to Destroy RTC and Start GUI (with parameter 00000000h)
  FFFFh --> Do nothing (transfer all bytes, but don't store the new values)
```
Upon dir\_index=0000h (Start GUI) or 0001..000Fh (start file), a request flag in
ComFlags.11 is set. The GUI does handle that request, but the Kernel doesn't
handle it, so it must be handled in the game: Check ComFlags.11 in your
mainloop, and call DoExecute when that bit is set. There's no need to call
PrepareExecute, since that was already done by the BU Command.<br/>
Caution: When dir\_index=0000h, then &lt;param\> should be a value that does
not erase the RTC time/date (eg. 10h or 20h). Most other values do erase the
RTC, see SWI 08h for details.<br/>
Upon dir\_index=FFFEh, a similar request flag is set in ComFlags.30. The Kernel
(not the GUI) does handle that request in its FIQ handler. The request is to
reset the RTC time/date and to start the GUI with uninitialized irq/svc stack
pointers, so this bugged feature shouldn't ever be used.<br/>
Finally, dir\_index=FFFFh allows to read the current dir\_index value, which could
be also read via BU Command 5Ah.<br/>
libmcx McxGetApl sends dir\_index=FFFFh and returns the current dir\_index.
McxExecApl(aplno,arg) ("Execute a PDA application") sends aplno as dir\_index
and arg as parameter; a negative aplno is sent as FFFEh.<br/>

#### BU Command 5Ah (Get Dir\_index, ComFlags, F\_SN, Date, and Time)
```
  Send Reply Comment
  81h  N/A   Memory Card Access
  5Ah  FLAG  Send Command 5Ah
  (0)  12h   Send dummy/zero, receive length of following data (12h)
  (0)  INDX  Send dummy/zero, receive curr_dir_index.bit8-15   (00h)
  (0)  INDX  Send dummy/zero, receive curr_dir_index.bit0-7    (00h..0Fh)
  (0)  FLG   Send dummy/zero, receive ComFlags.bit0            (00h or 01h)
  (0)  FLG   Send dummy/zero, receive ComFlags.bit1            (00h or 01h)
  (0)  FLG   Send dummy/zero, receive ComFlags.bit3            (00h or 01h)
  (0)  FLG   Send dummy/zero, receive ComFlags.bit2            (00h or 01h)
  (0)  SN    Send dummy/zero, receive F_SN.bit0-7              (whatever)
  (0)  SN    Send dummy/zero, receive F_SN.bit8-15             (whatever)
  (0)  SN    Send dummy/zero, receive F_SN.bit16-23            (whatever)
  (0)  SN    Send dummy/zero, receive F_SN.bit24-31            (whatever)
  (0)  DATE  Send dummy/zero, receive BCD Day                  (01h..31h)
  (0)  DATE  Send dummy/zero, receive BCD Month                (01h..12h)
  (0)  DATE  Send dummy/zero, receive BCD Year                 (00h..99h)
  (0)  DATE  Send dummy/zero, receive BCD Century              (00h..99h)
  (0)  TIME  Send dummy/zero, receive BCD Second               (00h..59h)
  (0)  TIME  Send dummy/zero, receive BCD Minute               (00h..59h)
  (0)  TIME  Send dummy/zero, receive BCD Hour                 (00h..23h)
  (0)  TIME  Send dummy/zero, receive BCD Day of Week          (01h..07h)
```
At midnight, the function may accidentally return the date for the old day, and
the time for the new day.<br/>
Sent by libmcx McxAllInfo ("Get all PDA information"), which stores the 18
bytes in a state buffer.<br/>

#### BU Command 5Eh (Get-and-Send ComFlags.bit1,3,2)
```
  Send Reply Comment
  81h  N/A   Memory Card Access
  5Eh  FLAG  Send Command 5Eh
  (0)  03h   Send dummy/zero, receive length of following data (03h)
  NEW  OLD   Send new ComFlags.bit1, receive old ComFlags.bit1 (00h or 01h)
  NEW  OLD   Send new ComFlags.bit3, receive old ComFlags.bit3 (00h or 01h)
  NEW  OLD   Send new ComFlags.bit2, receive old ComFlags.bit2 (00h or 01h)
```
Sent by libmcx McxCurrCtrl(sound,infred,led) ("Control current capacity"),
with each value 1=Disable or 0=Enable, sent in that order (ie. bit1=Speaker,
bit3=Infrared, bit2=LED).<br/>

#### BU Command 5Fh (Get-and-Send ComFlags.bit0)
```
  Send Reply Comment
  81h  N/A   Memory Card Access
  5Fh  FLAG  Send Command 5Fh
  (0)  01h   Send dummy/zero, receive length of following data (01h)
  NEW  OLD   Send new ComFlags.bit0, receive old ComFlags.bit0 (00h or 01h)
```
Sent by libmcx McxFlashAcs(mode) ("Set a PDA application's flash memory write
priority"). Mode 0 allows communication to be suspended so that the PDA
application can write to flash, mode 1 disables flash writing.<br/>



##   Pocketstation BU Custom Pocketstation Commands
#### BU Command 5Bh (Execute Function and transfer data from Pocketstation to PSX)
```
  Send Reply Comment
  81h  N/A   Memory Card Access
  5Bh  FLAG  Send Command 5Bh
  FUNC FFh   Send Function Number, receive FFh (indicating variable length)
  (0)  LEN1  Send dummy/zero, receive length of parameters (depending on FUNC)
  ...  (0)   Send parameters (LEN1 bytes), and receive dummy/zero
   <-------- at this point, the function is executed for the first time
  (0)  LEN2  Send dummy/zero, receive length of data (depending on FUNC)
  (0)  ...   Send dummy/zero, receive data (LEN2 bytes) from pocketstation
  (0)  FFh   Send dummy/zero, receive FFh
   <-------- at this point, the function is executed for the second time
```
See below for more info on the FUNC value and the corresponding functions.<br/>
Sent by libmcx McxReadDev(dev,param,data) ("Read from the PDA device"), with
dev=FUNC. The wrappers are McxGetTime (FUNC 00h), McxGetMem (FUNC 01h, address
and length, max 80h bytes), McxGetSerial (FUNC 01h, reads 4 bytes at 06000300h,
F\_SN), and McxGetUIFS (FUNC 02h).<br/>

#### BU Command 5Ch (Execute Function and transfer data from PSX to Pocketstation)
```
  Send Reply Comment
  81h  N/A   Memory Card Access
  5Ch  FLAG  Send Command 5Ch
  FUNC FFh   Send Function Number, receive FFh (indicating variable length)
  (0)  LEN1  Send dummy/zero, receive length of parameters (depending on FUNC)
  ...  (0)   Send parameters (LEN1 bytes), and receive dummy/zero
   <-------- at this point, the function is executed for the first time
  (0)  LEN2  Send dummy/zero, receive length of data (depending on FUNC)
  ...  (0)   Send data (LEN2 bytes) to pocketstation, receive dummy/zero
  (0)  FFh   Send dummy/zero, receive FFh
   <-------- at this point, the function is executed for the second time
```
See below for more info on the FUNC value and the corresponding functions.<br/>
Sent by libmcx McxWriteDev ("Write to a PDA device"). The wrappers are
McxSetTime (FUNC 00h), McxSetMem (FUNC 01h), McxSetLED (FUNC 01h, writes one
byte 02h to 0D800008h for LED on, or to 0D800004h for LED off, ie. IOP\_START
or IOP\_STOP bit1), and McxSetUIFS (FUNC 02h). McxSetTime reorders its time
argument into the FUNC 00h byte order (day, month, year, century, second,
minute, hour, day of week), and sends the day of week plus 1.<br/>

#### BU Command 5Dh (Execute Custom Download Notification Function)
Can be used to notify the GUI about following "download" operations (or uploads
or other BU commands). It can also notify games that do support this
function.<br/>
BU commands are handled inside of the kernel's FIQ handler. That means both IRQs
and FIQs are disabled during a BU command transmission, so any IRQ or FIQ based
audio frequency generators will freeze during BU commands. To avoid distorted
noise, it's best to disable sound for the duration specified in bit0-7. If the
PSX finishes before the originally specified duration has expired, then it can
resend this command with bit8=1 to notify the pocketstation that the "download"
has completed.<br/>
```
  Send Reply Comment
  81h  N/A   Memory Card Access
  5Dh  FLAG  Send Command 5Dh
  (0)  03h   Send dummy/zero, receive length of following data (03h)
  VAL  (0)   Send receive value.16-23 (whatever), receive dummy/zero
  VAL  (0)   Send receive value.8-15 (download flags), receive dummy/zero
  VAL  (0)   Send receive value.0-7 (download duration), receive dummy/zero
```
The Download Notification callback address can be set via SWI 01h,
SetCallbacks(3,proc), see there for details. At the kernel side, the function
execution is like so:<br/>
```
  If value.8-15 = 00h, then ComFlags.bit10=1, else ComFlags.bit10=0.
  If download_callback<>0 then call download_callback with r0=value.0-23.
```
In the GUI, the bu\_cmd\_5dh\_hook/callback handles parameter bits like so (and
games should probably handle those bits in the same fashion, too):<br/>
```
  bit0-7  download duration   (in seconds)
  bit8    download finished   (0=no, 1=yes, cancel any old/busy duration)
  bit9-23 not used by gui
```
If PSX games send any of the standard commands (52h,53h,57h) to access the
memory card without using command 5Dh, then the GUI automatically sets the duration
to 01h (and pauses sound only for that short duration).<br/>
Sent by libmcx McxShowTrans(dir,timeout) and McxHideTrans ('Show/Hide the
"data transfer" display'). The first value byte is dir (00h=PDA to PSX,
other=PSX to PDA), the last is the timeout. McxHideTrans sends the byte after
dir (value.8-15) as 01h.<br/>

#### FUNC 00h - Get or Set Date/Time (FUNC0)
LEN1 is 00h (no parameters), and LEN2 is 08h (eight data bytes):<br/>
```
  DATE  Get or Send BCD Day         (01h..31h)
  DATE  Get or Send BCD Month       (01h..12h)
  DATE  Get or Send BCD Year        (00h..99h)
  DATE  Get or Send BCD Century     (00h..99h)
  TIME  Get or Send BCD Second      (00h..59h)
  TIME  Get or Send BCD Minute      (00h..59h)
  TIME  Get or Send BCD Hour        (00h..23h)
  TIME  Get or Send BCD Day of Week (01h..07h)
```
At midnight, the function may accidentally return the date for the old day, and
the time for the new day.<br/>

#### FUNC 01h - Get or Set Memory Block (FUNC1)
LEN1 is 05h (five parameter bytes):<br/>
```
  ADDR  Send Pocketstation Memory Address.bit0-7
  ADDR  Send Pocketstation Memory Address.bit8-15
  ADDR  Send Pocketstation Memory Address.bit16-23
  ADDR  Send Pocketstation Memory Address.bit24-31
  LEN2  Send Desired Data Length (00h..80h, automatically clipped to max=80h)
```
LEN2 is variable (using the 5th byte of the above parameters):<br/>
```
  ...   Get or Send LEN2 Data byte(s), max 80h bytes
```
Can be used to write to RAM. When you know what you are doing, it can possibly
also be used to write to I/O ports. In the read direction it can read almost
anything: RAM, BIOS ROM, I/O Ports, Physical and Virtual FLASH memory.<br/>
Trying to read unmapped Virtual FLASH causes a Data Abort exception, and the
kernel's abort handler hangs in an endless loop. So that region may be read only if
a file is loaded. Check via BU Command 5Ah that dir\_index isn't zero, and take
care not to exceed the filesize of that file.<br/>
BUG: When sending more than 2 data bytes in the PSX-to-Pocketstation direction,
then ADDR must be word-aligned. The BIOS tries to handle odd destination
addresses, but when doing that, it messes up the alignment of another internal
pointer.<br/>

#### FUNC 02h - Get or Set Alarm/Flags (FUNC2)
LEN1 is 00h (no parameters), and LEN2 is 08h (eight data bytes):<br/>
```
  DATA  Get or Send Alarm.bit0-7,   Alarm Minute    (00h..59h, BCD)
  DATA  Get or Send Alarm.bit8-15,  Alarm Hour      (00h..23h, BCD)
  DATA  Get or Send Alarm.bit16-23, Flags, see SWI 13h, GetPtrToAlarmSetting()
  DATA  Get or Send Alarm.bit24-31, Not used (usually 00h)
  DATA  Get or Send Alarm.bit32-39, BIOS Charset Address.0-7
  DATA  Get or Send Alarm.bit40-47, BIOS Charset Address.8-15
  DATA  Get or Send Alarm.bit48-55, BIOS Charset Address.16-23
  DATA  Get or Send Alarm.bit56-63, BIOS Charset Address.24-31
```
Changing the alarm value while the GUI is running needs a workaround. The GUI
copies the alarm setting to User RAM when it gets started, and that copy isn't
affected by FUNC2. So the GUI believes that the old alarm setting does still
apply, and writes those old values back to Kernel RAM when leaving the GUI. The
only workaround is:<br/>

1. Test if the GUI is running. If so, restart it via Command 59h with
   dir\_index=0, and param=0120h or similar, ie. with param.bit8 set.
2. Execute FUNC2.
3. Restart the GUI again, this time with param.bit8 zero.

Sony's field names for this data (user interface status, UIFS) are AMin
(bit0-7), AHour (bit8-15), Alarm (bit16), KeyLock (bit17), Volume (bit18-19),
AreaCode (bit20-22, read-only), RtcSet (bit23), and Font (the charset address,
read-only).<br/>

#### FUNC 03h - Custom Function 3 (aka FUNC3)
LEN1 is 04h (fixed) (four parameter bytes):<br/>
```
  VAL   Send Parameter Value.bit0-7
  VAL   Send Parameter Value.bit8-15
  VAL   Send Parameter Value.bit16-23
  VAL   Send Parameter Value.bit24-31
```
LEN2 is variable (depends on the return value of the 1st function call):<br/>
```
  ...   Get or Send LEN2 Data byte(s)
```
The function address can be set via SWI 17h, GetPtrToFunc3addr(). See
[SWI 17h](#pocketstation-swi-communication-functions) for details, and for when
the address is automatically reset to 0000h.<br/>
Before using FUNC 03h one must somehow ensure that the desired file is loaded,
and that it has initialized the function address via SWI 17h. Otherwise the
pocketstation would crash.<br/>
Note: The POC-XBOO circuit uses FUNC3 to transfer TTY debug messages.<br/>

#### FUNC 80h..FFh - Custom Function 80h..FFh
LEN1 is variable (depends on the LEN1 value in Function Table in File Header):<br/>
```
  ...   Send LEN1 Parameter Value(s), max 80h bytes (destroys Kernel when >80h)
```
LEN2 is variable (depends on the return value of the 1st function call):<br/>
```
  ...   Get or Send LEN2 Data byte(s), max 80h bytes (clipped to max=80h)
```
The function addresses (and LEN1 values) are stored in the Function Table in FLASH
memory (see Pocketstation File Header for details).<br/>
```
      ;above LEN1 should be 00h..80h (the parameters are stored
      ;in an 80h-byte buffer in kernel RAM, so LEN1=81h..FFh would
      ;destroy the kernel RAM that is located after that buffer)
```
Before using FUNC 80h..FFh one must somehow ensure that the desired file is
loaded, ie. that the function table with the desired functions is mapped to
flash memory. The kernel (at least the "110" version) aborts the command if no
file is loaded (dir\_index=0), but doesn't check if the table of the loaded file has
that function, the pocketstation would probably crash in that case.<br/>

#### First Function Call (Pre-Data)
Incoming parameters on 1st Function Call:<br/>
```
  r0=flags (09h=Pre-Data to PSX, or 0Ah=Pre-Data from PSX)
  r1=pointer to parameter buffer (which contains LEN1 bytes) (in Kernel RAM)
```
Return Value on 1st Function Call:<br/>
```
  r0 = Pointer to 64bit memory location (or r0=00000000h=Failed)
```
Those 64bits are:<br/>
```
  0-31    BUF2 address of data buffer (src/dst)
  32-63   LEN2 (00000000h..00000080h) (clipped to max 00000080h if bigger)
```
dst is written in 8bit units<br/>
src is read in 16bit units (and then split to 8bit units)<br/>

#### Second Function Call (Post-Data)
Incoming parameters on 2nd Function Call:<br/>
```
  r0=flags (11h=Post-Data to PSX, 12h=Post-Data from PSX; plus 04h if Bad-Data)
  r1=pointer to data buffer (which contains LEN2 bytes) (BUF2 address)
```
Return Value on 2nd Function Call:<br/>
```
  There's no return value required on 2nd call (although the kernel
  functions seem to return the same stuff as on 1st call).
```

#### Function flags (r0)
Each function has only one function vector. It is called for both To- and
From-PSX, for both Pre- and Post-Data, and also on errors. The function must
decipher the flags in r0 to figure out which of those operations it should
handle:<br/>
```
  0    To-PSX   (when used by Command 5Bh)
  1    From-PSX (when used by Command 5Ch)
  2    Error occurred during Data transfer
  3    Pre-Data
  4    Post-Data
  5-31 Not used (zero)
```
There are only six possible flag combinations:<br/>
```
  09h Pre-Data to PSX
  0Ah Pre-Data from PSX
  11h Post-Data to PSX
  12h Post-Data from PSX
  15h Post-Bad-Data to PSX
  16h Post-Bad-Data from PSX
```
The kernel doesn't call FUNC 03h if the Error bit is set (ie. Post-Bad-Data
needs to be handled only by FUNC 80h..FFh, not by FUNC 03h.)<br/>



##   Pocketstation File Header/Icons
#### Pocketstation File Content
Pocketstation files consist of the following elements (in that order):<br/>
```
  PSX Title Sector              ;80h bytes
  PSX Colored Icon(s)           ;(hdr[02h] AND 0Fh)*80h bytes
  Pocketstation Saved Snapshot  ;800h bytes if hdr[52h]="MCX1", else 0 bytes
  Pocketstation Function Table  ;(hdr[57h]*8+7Fh) AND NOT 7Fh bytes
  Pocketstation File Viewer Mono Icon     ;hdr[50h]*80h bytes
  Pocketstation Executable Mono Icon List ;hdr[56h]*8 bytes
  Body (Pocketstation Executable Code/Data, PSX Game Position, Exec-Icons)
```
The Title sector contains some information about the size of the above regions,
but not about their addresses. To find a given region, one must compute the
size of the preceding regions.<br/>

#### Special "P" Filename in Directory Sector
For pocketstation executables, the 7th byte of the filename must be a "P". For
other files that location does usually contain a "-", assuming the file uses a
standard filename, eg. "BESLES-12345abcdefgh" for a Sony licensed european
title.<br/>

#### Special Pocketstation Entries in the Title Sector at [50h..5Fh]
```
  50h 2  Number of File Viewer Mono Icon Frames (or 0000h=Use Exec-Icons)
  52h 4  Pocketstation Identifier ("MCX0"=Normal, "MCX1"=With Snapshot)
  56h 1  Number of entries in Executable Mono Icon List (01h..FFh)
  57h 1  Number of BU Command 5Bh/5Ch Get/Set Functions (00h..7Fh, usually 00h)
  58h 4  Reserved (zero)
  5Ch 4  Entrypoint in FLASH1 (ie. Fileoffset plus 02000000h) (bit0=THUMB)
```
In normal PSX files, the region at 50h..5Fh is usually zerofilled. For more
info on the standard entries in the Title Sector (and for info on Directory
Entries), see:<br/>
[Memory Card Data Format](controllersandmemorycards/memory-card-data-format.md#memory-card-data-format)<br/>

#### Snapshot Region (in "MCX1" Files only)
For a load-able snapshot the Snapshot ID must be 01h,00h,"SE". The Kernel uses
snapshots only once: After loading a snapshot, it forcefully changes the ID to
00h,00h,"SE" in FLASH memory.<br/>
```
  000h  r1..r12 (ie. without r0)
  030h  r13_usr (sp_usr)
  034h  r14_usr (lr_usr)
  038h  r15     (pc)
  03Ch  psr_fc
  040h  Snapshot ID (0xh,00h,"SE")
  044h  unused (3Ch bytes)
  200h  Copy of user RAM at 200h..7FFh
```
For MCX1 files, snapshots can be automatically loaded and saved via the SWI
09h, DoExecute function. The snapshot handling is bugged though, see the Snapshot
Notes in
[SWI Execute Functions](#pocketstation-swi-execute-functions) for details.<br/>

#### Function Table (FUNC 80h..FFh)
The table can contain 00h..7Fh entries, for FUNC 80h..FFh. Each entry occupies
8 bytes:<br/>
```
  00h 4   LEN1 (00000000h..00000080h) (destroys Kernel RAM if bigger)
  04h 4   Function Address (bit0 can be set for THUMB code)
```
If the number of table entries isn't a multiple of 10h, then the table should
be zero-padded to a multiple of 80h bytes (the following File Viewer Mono Icon
data is located on the next higher 80h-byte boundary after the Function Table).<br/>
For details see BU Commands 5Bh and 5Ch.<br/>

#### File Viewer Mono Icon
The Animation Length (0001h..any number) is stored in hdr[50h], counted in icon
frames. For the File Viewer Icon, the Animation Delay is fixed (six 30Hz units
per frame).<br/>
The File Viewer Icon is shown in the Directory Viewer. The Directory Viewer is
activated when holding the Down-button pressed for some seconds in the GUI
screen with the speaker and memory card symbols. It shows icons for all files,
including regular PSX game positions. The colored icons of those are converted
to dithered monochrome icons without any contrast optimizations, which makes
them unidentifiable.<br/>
If the animation length of the File Viewer Icon is 0000h, then the Directory
Viewer does instead display the first Executable Mono Icon.<br/>
Each icon frame is 32x32 pixels with 1bit color depth (32 words, =128 bytes),<br/>
```
  1st word = top-most scanline, 32nd word = bottom-most scanline
  bit0 = left-most pixel, bit31 = right-most pixel (0=white, 1=black)
```
A normal icon occupies 80h bytes, animated icons have more than one frame and
do occupy N\*80h bytes.<br/>

#### Executable Mono Icon List
The number of entries in the Executable Mono Icon List is specified in hdr[56h]
(usually 01h). Each entry in the Icon List occupies 8 bytes:<br/>
```
  00h 2  Animation Length (0001h..any number) (icon frames)
  02h 2  Animation Delay (N 30Hz units per icon frame)
  04h 4  Address of icon frame(s) in Virtual FLASH (at 02000000h and up)
```
The icon frame(s) can be anywhere on a word-aligned location in the file Body,
as specified in the above Address entry. The format of the frame(s) is the
same as for File Viewer Mono Icons (see there).<br/>
The Executable Icons are shown in the Executable File Selection Menu, which
occurs when pressing Left/Right buttons in the GUI. Pressing Fire button in
that menu starts the selected executable. If the Icon List has more than 1
entry, then pressing Up/Down buttons moves to the previous/next entry. This
just allows to view the corresponding icons, but doesn't have any other
purpose. Namely, the current list index is not passed to the game when starting
it.<br/>
The Executable Mono Icon List is usually zero-padded to 80h-bytes size. That
isn't actually required, the following file Body could start at any
location.<br/>

#### Entrypoint
The whole file (including the header and icons) gets mapped to 02000000h and
up. The entrypoint can be anywhere in the file Body, and it gets called with a
parameter value in r0. When started by the GUI, that parameter is always zero.
It may be nonzero when the executable was started by a game. It is then the
&lt;param\> from SWI 08h, PrepareExecute, or the &lt;param\> from BU
Command 59h.<br/>
Caution: Games (and GUI) are started with the ARM CPU running in Non-privileged
User Mode. However, there are several ways to hook IRQ/FIQ handlers, and from
there one can switch to Privileged System Mode.<br/>

#### Returning to the GUI
Games should always include a way to return to the GUI, eg. an option in the
game over screen, a key combination, a watchdog timer, and/or the docking
signal. Conventionally, games should prompt Exit/Continue when holding Fire
pressed for 5 seconds.<br/>
Without an exit to the GUI, other games could be started only by pushing the Reset
button. That is not a good idea, since the BIOS reset handler does reset the RTC
time.<br/>
The kernel doesn't pass any return address to the entrypoint (neither in R14,
nor on stack). To return control to the GUI, use SWI functions
PrepareExecute(1,0,GetDirIndex()+30h), and then DoExecute(0).<br/>



##   Pocketstation File Images
Pocketstation files are normally stored in standard Memory Card images,<br/>
[Memory Card Images](controllersandmemorycards/memory-card-images.md#memory-card-images)<br/>

#### Pocketstation specific files
Aside from those standard formats, there are two Pocketstation specific formats,
the "SC" and "SN" variants. Both contain only the raw file, without any
Directory sectors, and thus without a "BESLESP12345"-style filename string.
Without the filename, a PSX game couldn't (re-)open these files via filenames,
so they are suitable only for "standalone" pocketstation games.<br/>

#### Pocketstation .BIN Files ("SC" variant)
Contains the raw Pocketstation Executable, ie. starting with the "SC" bytes in
the title sector, followed by icons, etc. The filesize should be padded to a
2000h-byte block boundary.<br/>

#### Pocketstation .BIN Files ("SN" variant)
This is an incomplete .BIN file variant which starts with a 4-byte ID
("SN",00h,00h). The ID is directly followed by executable code, without any
title sector, and without any icons.<br/>
It seems as if the file (including the 4-byte ID) is intended to be mapped to
address 02000000h, and that the entrypoint is fixed at 02000004h (in ARM
state).<br/>
The file doesn't have a valid file header with "SC" and "MCXn" IDs, so it won't
be recognized by real hardware. The PSX BIOS would treat it as a
corrupted/deleted file. The Pocketstation BIOS would treat it as a
non-executable file. So that fileformat is apparently working only on emulators,
apparently on the one developed by SN Systems.<br/>
To use those files on real hardware, one could add a 2000h byte stub at the
beginning of the file. The stub would need valid headers, and a small executable
that remaps the "SN" data to 02000000h via the F\_BANK\_VAL registers.<br/>
Other notes on "SN" files:<br/>

- They seem to access RAM at 01000000h and up. According to the official Sony
  hardware specification, RAM is mapped to that location only after reset, until
  F\_CTRL.Bit0 gets set. The BIOS sets that bit right after reset, and accessing
  that region does then cause data aborts.
- Some games use The Undefined Instruction for TTY Output.
- Most games do unusual 8bit writes to LCD\_MODE+0 and LCD\_MODE+1.
- The games usually don't allow to return to the GUI (except by Reset).

The filesize doesn't matter. No padding to block, sector, word, or halfword
boundaries is required.<br/>



##   Pocketstation XBOO Cable
This circuit allows to connect a pocketstation to a PC parallel port. It allows
to upload executables to real hardware, and also to download TTY debug messages.
The latter is particularly useful as the 32x32 pixel LCD screen is way too small
to display any detailed status info.<br/>

#### POC-XBOO Circuit
Use a standard parallel port cable (with 36pin centronics connector or 25pin DB
connector) and then build a small adaptor like this:<br/>
```
  Pin CNTR  DB25          Pocketstation          _______________________
  ACK 10    10  --------- 1 JOYDTA              |       |       |       |
  D0  2     2   --------- 2 JOYCMD              | 9 7 6 | 5 4 3 |  2 1  | CARD
  GND 19-30 18-25 ------- 4 GND                 |_______|_______|_______|
  D1  3     3   --------- 6 /JOYSEL              _______________________
  D2  4     4   --------- 7 JOYCLK              |       |       |       |
  PE  12    12  --------- 9 /JOYACK (/IRQ7)     | 9 8 7 | 6 5 4 | 3 2 1 | PAD
  NC -------------------- 8 /JOYGUN (/IRQ10)     \______|_______|______/
  NC -------------------- 3 7.5V (rumble.supply)
  SUPPLY.5V --|>|---|>|-- 5 3.5V (VCC) (eg. PC's +5V via two 1N4001 diodes)
  SUPPLY.0V ------------- 4 GND (not needed when same as GND on CNTR/DB25)
```
The circuit is the same as for "Direct Pad Pro", with two differences. It uses a
memory card connector instead of a joypad connector. It needs +5V from the PC
power supply instead of using parallel port D3..D7 as supply.<br/>
Note: IRQ7 is optional (for faster/early timeout).<br/>

#### POC-XBOO Upload
The upload function is found in the no$gba "Utility" menu. It uploads the
executable and autostarts it via standard memory card/pocketstation commands, so
it doesn't require any special transmission software installed on the
pocketstation side.<br/>
Notes: Upload is overwriting ALL files on the memory card, and does then
autostart the first file. Upload is done as "read and write only if different".
This provides faster transfers and higher lifetime.<br/>

#### POC-XBOO TTY Debug Messages
TTY output is conventionally done by executing the ARM CPU's Undefined Opcode
with an ASCII character in R0 register. For that purpose, the undef opcode
handler should simply point to a MOVS PC,LR opcode.<br/>
That kind of TTY output works in no$gba's pocketstation emulation. It can be
also used via no$gba's POC-XBOO cable, but requires some small customization in
the executable:<br/>
First, the executable needs a "TTY+" ID in some reserved bytes of the title
sector. It tells the xboo uploader to stay in transmission mode and to keep
checking for TTY messages after the actual upload:<br/>
```
  TitleSector[58h] = "TTY+"
```
With that ID, and with the XBOO-hardware being used, the game will be started
with "TTY+" in R0. This notifies it that the XBOO hardware is present, and
that it needs to install special transmission handlers:<br/>
```arm
 ;------------------
 .data?
 org  200h
 ...
 tty_bufsiz equ 128  ;max=128=fastest (can be smaller if you are short of RAM)
 func3_info:                                       ;\ ;\
  func3_buf_base     dd 0   ;fixed="func3_buf"     ;  ;  func3_info+00h
  func3_buf_len      dd 0   ;range=0..128          ;/ ;  func3_info+04h
  func3_stack        dd 0                             ;  func3_info+08h
  func3_buffer:      defs tty_bufsiz                  ;/ func3_info+0Ch
 ptr_to_comflags     dd 0
 ...
 .code
 ...
 ;------------------
 tty_wrchr:   ;in: r0=char
  dd      0e6000010h ;=undef opcode            ;-Write chr(r0) to TTY
  bx      lr
 ;------------------
 init_tty:  ;in: r0=param (from entrypoint)
  ldr     r1,=2B595454h ;"TTY+"                ;\check if xboo-cable present
  cmp     r1,r0                                ; (r0=incoming param from
  beq     @@tty_by_xboo_cable                  ;/executable's entrypoint)
 ;- - -
  mov     r1,0                                 ;\dummy und_handler
  ldr     r2,=0e1b0f00eh  ;=movs r15,r14       ; (just return from exception,
  str     r2,[r1,04h]  ;und_handler            ;/for normal cable-less mode)
  b       @@finish
 ;---
 @@tty_by_xboo_cable:
  swi     17h  ;GetPtrToFunc3addr()            ;\
  ldr     r1,=(tty_func3_handler AND 0ffffh)   ; init FUNC3 aka TTY handler
  strh    r1,[r0]                              ;/
  ldr     r1,=func3_info                       ;\
  mov     r0,0                             ;\  ; mark TTY as len=empty
  str     r0,[r1,4]        ;func3_buf_len  ;/  ; and
  add     r0,r1,0ch ;=func3_buffer         ;\  ; init func3 base
  str     r0,[r1,0]        ;func3_buf_base ;/  ;/
  mov     r1,0                                 ;\
  ldr     r2,=0e59ff018h  ;=ldr r15,[pc,NN]    ;
  str     r2,[r1,04h]  ;und_handler            ; special xboo und_handler
  add     r2,=tty_xboo_und_handler             ;
  str     r2,[r1,24h]  ;und_vector             ;/
 @@finish:
  swi     06h ;GetPtrToComFlags()              ;\
  ldr     r1,=ptr_to_comflags                  ; get ptr to ComFlags
  str     r0,[r1]                              ;/
  bx      lr
 ;------------------
 tty_xboo_und_handler:   ;in: r0=char
  ldr     r13,=func3_info ;aka sp_und          ;-base address (in sp_und)
  str     r12,[r13,8] ;func3_stack             ;-push r12
 @@wait_if_buffer_full:                        ;\
  ldr     r12,=ptr_to_comflags                 ; ;\exit if execute file request
  ldr     r12,[r12]  ;ptr to ComFlags          ; ; ComFlg.Bit11 ("bu_cmd_59h"),
  ldr     r12,[r12]  ;read ComFlags            ; ; ie. allow that flag to be
  tst     r12,1 shl 11  ;test bit11            ; ; processed by main program,
  bne     @@exit                               ; ;/without hanging here
  ldrb    r12,[r13,4] ;func3_buf_len           ; wait if buffer full
  cmp     r12,tty_bufsiz                       ; (until drained by FIQ)
  beq     @@wait_if_buffer_full                ;/
  mov     r12,1bh+0c0h  ;mode=und, FIQ/IRQ=off ;\disable FIQ (no COMMUNICATION
  mov     cpsr_ctl,r12                         ;/interrupt during buffer write)
  ldrb    r12,[r13,4]  ;func3_buf_len          ;\
  add     r12,1        ;raise len              ; write char to buffer
  strb    r12,[r13,4]  ;func3_buf_len          ; and raise buffer length
  add     r12,0ch-1    ;=func3_buffer+INDEX    ;
  strb    r0,[r13,r12] ;append char to buf     ;/
 @@exit:
  ldr     r12,[r13,8]  ;func3_stack            ;-pop r12
  movs    r15,r14        ;return from exception (and restore old IRQ/FIQ state)
 ;------------------
 tty_func3_handler:   ;in: r0=flags, r1=ptr
  tst     r0,10h  ;test if PRE/POST data (pre: Z, post: NZ)
 ;ldreq   r1,[r1]   ;read 32bit param (aka the four LEN1 bytes of FUNC3)
  ldr     r0,=func3_info   ;ptr to two 32bit values (FUNC3 return value)
  movne   r1,0                           ;\for POST data: mark buffer empty
  strne   r1,[r0,4] ;func3_buf_len=0     ;/
  bx      lr                             ;-for PRE data: return r0=func3_info
```
Usage: Call "init\_tty" at the executable's entrypoint (with incoming R0 passed
on). Call "tty\_wrchr" to output ASCII characters.<br/>
Note: The TTY messages are supported only in no$gba debug version (not no$gba
gaming version).<br/>
