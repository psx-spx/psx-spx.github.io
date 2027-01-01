#   Memory Map
#### Memory Map
```
  KUSEG     KSEG0     KSEG1
  00000000h 80000000h A0000000h  2048K  Main RAM (first 64K reserved for BIOS)
  1F000000h 9F000000h BF000000h  8192K  DEV0 expansion (ROM/RAM)
  1F800000h 9F800000h    --      1K     Scratchpad (D-Cache used as Fast RAM)
  1F801000h 9F801000h BF801000h  4K     I/O Ports
  1F802000h 9F802000h BF802000h  8K     DEV8 expansion (I/O Ports)
  1FA00000h 9FA00000h BFA00000h  2048K  DEV1 expansion (SRAM BIOS region for DTL cards)
  1FC00000h 9FC00000h BFC00000h  512K   BIOS ROM (Kernel) (4096K max)
        FFFE0000h (in KSEG2)     0.3K   Internal CPU control registers (Cache Control)
```
Additionally, there are a number of memory mirrors.<br/>

#### Additional Memory (not mapped to the CPU bus)
```
  1024K   VRAM (Framebuffers, Textures, Palettes) (with 2KB Texture Cache)
  512K    Sound RAM (Capture Buffers, ADPCM Data, Reverb Workspace)
  0.5K    CDROM controller RAM (see CDROM Test commands)
  16.5K   CDROM controller ROM (Firmware and Bootstrap for MC68HC05 cpu)
  32K     CDROM Buffer (IC303) (32Kx8) (8 sectors, BUG: only two are accessible)
  128K    External Memory Card(s)
```

#### KUSEG,KSEG0,KSEG1,KSEG2 Memory Regions
```
  Address   Name   i-Cache     Write-Queue
  00000000h KUSEG  Yes         Yes
  80000000h KSEG0  Yes         Yes
  A0000000h KSEG1  No          Yes (loads wait for it)
  C0000000h KSEG2  (No code)   No
```
Kernel Memory: KSEG1 is the normal physical memory (uncached). KSEG0 is a mirror
thereof, but with cache enabled. KSEG2 is usually intended to contain virtual
kernel memory, but in the PSX it contains Cache Control hardware registers.<br/>
User Memory: KUSEG is intended to contain 2GB virtual memory (on extended MIPS
processors). The PSX doesn't support virtual memory, and KUSEG simply contains a
mirror of KSEG0/KSEG1 in the first 512MB. Trying to access memory in the
remaining 1.5GB causes an exception.<br/>

#### i-Cache
The i-Cache can hold 4096 bytes, or 1024 instructions.<br/>
It is only active in the cached regions (KUSEG and KSEG0).<br/>
The cache is direct-mapped with 256 lines of 4 words (16 bytes) each. The cache
line index is determined by address bits [11:4], meaning addresses that differ
only in bits [31:12] map to the same line. For example, 80001234h and 800F1234h
both map to line 23h and cannot be cached simultaneously.<br/>

##### Tag format
Each cache line has a tag that stores the physical address and per-word valid
bits:
```
  Tag = physical_address[31:12] | valid[3:0]
```
The tag stores the **physical** address, not the virtual address. KUSEG
(00000000h) and KSEG0 (80000000h) accesses to the same physical location
produce identical tags. KSEG1 (A0000000h) bypasses the cache entirely.<br/>
The 4 valid bits correspond to the 4 words in the line. Bit 0 = word 0, bit 3 =
word 3. A set bit means that word contains valid cached data. After a full line
fill, all 4 bits are set (0Fh). After a tag-only flush, valid bits are cleared
but code words remain in the cache SRAM.<br/>

##### Fill behavior
On a cache miss, the CPU fills the line sequentially **from the accessed word to
the end of the line**, with no wrapping:
```
  Entry at word 0: fills words 0,1,2,3  (valid = 0Fh)
  Entry at word 1: fills words 1,2,3    (valid = 0Eh)
  Entry at word 2: fills words 2,3      (valid = 0Ch)
  Entry at word 3: fills word 3 only    (valid = 08h)
```
The IBLKSZ field in the [BIU/Cache Configuration Register](memorycontrol.md#fffe0130h-bcc-biucache-configuration-register-rw)
(bits 8-9 of FFFE0130h) limits the maximum burst length. With IBLKSZ=0 (2-word
refill), entry at word 0 fills only words 0 and 1 (valid = 03h). Entry at words
1, 2, or 3 is unaffected by IBLKSZ and always fills to end-of-line.<br/>
When the tag matches but the accessed word's valid bit is 0, the CPU treats it as
a miss too. The refill overwrites every word it covers, including words whose
valid bits were already set: a miss at word 0 replaces all 4 code words and sets
valid to 0Fh. Consecutive fills to the same line (with matching tags) OR into
the valid bits, progressively filling the line. A tag-matching miss at word 1
reads words 1 to 3 only, the same as a miss on another tag: measured with only
word 3 valid, the bus shows a three-word burst and word 0 is not read. A miss at
word 2 or 3 of a matching tag leaves the valid words before it as they are
(tested with words 0 and 1 valid).<br/>
On the bus a refill is a single DRAM page-mode burst: one /RAS cycle, with the
column advancing by one word per clock, from the accessed word to the last word
of the line. Since the valid bits are per word, code entered in the middle of a
line leaves the words before it invalid, and a later jump back to them misses
again.<br/>
Code in the BIOS ROM is cached as well when it runs through KSEG0. Tested with one
routine, a jump at word 0: only the jump and its delay slot were filled (valid
= 03h), where the same code in RAM fills all four words. One routine in the ROM of
an expansion port cartridge, run through 9F000150h, gave the same result.<br/>

##### Isolation and self-modifying code
Store instructions (SW etc.) to RAM addresses do **not** affect the i-cache.
The i-cache is completely independent of the data write path. Writing new code
to a cached address (via either KSEG0 or KSEG1) leaves the i-cache contents
unchanged. The CPU will continue to execute the stale cached instructions until
the cache is explicitly flushed. This behavior is relied upon by some games
(e.g. Formula One 2001) that load new code over themselves and expect the cache to
serve old instructions until an explicit FlushCache syscall. The loader of Formula
One 2001 copies four opcodes to 80027F00h or slightly above and calls them once. It
then unpacks the game over them and calls the same address again, without a cache
flush. The old opcodes run from the cache and jump to the entrypoint of the game.
Formula One 2000 does the same from 8002BF00h on, and Formula One 99 and Formula One
Arcade crash at the same point in an emulator without an i-cache. The loader picks
the first 16-byte line that shares no cache line with the unpacker, so that running
the unpacker doesn't push the opcodes out.<br/>

#### Scratchpad
MIPS CPUs usually have a d-Cache. In the PSX, Sony has assigned it as what's
referenced as the "Scratchpad", mapped to a fixed memory location at
1F800000h..1F8003FFh, ie. it's used as Fast RAM, rather than as cache.<br/>
The scratchpad SRAM and the data cache hardware can be reconfigured via Port
FFFE0130h: with bit 3 (RAM) cleared and bit 7 (DS) set, the scratchpad becomes
a tag-less write-on-load buffer where every cached load spills its result into
scratchpad at slot `(load_addr >> 2) AND 0FFh`. See the
[BIU/Cache Configuration Register](memorycontrol.md#fffe0130h-bcc-biucache-configuration-register-rw)
section for the full hardware-verified behavior. That includes loads from the
BIOS ROM, the expansion regions and I/O ports, when they go through KUSEG or
KSEG0. The load always reads the device, so I/O ports return their current value,
but it overwrites a scratchpad word. Since the BIOS accesses I/O ports through
KUSEG, the scratchpad can't hold data while the kernel runs in this mode.<br/>
The purpose of the scratchpad is to have a more flexible cache system available
to the programmer. Neither the kernel nor the Sony libraries use it unless asked
to, so the programmer is free to use it. Some libgs functions take a work area
address, which may be in the scratchpad.<br/>
A good example is a piece of code that does a lot of CRC computation. It can
initially load the CRC lookup table, which is exactly 1KB large, into the 1KB
scratchpad. This speeds up reads from the lookup table, while also keeping the
whole CRC code in the i-Cache. With an automatic d-Cache system this would be less
optimal: parts of the table would be evicted while reading the data to compute
the CRC of. However, unlike with an automatic d-Cache system, there are no row
burst reads, so memory throughput is still much lower than if a d-Cache was
present.<br/>
Note that the scratchpad is NOT executable. Attempts to jump to this region will cause
a bus error on the first instruction fetch (Cause.ExcCode=6, and EPC pointing into the
scratchpad). Attempting to force the scratchpad to be 
executable using bit 17 "Swap cache mode" in cop0 r12/SR does not work, and 
a bus error will still occur.<br/>
At all other addresses tested, an instruction fetch causes a bus error if a data read
there does, and only then. Code can even run from DMA registers (1F801084h) and SPU voice registers.<br/>

#### Memory Mirrors
As described above, the 512Mbyte KUSEG, KSEG0, and KSEG1 regions are mirrors of
each other. Additional mirrors within these 512MB regions are:<br/>
```
  2MB RAM can be mirrored to the first 8MB (strangely, enabled by default)
  512K BIOS ROM can be mirrored to the last 4MB (disabled by default, set DEV2 size to 16h)
  Expansion hardware (if any) may be mirrored within expansion region
  The seven DMA Control Registers at 1F8010x8h are mirrored to 1F8010xCh
```
The size of the RAM, BIOS, Expansion regions can be configured by software, for
Expansion Region it's also possible to change the base address, see:<br/>
[Memory Control](memorycontrol.md)<br/>
The Scratchpad is mirrored only in KUSEG and KSEG0, but not in KSEG1.<br/>

#### Memory Exceptions
```
  Memory Error ------> Misalignments
               (and KSEG access in User mode)
  Bus Error    ------> Unused Memory Regions (including Gaps in I/O Region)
               (unless RAM/BIOS/Expansion mirrors are mapped to "unused" area)
```
Any CPU load or store that hits an unused region raises a data bus error:
Cause.ExcCode=7, and BadVaddr is not updated. A store that faults has no effect.
The error is reported late: EPC is the address of the access instruction + 4 in
uncached code, and + 8 when the code is in the instruction cache (or + 4 with BD
set, if a branch opcode directly follows the access). When the code
after the access still has to be loaded into the cache, EPC was anywhere from the
access itself to 16 bytes after it. The distance is the same every time and
depends on the place of the access in its cache line and on branches after it:
with no branch near, it is 8, 4, 16 and 12 bytes for an access in word 0, 1, 2
and 3 of the line.<br/>
If the access is in the delay slot of a taken branch, then BD is not set, and EPC
is the branch target (uncached code), the target + 4 (code already in the cache),
or up to 12 bytes after the target (code still being loaded into the cache), so
the handler cannot find the faulting opcode from EPC.<br/>
The scratchpad is exactly 1KB: 1F800400h-1F800FFFh bus-errors, and so does
BF800000h (the scratchpad is not reachable through KSEG1).<br/>
For the gaps in the I/O region that bus-error, see
[Locked Locations](unpredictablethings.md#locked-locations-in-memory-and-io-area).
These do not: 1F801130h (reads leftover bus data), and 1F801E80h and 1F801FFCh
(read FFFFFFFFh).<br/>
The Expansion 1, Expansion 2 and BIOS regions end where the Delay/Size
registers say: accesses past the configured size bus-error, for example
1F080000h with the default 512KB Expansion 1 size, 1FC80000h past the BIOS,
and 1F802100h onwards when Expansion 2 is configured for 256 bytes.<br/>
For RAM, see [DRAM_CTRL](memorycontrol.md#1f801060h-dram_ctrl-rw-usually-00000b88h-or-00000888h).<br/>

#### Write queue
The CPU has a 4-word deep write queue. Stores go into it in every segment, KSEG1
included, and the CPU carries on while they are written out.<br/>
What a load does while stores are queued depends on the segment of the load:<br/>

- Through KUSEG and KSEG0, it does not wait for the whole queue: it can be
  performed between two of the stores, before the ones that are still waiting.
  This goes for RAM, the BIOS ROM and I/O registers. The exception is a load within
  the same 64 bytes (counted from a multiple of 64) as a queued store: it waits for
  that store. With only three RAM stores in the queue, no load was seen to go ahead
  of them: it took as long as through KSEG1.
- Through KSEG1, it waits until the queue is empty, whatever segment the stores
  went through.

So a load from one I/O register can overtake a store to another. For example, a
store to the CD-ROM Delay/Size register at 1F801018h followed by a load from
1F801800h still uses the old setting if other stores were queued in front, unless
the load goes through BF801800h. A load from the address that has just been
written always waits for that store.<br/>
This matters for hardware where the order of the accesses counts. The typical
example is the JEDEC standard to access flash, which usually does the following
sequence to read the ID of a flash chip:
```C
    base[0xAAA] = 0xAA;
    base[0x555] = 0x55;
    base[0xAAA] = 0x90;
    uint8_t mnfctrID = base[0x000];
    uint8_t deviceId = base[0x002];
```

If `base` is in KUSEG or KSEG0, the loads can go in between the stores, as they are
in other 64-byte blocks. For example, the device can see:
```
store(0xaaa, 0xaa)
store(0x555, 0x55)
load(0x000)
store(0xaaa, 0x90)
load(0x002)
```
This order was measured with SPU stores and expansion loads, with the code running
from the i-cache. It depends on the timing: with four NOPs between the last store and
the first load, all three stores came first. A flash chip was not measured. If `base`
is in KSEG1, the device sees the three stores first and then the two loads.<br/>

Therefore, going through KSEG1 is the simplest way to get the operations in program
order. This matters for loads that depend on an earlier store to a different 64-byte
block. The other way is to flush the queue before the load.<br/>

To flush the queue at once, load from any KSEG1 address, for example the first byte
at BFC00000h. The MIPS handbook effectively describes this as the official method.
The same load through 1FC00000h or 9FC00000h does not flush the queue, and neither
does a KSEG1 store, which is queued like any other.<br/>

The Sony code uses KUSEG for all hardware registers, and writes 4 dummy values
somewhere to push the earlier stores out of the queue. The SN debugger uses KSEG1
for all hardware registers, so its loads always wait for the queue.<br/>

Instruction fetches from KSEG1 do not flush the queue at once, but they give it time
to drain: the measured times fit about one queued store being written per opcode
fetched from RAM. If a routine in RAM is called through KSEG1 and its first opcode is a
load through KUSEG, that load can still overtake the last store when four or five other
stores are queued in front of it. With one NOP before the load, it came after all of
them. After a call through KSEG1 to a routine of two opcodes (JR RA and NOP) in the BIOS
ROM, the queue was empty. After the same call through 9FCxxxxxh, with the routine in the
i-cache, it was not. A call that first has to fill a cache line from RAM does not flush
the queue either. This was measured with up to six stores to I/O registers.<br/>

#### More Memory Info
For Info on Exception vectors, Unused/Garbage memory locations, I/O Ports,
Expansion ROM Headers, and Memory Waitstate Control, etc. see:<br/>
[I/O Map](iomap.md)<br/>
[Memory Control](memorycontrol.md)<br/>
[DEV0 Expansion ROM Header](../pio/expansionportpio.md#dev0-expansion-rom-header)<br/>
[Memory Map](../kernelbios/memory-map.md#memory-map)<br/>
[Memory Allocation](../kernelbios/memory-allocation.md#memory-allocation)<br/>
[COP0 - Exception Handling](../cpu/cpuspecifications.md#cop0-exception-handling)<br/>
[Unpredictable Things](unpredictablethings.md)<br/>
