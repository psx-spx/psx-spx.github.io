#   Unpredictable Things
Normally, I/O ports should be accessed only at their corresponding size (ie.
16bit read/write for 16bit ports), and of course, only existing memory and I/O
addresses should be used. When not respecting these rules, some more or less
(un-)predictable things may happen...<br/>

For the exact bus-level semantics behind the `(w16)`/`(w32)` and `CROP` /
`IGNORE` notations in the table below (what actually lands in the
register when you do an `sb` or `sh` to a wider port, including the
SPU's asymmetric `/WR0` vs `/WR1` strobe behavior), see
[Partial-Word Writes to MMIO](partialwordwrites.md).<br/>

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
  1F8010F8h-1F8010FFh   DMA.unknown     IGNORE  IGNORE  IGNORE
  1F801100h-1F80110Bh   Timer 0         (w32)   (w32)   OK
  1F801110h-1F80111Bh   Timer 1         (w32)   (w32)   OK
  1F801120h-1F80112Bh   Timer 2         (w32)   (w32)   OK
  1F801800h-1F801803h   CDROM           OK      ?       ?
  1F801810h-1F801813h   GPU.GP0         (w32)   ?       OK
  1F801814h-1F801817h   GPU.GP1         (w32)   ?       OK
  1F801820h-1F801823h   MDEC.CMD/DTA    (w32)   (w32)   OK
  1F801824h-1F801827h   MDEC.CTRL       ?       ?       OK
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
  (i32) write full 32bits (ignored if address isn't word-aligned)
  (i16) write full 16bits (ignored if address isn't halfword-aligned)
  CROP  write only lower 16bit (and leave upper 16bit unchanged)
```
It's somewhat "legit" to use 16bit writes on 16bit registers like DRAM\_CTRL,
I\_STAT, I\_MASK, and Timer 0-2.<br/>
The GPU.GP0 and GPU.GP1 8bit entries were measured at address+3 only.<br/>
Non-4-byte aligned 8bit/16bit writes to DRAM\_CTRL do crash (probably because
the "(w32)" effect is left-shifting the value, so lower 8bit become zero).<br/>
For unaligned I/O port writes (via SWL/SWR opcodes), see
[Partial-Word Writes to MMIO](partialwordwrites.md).<br/>
The SPU can miss the lower halfword of a 32bit write, see
[Unstable and Delayed I/O](../spu/soundprocessingunitspu.md#unstable-and-delayed-io).<br/>

#### I/O Read Datasize
In most cases, I/O ports can be read in 8bit, 16bit, or 32bit units, regardless
of their size, among other things allowing to read two 16bit ports at once with a
single 32bit read. If there's only one 16bit port within a 32bit region, then
32bit reads often return garbage in the unused 16bits. Also, 8bit or 16bit VRAM
data reads via GPUREAD probably won't work? The DEV8 region can be read in 8bit,
16bit or 32bit units without an exception, whether it is configured to 8bit or
16bit databus width (measured with nothing connected).<br/>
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
[i-Cache](memorymap.md#i-cache). On an SCPH-7001, DMA2 and DMA6 transfers into RAM
neither update nor invalidate it; the other channels are not tested.<br/>
KUSEG and KSEG0 share the cache: code cached through one address also runs from
the cache through the other, old code included. The mirrors of the 2MB RAM within
the first 8MB do not share it. They use the same cache line with another tag, so
running code through a mirror fetches it from RAM again and replaces the line
(tested with the mirror at +2MB).
Code in the BIOS ROM is cached too when it runs through 9FCxxxxxh; whether
Expansion regions are cached is not tested.<br/>

#### Writebuffer Problems
The writebuffer seems to be disabled for the normal I/O area at 1F801000h,
however, it appears to be enabled for the Expansion I/O region at 1F802000h
(after writing to 1F802041h, the BIOS issues 4 dummy writes to RAM, apparently
(?) in order to flush the writebuffer). The same might apply for Expansion
Memory region at 1F000000h, although usually that region would contain ROM, so
it'd be don't care whether it is write-buffered or not.<br/>

#### CPU Load/Store Problems
XXcpuREG ---\> applies ONLY to LOAD (not to store)<br/>
Memory read opcodes take a 1-cycle delay until the data arrives at the
destination, ie. the next opcode should not use the destination register as
source operand. Usually,
when trying to do so, the second opcode would receive the OLD value - however,
if an exception occurs between the two opcodes, then the read operation
does finish: the exception handler already sees the NEW value (tested with LW,
MFC0, MFC2 and CFC2), and so does the second opcode when it is executed after
returning from an interrupt (tested with LW).<br/>

#### CPU Register Problems - R1 (AT), R26 (K0), R29 (SP)
Exception handlers cannot preserve all registers, before returning, they must
load the return address into a general purpose register (conventionally R26 aka
K0), so be careful not to use that register, unless you are 100% sure that no
interrupts and no other exceptions can occur. Some exception handlers might
also destroy R27 aka K1 (though the exception handler in the PSX Kernel leaves that
register unchanged).<br/>
Some assemblers are internally using R1 aka AT
as a scratch register for some pseudo opcodes, including for a "sw rx,imm32"
pseudo opcode (which is nearly impossible to separate from the normal "sw
rx,imm16" opcode), be careful not to use R1, unless you can trust your
assembler not to destroy that register behind your back.<br/>
The PSX Kernel uses "Full-Decrementing-Wasted-Stack", where "Wasted" means that
when calling a sub-function with N parameters, then the caller must
pre-allocate N words on stack, and the sub-function may freely use and destroy
these words; at [SP+0..N\*4-1].<br/>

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
anything useful. The BIOS never seems to use them. Writing any values to them
seems to have no effect. And reading acts somewhat unstable:<br/>
Usually returns zeros (eg. 1F801130h), except that the upper halfwords of 16bit
registers can return leftover bus data, and the first byte on a 10h-byte
boundary often returns the lower 8bit of the memory address (eg.
[FFFE0010h]=10h). The unused words of the cache control area return what was
last on the internal data bus: 32bit reads right after a store to RAM all
returned the stored value. And, when [FFFE0130h].Bit11=0, then reading from these
registers does return the 32bit opcode that is to be executed next (or at some
locations, the opcode thereafter).<br/>

#### PSX as Abbreviation for Playstation 1
In the gaming and programming scene, "PSX" is most commonly used as an abbreviation
for the original Playstation series (occasionally including PSone). Sony has
never officially used that abbreviation, however, the Playstation BIOS contains
the ASCII strings "PSX" and "PS-X" here and there. The letters "PS" are widely
believed to stand for PlayStation, and the meaning of the "X" is totally
unknown (although, actually it may stand for POSIX.1, see below).<br/>

#### PSX as Abbreviation for POSIX.1
According to JMI Software Systems, "PSX" is a trademark of theirs, and
stands for "single-user, single-group, subset of POSIX.1" (POSIX stands for
something commonly used by HLL programmers under UNIX or so). That "PSX" kernel
from JMI is available for various processors, including MIPS processors, and
like the playstation, it does include functions like "atoi", and does support
TTY access via Signetics 2681 DUART chips. The DTL-H2000 does also have
a POSIX-style "PSX\>" prompt. So, altogether, it's quite possible that Sony has
licensed the kernel from JMI.<br/>

#### PSX as Abbreviation for an Extended Playstation 2
As everybody agrees, PSX should be used only as an abbreviation for Playstation 1,
and nobody should ever use it for the Playstation 2. Well, nobody, except
Sony... despite the common use as an abbreviation for Playstation 1 (and
despite the JMI trademark)... in 2003, Sony has released a "Playstation
2 with built-in HDD/DVD Videorecorder" and called that thing "PSX" for the best
of confusion.<br/>
