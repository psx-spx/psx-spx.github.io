#   Unpredictable Things
Normally, I/O ports should be accessed only at their corresponding size (ie.
16bit read/write for 16bit ports), and of course, only existing memory and I/O
addresses should be used. When not respecting these rules, some more or less
(un-)predictable things may happen.<br/>

For the exact bus-level semantics behind the `(w16)`/`(w32)` and `CROP` /
`IGNORE` notations in the table below, see
[Partial-Word Writes to MMIO](partialwordwrites.md). That page shows what actually
lands in the register when you do an `sb` or `sh` to a wider port, including the
SPU's asymmetric `/WR0` vs `/WR1` strobe behavior.<br/>

#### I/O Write Datasize
```
  Address               Content         W.8bit  W.16bit W.32bit
  00000000h-00xFFFFFh   Main RAM        OK      OK      OK
  1F800000h-1F8003FFh   Scratchpad      OK      OK      OK
  1F801000h-1F801023h   MEMCTRL         (w32)   (w32)   OK
  1F80104xh             SIO0_xxx        (w16)   OK      CROP
  1F80105xh             SIO1_xxx        (w16)   OK      CROP
  1F801060h-1F801063h   RAM_SIZE        (w32)   (w32)   OK        (with crash)
  1F801070h-1F801077h   IRQCTRL         (w32)   (w32)   OK
  1F8010x0h-1F8010x3h   DMAx.ADDR       (w32)   (w32)   OK
  1F8010x4h-1F8010x7h   DMAx.LEN        OK      OK      OK
  1F8010x8h-1F8010xFh   DMAx.CTRL/MIRR  (w32)   (w32)   OK
  1F8010F0h-1F8010F7h   DMA.DPCR/DICR   (w32)   (w32)   OK
  1F8010F8h-1F8010FFh   DMA.state       IGNORE  IGNORE  IGNORE
  1F801100h-1F80110Bh   Timer 0         (w32)   (w32)   OK
  1F801110h-1F80111Bh   Timer 1         (w32)   (w32)   OK
  1F801120h-1F80112Bh   Timer 2         (w32)   (w32)   OK
  1F801800h-1F801803h   CDROM           OK      (w8)    (w8)
  1F801810h-1F801813h   GPU.GP0         (w32)   (w32)   OK
  1F801814h-1F801817h   GPU.GP1         (w32)   (w32)   OK
  1F801820h-1F801823h   MDEC.CMD/DTA    (w32)   (w32)   OK
  1F801824h-1F801827h   MDEC.CTRL       (w32)   (w32)   OK
  1F801C00h-1F801E7Fh   SPU             (i16)   OK      OK        (may lose lower 16bit)
  1F801E80h-1F801FFFh   SPU.UNUSED      IGNORE  IGNORE  IGNORE
  1F802020h-1F80202Fh   DUART           OK      ?       ?
  1F802041h             POST            OK      ?       ?
  FFFE0130h-FFFE0133h   CACHE.CTRL      (i32)   (i32)   OK
```
Whereas,<br/>
```
  OK    works
  (w32) write full 32bits (left-shifted if address isn't word-aligned)
  (w16) write full 16bits (left-shifted if address isn't halfword-aligned)
  (w8)  one 8bit write per byte, low byte first, all to the same port
        (or to consecutive ports, if auto increment is on in 1F801018h.Bit13)
  (i32) write full 32bits (ignored if address isn't word-aligned)
  (i16) write full 16bits (ignored if address isn't halfword-aligned)
  CROP  write only lower 16bit (and leave upper 16bit unchanged)
```
It's somewhat "legit" to use 16bit writes on 16bit registers like DRAM\_CTRL,
I\_STAT, I\_MASK, and Timer 0-2.<br/>
Non-4-byte aligned 8bit/16bit writes to DRAM\_CTRL crash the later consoles. The
"(w32)" effect shifts the value left, so the lower 8bit become zero, and without
bit 3 reads from RAM return FFFFFFFFh there, or nearly so (FBD7FFFFh was seen) (SCPH-5501, SCPH-7001). On
SCPH-1000 and SCPH-1001, where the BIOS leaves bit 3 at zero, RAM can still be
read. But an 8bit/16bit write at offset 2 or 3 also clears bits 8-11, which
selects a 1MB bank, and everything above it causes a bus error.<br/>
For unaligned I/O port writes (via SWL/SWR opcodes), see
[Partial-Word Writes to MMIO](partialwordwrites.md).<br/>
The SPU can miss the lower halfword of a 32bit write, see
[Unstable and Delayed I/O](../spu/soundprocessingunitspu.md#unstable-and-delayed-io).<br/>

#### I/O Read Datasize
In most cases, I/O ports can be read in 8bit, 16bit, or 32bit units, regardless
of their size. Among other things, this allows reading two 16bit ports at once
with a single 32bit read. If there's only one 16bit port within a 32bit region,
then 32bit reads often return garbage in the unused 16bits. An 8bit or 16bit read of
VRAM data from GPUREAD takes a whole 32bit word out of the transfer and returns only
the byte or halfword at its address, so the rest of that word is lost: `lhu` at +0
and then at +2 gives the lower half of one word and the upper half of the next.
GP1(10h) results and GPUSTAT can be read in 8bit and 16bit units without a problem. The DEV8
region can be read in 8bit, 16bit or 32bit units without an exception, whether it
is configured to 8bit or 16bit databus width (measured with nothing
connected).<br/>
There are at least some special cases:<br/>
```
  FFFE0130h-FFFE0133h  8bit and 16bit reads work ONLY from the word-aligned
                       address (returning the low byte/halfword of BCC); at
                       the other offsets they complete without exception but
                       return unrelated data
```

#### I/O Write Datasize
Performing an 8-bit or 16-bit write (`sb`/`sh`) will place the entirety of the GPR
on the bus, regardless of the write size. Therefore, the data is **not** masked.
This has an effect when performing a narrower write to a wider address, for example
the DMA controller (except DMAx.LEN), but not others such as the CD-ROM controller.

Emulators should therefore treat all access widths as having 32 bits of data, but
depending on the device perform masking/splitting (see [Memory Control](memorycontrol.md)).

The CD audio visualizer (aka Soundscope) in the SCPH-7xxx series of consoles is an
example of where this behavior is required, as it issues halfword writes to the DMA
controller addresses.


#### Cache Problems
For the size, tags and refills of the i-Cache, see
[i-Cache](memorymap.md#i-cache). DMA transfers into RAM neither update nor invalidate
it (tested with DMA1, DMA2, DMA3, DMA4 and DMA6), so old code can still run after a
DMA until the cache is flushed.<br/>
KUSEG and KSEG0 share the cache: code cached through one address also runs from
the cache through the other, old code included. The mirrors of the 2MB RAM within
the first 8MB do not share it. They use the same cache line with another tag, so
running code through a mirror fetches it from RAM again and replaces the line
(tested with the mirror at +2MB).
Code in the BIOS ROM is cached too when it runs through 9FCxxxxxh, and so is code
in the ROM of an expansion port cartridge when it runs through 9F0xxxxxh (tested
with one routine).<br/>

#### Writebuffer Problems
The write buffer is also used for the I/O area at 1F801000h: a load through KUSEG
or KSEG0 can be performed before an earlier store to an I/O register in another
64-byte block. Loads through KSEG1 wait for it, see
[Write queue](memorymap.md#write-queue).<br/>
Stores to the Expansion I/O region at 1F802000h are queued in the same way, in every
segment (measured with halfword stores to 1F802050h, an unused address). After writing to
1F802041h, the BIOS issues 4 dummy writes to RAM, apparently in order to flush the
write buffer (unsure). Stores to the Expansion Memory region at 1F000000h are
queued as well, in every segment (measured with halfword stores to 1F030000h on an
SCPH-9002, with nothing connected there).<br/>

#### CPU Load/Store Problems
See [Load Delay](../cpu/cpuspecifications.md#caution-load-delay).<br/>

#### CPU Register Problems - R1 (AT), R26 (K0), R29 (SP)
See [CPU Registers](../cpu/cpuspecifications.md#cpu-registers).<br/>

#### Locked Locations in Memory and I/O Area
```
  00800000h           ;-when Main RAM configured to end at 7FFFFFh
  1F080000h 780000h   ;-when DEV0 configured to end at 7FFFFh
  1F800400h C00h      ;-region after Scratchpad
  1F801024h 1Ch       ;\
  1F801064h 0Ch       ;
  1F801078h 08h       ;
  1F801140h 6C0h      ; gaps in I/O region
  1F801804h 0Ch       ;
  1F801818h 08h       ;
  1F801828h 3D8h      ;/
  1F802080h 1FDF80h   ;-when DEV8 configured to end at 7Fh
  1FA00004h 1FFFFCh   ;-when DEV1 configured to its default size of 1 byte
  1FC80000h 60380000h ;-when BIOS ROM configured to end at 7FFFFh
  C0000000h 3FFE0000h ;\
  FFFE0020h E0h       ; gaps in KSEG2 (cache control region)
  FFFE0140h 1FEC0h    ;/
```
Trying to access these locations generates an exception. For KSEG0 and KSEG1,
locked regions are the same as for the first 512MB of KUSEG, plus BF800000h-BF8003FFh
(the scratchpad is not reachable through KSEG1). The first word of DEV1
(1FA00000h) can be read, and returns FFFFFFFFh when nothing is connected.<br/>

#### Mirrors in I/O Area
```
  1F80108Ch+N*10h - D#_CHCR Mirrors - (N=0..6, for DMA channel 0..6)
```
Read/writeable mirrors of DMA Control registers at 1F801088h+N\*10h.<br/>

#### Garbage Locations in I/O Area
```
  1F801062h (2 bytes)  ;\
  1F801072h (2 bytes)  ; unused addresses in Memory and Interrupt Control area
  1F801076h (2 bytes)  ;/
  1F801102h (2 bytes)  ;\
  1F801106h (2 bytes)  ; unused addresses in Timer 0 area
  1F80110Ah (6 bytes)  ;/
  1F801112h (2 bytes)  ;\
  1F801116h (2 bytes)  ; unused addresses in Timer 1 area
  1F80111Ah (6 bytes)  ;/
  1F801122h (2 bytes)  ;\
  1F801126h (2 bytes)  ; unused addresses in Timer 2 area and next some bytes
  1F80112Ah (22 bytes) ;/
  1F801820h (4 bytes)  ;-read MDEC Data-Out port (if there is no data)
  FFFE0000h (32 bytes) ;\
  FFFE0100h (48 bytes) ; unused addresses in Cache control area
  FFFE0132h (2 bytes)  ; (8bit/16bit reads; a 32bit read of FFFE0130h is correct)
  FFFE0134h (12 bytes) ;/
```
Unlike all other unused I/O addresses, these addresses are unlocked (ie. they
do not trigger exceptions on access), however they do not seem to contain
anything useful. The BIOS never seems to use them. Writing to the unused words
has no effect. Writing to the upper half of a 16bit register does write to the
register: the value is shifted left by 16 bits, so its lower 16bit become zero.
Only at FFFE0132h it is ignored.<br/>
Reading returns what was last on the internal data bus, in the unused words as
well as in the upper halves of the 16bit registers:<br/>
```
  Uncached code, or [FFFE0130h].Bit11=0:
    1F80xxxxh   the second opcode after the load
    FFFExxxxh   the opcode after the load
  Code in the i-Cache:
    no other access shortly before    the address of the load itself
    a load shortly before             the word from that load
```
In cached code with a store shortly before the load, it can be the stored value or the address, depending on
the timing.<br/>

<a id="psx-as-abbreviation-for-playstation-1"></a><a id="psx-as-abbreviation-for-posix1"></a><a id="psx-as-abbreviation-for-an-extended-playstation-2"></a>
What "PSX" stands for is covered on the [home page](../../index.md#the-name-psx).<br/>
