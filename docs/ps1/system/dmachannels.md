#   DMA Channels
#### DMA Register Summary
```
  1F80108xh DMA0 channel 0  MDECin  (RAM to MDEC)
  1F80109xh DMA1 channel 1  MDECout (MDEC to RAM)
  1F8010Axh DMA2 channel 2  GPU (lists + image data)
  1F8010Bxh DMA3 channel 3  CDROM   (CDROM to RAM)
  1F8010Cxh DMA4 channel 4  SPU
  1F8010Dxh DMA5 channel 5  PIO (Expansion Port)
  1F8010Exh DMA6 channel 6  OTC (reverse clear OT) (GPU related)
  1F8010F0h DPCR - DMA Control register
  1F8010F4h DICR - DMA Interrupt register
```
These ports control DMA at the CPU-side. In most cases, you'll additionally
need to initialize an address (and transfer direction, transfer enabled, etc.)
at the remote-side (eg. at the GPU-side for DMA2).<br/>

#### 1F801080h+N\*10h - D#\_MADR - DMA base address (Channel 0..6) (R/W)
```
  0-23  Memory Address where the DMA will start reading from/writing to
  24-31 Not used (always zero)
```
In SyncMode=0, the hardware doesn't update the MADR registers: they contain the
start address even during and after the transfer. If Chopping is enabled, it
does update MADR. A higher priority DMA channel does not interrupt a SyncMode=0
transfer, see [DPCR](#1f8010f0h-dpcr-dma-control-register-rw).<br/>
In SyncMode=1 and SyncMode=2, the hardware does update MADR. It will contain the
start address of the next block or list node to transfer. At transfer end, it'll
hold the end-address in SyncMode=1, or the end marker in SyncMode=2.<br/>
In SyncMode=1, D#\_MADR and D#\_BCR written while the channel waits for DREQ
between blocks (bit 24 still set) are used from the next block on: it is read
from the written address, and the written BA is the number of blocks still to
go. Seen on DMA2, with the GPU holding DREQ off through GP1(04h)=0, and on DMA4,
with SPUCNT transfer mode set to stop.<br/>
Notes: Address bits 0-1 are writeable, but the hardware ignores them when issuing
memory fetch commands. They read back as written until the hardware updates the
register: after a SyncMode=1 block they are 0 (seen on DMA2), and in SyncMode=2
they are those of the next-node pointer.<br/>
The address counter wraps around when counting down from 000000h to FFFFFCh.
Words after the wraparound are not written to RAM (as FFFFFCh is past the
default 8 MB main RAM region). This also sets the bus error flag in DICR.<br/>

#### 1F801084h+N\*10h - D#\_BCR - DMA Block Control (Channel 0..6) (R/W)
For SyncMode=0 (ie. for OTC and CDROM):<br/>
```
  0-15  BC    Number of words (0001h..FFFFh) (or 0=10000h words)
  16-31 0     Not used (usually 0 for OTC, or 1 ("one block") for CDROM)
```
For SyncMode=1 (ie. for MDEC, SPU, and GPU-vram-data):<br/>
```
  0-15  BS    Blocksize (words) ;for GPU/SPU max 10h, for MDEC max 20h
  16-31 BA    Amount of blocks  ;ie. total length = BS*BA words
```
For SyncMode=2 (ie. for GPU-command-lists):<br/>
```
  0-31  0     Not used (should be zero) (transfer ends at END-CODE in list)
```
BC/BS/BA can be in range 0001h..FFFFh (or 0=10000h). For BS, take care not to
set the blocksize larger than the buffer of the corresponding unit can hold. GPU
and SPU both have a 16-word buffer. With more than 20h words per block, DMA1 does
not wait for the MDEC within the block: the transfer completes, but the data has
wrong words in it. On DMA2, a larger blocksize means faster transfer. On DMA4 it
makes little difference for writing: sending 80h words to the SPU takes 7800 to 8900
clks with a blocksize of 1, 2, 4, 8 or 10h. Reading 80h words takes 12200 clks with
a blocksize of 1, and 9700 to 8200 with 2 to 10h.<br/>
SyncMode=1 decrements BA to zero. SyncMode=0 with chopping enabled decrements BC
to zero. Aside from those two cases, D#\_BCR isn't changed during/after
transfer.<br/>

#### 1F801088h+N\*10h - D#\_CHCR - DMA Channel Control (Channel 0..6) (R/W)
```
  0     Transfer direction (0=device to RAM, 1=RAM to device)
  1     MADR increment per step (0=+4, 1=-4)
  2-7   Unused
  8     When 1:
        -Burst mode (SyncMode=0): enable "chopping" (cycle stealing by CPU)
        -Slice mode: locks up the whole console
        -Linked-list mode: the node headers are sent to the device along
         with the data
  9-10  Transfer mode (SyncMode)
        0=Burst (transfer data all at once after DREQ is first asserted)
        1=Slice (split data into blocks, transfer next block whenever DREQ is asserted)
        2=Linked-list mode
        3=Reserved (stored and read back on DMA0-5; starting a transfer in
          this mode while the device requests data locks up the console)
  11-15 Unused
  16-18 Chopping DMA window size (1 << N words)
  19    Unused
  20-22 Chopping CPU window size (1 << N cycles)
  23    Unused
  24    Start transfer (0=stopped/completed, 1=start/busy)
  25-27 Unused
  28    Force transfer start without waiting for DREQ
  29    In forced-burst mode, holds off the start of the transfer while set.
        In other modes, stops bit 28 from being cleared after a slice is transferred.
        No effect when transfer was caused by a DREQ.
  30    Perform bus snooping (allows DMA to read from -nonexistent- cache?)
  31    Unused
```
Bit 28 is automatically cleared upon the beginning of the transfer. This bit
needs to be set only in SyncMode=0 (and not for DMA4, where the SPU requests that
transfer too). Setting it in other SyncModes would force
the first block to be transferred instantly without DREQ, which isn't
desired.<br/>
If bits 28 and 29 are both set when starting a SyncMode=0 transfer, and there is
no DREQ, then nothing is transferred and bit 28 stays set, until bit 29 is
cleared. If there is a DREQ, then the transfer runs to its end, and bit 28 stays
set after it. Setting bit 29 when the transfer has already begun does not pause
it (all seen on DMA2).<br/>
Bit 28 forces one unit through without DREQ: the whole transfer in SyncMode=0,
one block in SyncMode=1, one list node in SyncMode=2 (RAM to device). The
SyncMode=2 case was seen on DMA2 and DMA4. On DMA3 and DMA5 in SyncMode=2, bit 28
clears but D#\_MADR stays at the list start. After the forced unit, the channel
waits for DREQ as usual.<br/>
If bits 28 and 29 are both set in SyncMode=1 or SyncMode=2, then all blocks or
nodes are sent without DREQ. At the end, bits 24 and 28 are cleared, and bit 29 is
still set (seen on DMA3, DMA4 and DMA5 in SyncMode=1, and on DMA2 in
SyncMode=2). With a DREQ, SyncMode=1 on DMA2 ends the same way.<br/>
The CDROM does not assert DREQ on DMA3, whatever BFRD says, so CDROM transfers
need bit 28 set, and normally use SyncMode=0: in SyncMode=1 with bit 29 clear,
only one block is forced and the channel then waits for a DREQ that never
comes.<br/>
A block forced into the GPU (DMA2) while GP1(04h)=0 still crosses the bus in
full, one word per cycle, same as a DREQ-paced block, but the GPU keeps only the
words whose RAM address has bit 2 set (addresses ending in 4h or Ch): these reach
VRAM, packed, at block sizes 1, 2, 3, 4, 8 and 16, stepping forwards or
backwards, and MADR still advances by the whole block. A one-word block at an
address ending in 0h or 8h writes nothing. With GP1(04h)=2 and DREQ-paced
blocks, every word is written.<br/>
In SyncMode=2 with device to RAM direction, the channel follows the headers in
RAM until the end marker and finishes, but moves no data either way.<br/>
Bit 24 is automatically cleared upon completion of the transfer. This bit must
be always set for all SyncModes when starting a transfer.<br/>
In SyncMode=1, bits 0 and 1 written while the channel waits between blocks
(with bit 24 kept set) apply from the next block on: setting bit 1 makes the
remaining blocks step down from the current D#\_MADR, and clearing bit 0 on
DMA2 makes the remaining blocks write RAM with whatever GPUREAD returns, even
though the GPU is still set up for RAM to GPU transfers.<br/>
For DMA6/OTC there are some restrictions, D6\_CHCR has only three
read/write-able bits: 24,28,30. All other bits are read-only: bit 1 is always
1 (increment=-4), and the other bits are always 0.<br/>
The OTC never asserts DREQ, so the transfer needs bits 24 and 28 both set;
the read-only bits are ignored on write, so 11000000h starts it like
11000002h. With bit 24 alone the channel stays busy and nothing is written.
With bit 28 alone nothing happens and bit 28 stays set. On completion bits 24
and 28 clear, while D6\_MADR and D6\_BCR keep the values written before the
transfer.<br/>
If bits 24 and 28 are written while DMA6 is disabled in DPCR, the transfer
starts as soon as DPCR enables the channel. The same goes for DMA4, in SyncMode=0
and, without bit 28, in SyncMode=1.<br/>
A DMA4 transfer started without bit 28 while the SPU does not request it waits, in
SyncMode=0 as well, and starts by itself once ATTR selects the transfer mode.
Bit 28 forces a block through even then, also when D4\_CHCR is written again for a
waiting transfer: a block written to the SPU like this is lost, and one read from it
is all FFFFh
(SCPH-1001, SCPH-5501, SCPH-7001).<br/>

#### 1F8010F0h - DPCR - DMA Control Register (R/W)
```
  0-2   DMA0, MDECin  Priority      (0..7; 0=Highest, 7=Lowest)
  3     DMA0, MDECin  Master Enable (0=Disable, 1=Enable)
  4-6   DMA1, MDECout Priority      (0..7; 0=Highest, 7=Lowest)
  7     DMA1, MDECout Master Enable (0=Disable, 1=Enable)
  8-10  DMA2, GPU     Priority      (0..7; 0=Highest, 7=Lowest)
  11    DMA2, GPU     Master Enable (0=Disable, 1=Enable)
  12-14 DMA3, CDROM   Priority      (0..7; 0=Highest, 7=Lowest)
  15    DMA3, CDROM   Master Enable (0=Disable, 1=Enable)
  16-18 DMA4, SPU     Priority      (0..7; 0=Highest, 7=Lowest)
  19    DMA4, SPU     Master Enable (0=Disable, 1=Enable)
  20-22 DMA5, PIO     Priority      (0..7; 0=Highest, 7=Lowest)
  23    DMA5, PIO     Master Enable (0=Disable, 1=Enable)
  24-26 DMA6, OTC     Priority      (0..7; 0=Highest, 7=Lowest)
  27    DMA6, OTC     Master Enable (0=Disable, 1=Enable)
  28-30 CPU memory access priority  (0..7) (R/W, but no effect)
  31    No effect (R/W)
```
Initial value on reset is 07654321h.<br/>
The controller picks again before every block (SyncMode 1) or list node
(SyncMode 2), among the channels requesting at that moment, and the highest
priority goes first. Among channels with the same priority, the one that was
served the longest time ago goes first. Transfers from before count, too: if DMA6
was used after DMA3, then DMA3 goes first the next time both start together. After a
reset, before any transfer, the highest channel number counts as the longest waiting.
So channels with the same priority that keep requesting take turns, with one block or
list node each: DMA2, DMA3 and DMA5 each get every third turn. The current order can
be read from [1F8010F8h](#1f8010f8h-dma-arbitration-state-r).<br/>
A SyncMode=0 transfer that has begun goes on to its end, and no other channel
gets a turn before that, not even a higher-priority one. This holds whether or not
chopping is on: chopping yields the bus to the CPU in its gaps, never to another
DMA channel.<br/>
The CPU priority in bits 28-30 does nothing: whatever its value, a transfer
stalls the CPU as described in [CPU Operation during DMA](#cpu-operation-during-dma).<br/>
A channel started while its Master Enable is off waits, and begins when the
enable bit is set.<br/>
A higher-priority channel that never drops its request keeps every
lower-priority one off the bus until it finishes. A DMA2 linked list of empty
nodes (the GPU requests all the time) at a higher priority keeps DMA1, DMA3 and
DMA6 out for its whole length, and DMA4 gets one block in. Chopping does not
help: a chopped DMA3 or DMA5 transfer started beside such a list moves nothing
until the list has ended. Most transfers do drop the
request, which lets the others in: during a SyncMode 1 upload to the GPU the
request is mostly off while the GPU FIFO is full, and DMA6 then runs to
completion between two DMA2 blocks even when DMA2 has the higher priority, after
which DMA2 resumes.<br/>

#### 1F8010F4h - DICR - DMA Interrupt Register (R/W)
```
  0-6   Controls channel 0-6 completion interrupts in bits 24-30.
        When 0, an interrupt only occurs when the entire transfer completes.
        When 1, interrupts can occur for every slice and linked-list transfer.
        No effect if the interrupt is masked by bits 16-22.
        Bit 6 always reads 0 (DMA6 has neither slices nor list nodes).
  7-14  Unused (always zero)
  15    Bus error flag. Raised when transferring to/from an address outside of the
        RAM window of DRAM_CTRL (1F801060h). Forces bit 31. (R/W)
  16-22 Channel 0-6 interrupt mask. If enabled, channels cause interrupts as per bits 0-6.
  23    Master channel interrupt enable.
  24-30 Channel 0-6 interrupt flags. (R, write 1 to reset)
  31    Master interrupt flag (R)
```
IRQ flags in bit (24+n) are set upon DMAn completion, but only if bit (16+n) is
enabled at that moment. This is unlike the interrupt flags in I_STAT, which are
always set regardless of whether the respective IRQ is masked. Bit 23 is not
needed for the flag, it only affects bit 31. Enabling bit (16+n) after
completion does not set the flag.<br/>
Bit 31 is a simple readonly flag that is recalculated on every write to DICR:<br/>
```
  IF b15=1 OR (b23=1 AND b(24-30)>0) THEN b31=1 ELSE b31=0
```
Note that the per-channel enable bits (b16-22) do not factor into the bit 31
calculation. They only gate whether a DMA completion sets the corresponding flag
bit (b24-30). Once a flag bit is set, it contributes to the master flag
regardless of whether the channel enable is still on. Flag bits persist until
explicitly acknowledged by writing 1 to them.<br/>
Upon 0-to-1 transition of Bit 31, the IRQ3 flag in I\_STAT gets set. That
includes transitions caused by writing 1 to bit 15.<br/>
Bits 24-30 are acknowledged (reset to zero) when writing a "1" to those bits (and
additionally, IRQ3 must be acknowledged via I\_STAT).<br/>

#### 1F8010F8h - DMA arbitration state (R)
```
  0-2   Rank of DMA0  (0=Served most recently, 6=Longest ago)
  3-5   Rank of DMA1
  6-8   Rank of DMA2
  9-11  Rank of DMA3
  12-14 Rank of DMA4
  15-17 Rank of DMA5
  18-20 Rank of DMA6
  21-23 Rank of the CPU (always 7)
  24    Who is ahead: 0=DMA6, 1=CPU
  25    Who is ahead: 0=Winner of bit 26, 1=Winner of bit 24
  26    Who is ahead: 0=DMA4, 1=DMA5
  27    Who is ahead: 0=Winner of bit 29, 1=Winner of bit 25
  28    Who is ahead: 0=DMA2, 1=DMA3
  29    Who is ahead: 0=Winner of bit 30, 1=Winner of bit 28
  30    Who is ahead: 0=DMA0, 1=DMA1
  31    Unused (always zero)
```
The ranks decide between channels that have the same priority in DPCR: the higher
rank goes first. When a channel is served, its rank becomes 0, and all ranks that
were lower than its old rank go up by one. After a reset, before any transfer, the
rank of each channel is its number, and the register reads 0BFAC688h.<br/>
In bits 24-30, the lower priority number of DPCR is ahead, and the higher rank if
the numbers are the same. This includes channels that are disabled or not
requesting, as long as no transfer is running.<br/>
One sequence, the same on every console tried:
```
  transfer          bits 0-23 afterwards
  (after boot)      FAC688h
  DMA6              E358D1h
  DMA2              E7581Ah
  DMA6              E3585Ah
  DMA4              E70AA3h
  DMA6              E31AA3h
  DMA0              E72AE0h
  DMA2              EB3A21h
  DMA6              E33A62h
  DMA2              E73A22h
```
A second transfer on the same channel right after the first leaves the value as
it is.<br/>
While idle, bits 24-31 read 0Bh with the usual DPCR value of 07654321h. With the
same priority for all channels they depend on the ranks (7Fh after a reset). During
a transfer, they show the channel that has the bus: 23h for DMA2, 0Ah for DMA6, 09h
for DMA4, and 03h for DMA0. In the gaps of a chopped DMA2 transfer, some reads give
0Bh, and they return to 0Bh one read
after D2\_CHCR bit 24 clears. A DMA6 transfer or an
unchopped DMA2 SyncMode 0 transfer cannot be sampled mid-way, because the CPU
waits on its bus read until the transfer is done.<br/>

#### 1F8010FCh - unknown (R)
Holds a fixed value that differs between consoles and that no transfer on
DMA0, DMA2, DMA4 or DMA6 changes: 00000000h, 00008004h and 00FFFFFFh on three
different consoles. It is not the OTC fill value, which is 00FFFFFFh on all of
them. The 00FFFFF7h listed here before has not been seen.<br/>

#### Commonly used DMA Control Register values for starting DMA transfers
```
  DMA0 MDEC.IN  01000201h (always)
  DMA1 MDEC.OUT 01000200h (always)
  DMA2 GPU      01000200h (VramRead), 01000201h (VramWrite), 01000401h (List)
  DMA3 CDROM    11000000h (normal), 11400100h (chopped, used by CdGetSector2)
  DMA4 SPU      01000201h (write), 01000200h (read, rarely used)
  DMA5 PIO      11150100h (System 573 ATAPI read), ? (System 573 ATAPI write)
  DMA6 OTC      11000002h (always)
```
Sony's library uses the values listed for DMA0-4 and DMA6. No other start values
have been found in retail games for these channels, but not all games have been
checked.<br/>

#### Linked List DMA
GPU commands are usually sent from RAM to GP0 using DMA2 in linked list mode. In
this mode, the DMA controller transfers words in "nodes", with the first node
starting at the address indicated by D2_MADR.<br/>
Each node is composed of a header word (the very first word in the node) and
some extra words to be DMA'd before moving on to the next node. The node header
is formatted like this:<br/>

```
  0-23  NPTR  Address of the next node (or end marker)
  24-31 DC    Number of extra words to transfer for this node
```

The transfer is stopped once an end marker is reached, or an error occurs. The
normal end marker is when all bits of the address are set, aka FFFFFFh. The error
is raised for any other address outside of the RAM window that DRAM_CTRL
(1F801060h) sets, and D2\_MADR then holds that address:
```
  Window  First address with an error  200000h        50506Ah
  2MB     200000h                      error          error
  4MB     400000h                      mirror of 0h   error
  8MB     800000h                      mirror of 0h   mirror of 105068h
```
The mirrors are those of a console with 2MB of RAM. If a node starts inside the window
and goes on past its end, the words before the end are still sent, and D2\_MADR holds
the address of the next node. DMA2 in SyncMode 1, DMA3, DMA5 and DMA6 stop at the end of a
2MB window with the same error.<br/>
On a console with its default memory settings, any address above 8MB is invalid,
so it is possible to stop a transfer by toggling the high bit to 1. This will
trigger a DMA error, reflected in the DICR register. Some games might use
this to end a DMA chain instead of the normal FFFFFFh marker, which can't work
when the memory settings of the console are set to 16MB (DRAM_CTRL bits 8-11 all
set): the DMA then takes 800000h as the address of another node and raises no
error. On consoles without RAM there, the node usually reads as FFFFFFFFh from the
open bus. The DMA then sends 255 words of FFFFFFFFh to the GPU, which can fill an
image transfer that is still waiting for data, and ends the list normally, with
D2\_MADR at FFFFFFh. The GPU can lose some of these words, as with any node this long:
a v0 GPU took 223 of them. Do not rely on this way to end a list: in some runs more
than 255 words arrived, or words other than FFFFFFFFh. Probably some bits of the header
read 0 then, and the list went on at another node.<br/>
While the list runs, D2_MADR holds the address of the next node to fetch. The
DMA reads a node header only when the GPU is not holding its DMA request and at
most one word is queued in the GP0 FIFO; see
[GP0 write FIFO](../gpu/i-o-ports-dma-channels-commands-vram.md#gp0-write-fifo).<br/>
If a node ends inside a polygon or line command, the list stops there for good,
with D2_MADR at the next node. GP1(01h) with CHCR still busy resumes it from
D2_MADR; clearing CHCR first leaves it stopped. While a VRAM-to-CPU transfer is
pending, the next node is fetched only while nothing is queued (GP1(04h)=2), or
while the FIFO is not full (GP1(04h)=1).<br/>
Clearing D2_CHCR bit 24 stops the list at a node boundary, and D2_MADR is then
the address to resume from (Chrono Cross stops and resumes its main list this
way). Writing 01000401h to D2_CHCR is enough to resume; no node is lost or sent
twice. While the GPU draws, a stop does not land between a 1-word node and the
node after it: the DMA sends the two as one burst. Around the moment the GPU
releases the request (a quad's first triangle finishing, or the GPU taking
queued words after a command) a stop can land between them for some 20 to 200
cycles. A stop does not cut a multi-word node short (tested with nodes of 15
and 64 words on SCPH-1000, SCPH-5501 and SCPH-7001).<br/>
Clear bit 24 alone and keep the rest of the value, that is, write 00000401h.
Writing 0 can corrupt RAM, see
[Stopping a running transfer](#stopping-a-running-transfer).<br/>

#### Stopping a running transfer
Clearing D#\_CHCR bit 24 does not cancel a block or list node that is about to
begin at that moment (seen when sending to the device: blocks on DMA0, DMA2 and
DMA4, nodes on DMA2). That unit is still transferred, under the CHCR value just
written. With the direction
and SyncMode bits kept, it is one more block or node, sent as usual. With 0
written, it becomes a SyncMode=0 transfer from the device to RAM: it overwrites
RAM from the current D#\_MADR on, with the number of words that SyncMode=0 takes
from bits 0-15 of D#\_BCR. After a linked list started with D2_BCR=0, that is
10000h words, or 256 Kbytes.<br/>
```
  CHCR was     written    unit that was about to begin
  01000401h    00000401h  one more node sent
  01000401h    00000400h  one more node sent, despite the direction bit
  01000401h    00000000h  BCR.0-15 words of RAM overwritten (0=10000h)
  01000201h    00000201h  one more block sent
  01000201h    00000000h  one block of RAM overwritten
```
Seen on SCPH-1000, SCPH-5501 and SCPH-7001. The words written were 00000000h on
DMA0 and FFFFFFFFh on DMA4 and DMA2 (another value on DMA2 on SCPH-1000). On
DMA2, in a sweep of delays between start and stop, 0
overwrote RAM in about one stop in 10 to 15 on a running list of 15-word nodes,
and in half of them or more when a load from RAM followed the write within a few
instructions.<br/>

#### DMA Transfer Rates
```
  DMA0 MDEC.IN     1 clk/word   ;0110h clks per 100h words ;\plus whatever
  DMA1 MDEC.OUT    1 clk/word   ;0110h clks per 100h words ;/decompression time
  DMA2 GPU         1 clk/word   ;0110h clks per 100h words ;-plus ...
  DMA3 CDROM/BIOS  24 clks/word ;1800h clks per 100h words ;\plus single/double
  DMA3 CDROM/GAMES 32 clks/word ;2000h clks per 100h words ;/speed sector rate
  DMA4 SPU         4 clks/word  ;0420h clks per 100h words ;-plus ...
  DMA5 PIO         20 clks/word ;1400h clks per 100h words ;-arcade only
  DMA6 OTC         1 clk/word   ;0110h clks per 100h words ;-plus nothing
```
MDEC decompression takes 512 clks per 8x8 block at every output depth, so 3072
clks per colour macroblock; see [MDEC timing](../cpu/mdec/macroblockdecodermdec.md#timing).<br/>
For the time the GPU takes to draw primitives and to move data to and from VRAM,
see [Drawing Timings](../gpu/drawing-timings.md). On v2 GPUs VRAM reads and writes by DMA
take up to about 2% longer while lines are displayed, depending on the horizontal screen
resolution. On the v0 GPU they do not.<br/>
For the CDROM, the values that the BIOS sets at boot give 24 clks. Most games use
Sony's CDROM library, which changes them: CdGetSector sets DEV5=00020943h and
COM\_DELAY=00001323h, and CdGetSector2 sets DEV5=21020843h and COM\_DELAY=00001325h.
CdGetSector2 also uses chopping (D3\_CHCR=11400100h, one word and then 16 clks for the
CPU), which makes 33 clks/word out of 12. The rate depends on DEV5 and
COM\_DELAY:<br/>
```
  DEV5=00020843h, COM_DELAY=00031125h, 00001325h or 0000132Ch   24 clks/word
  DEV5=00020943h, COM_DELAY=00031125h or 00001325h              40 clks/word
  DEV5=00020943h, COM_DELAY=00001323h                           32 clks/word
  DEV5=21020843h, COM_DELAY=00031125h, 00001323h or 00001325h   12 clks/word
  DEV5=00020943h, COM_DELAY=0000132Ch                           68 clks/word
```
The BIOS writes the values of the last line when it reads sectors, see
[COM\_DELAY](memorycontrol.md).<br/>
SPU DMA bus time depends on the [DMA timing override](memorycontrol.md) in
DEV4's Delay/Size register. With the BIOS value 200931E1h a 16-word block holds
/CS for 67 clks writing to the SPU and 64 reading from it (4 clks/word). With
override value N (bits 24-27) it is 2*(N+2) clks/word. With bit 29 cleared
(000931E1h) the normal write and read delays apply: 227 clks per 16 words
writing, 639 reading. That is the bus side only: after a 16-word block the SPU
raises its DMA request again only 940 to 1165 clks later, in both directions and
whatever the bus timing.<br/>
PIO is only used on some arcade systems (and configured with different timings).
The 20 clks are for the value that the BIOS sets, DEV0=0013243Fh (8bit bus). With a
16bit bus (0013343Fh) it is 10 clks/word, and 12 clks/word with an 8bit bus and the
DMA timing override set to 1 (2113243Fh).<br/>
A DMA0 or DMA1 block of 20h words keeps the bus for 33 clks or a little more.<br/>
OTC is just writing to RAM without extra overhead.<br/>
CDROM/SPU/PIO timings can be configured via Memory Control registers.<br/>

#### DRAM Hyper Page mode
DMA is using DRAM Hyper Page mode, allowing it to access DRAM rows at 1 clock
cycle per word. Effectively, that is around 17 clks per 16 words, due to
required row address loading, probably plus some further minimal overhead due to
refresh cycles. This makes DMA much faster than CPU memory accesses: CPU DRAM
access takes 1 opcode cycle plus 6 waitstates, ie. 7 cycles in total.<br/>

#### CPU Operation during DMA
CPU is running during DMA within very strict rules. It can be kept running when
accessing only cache, scratchpad, COP0 and GTE.<br/>
It can also make use of the 4 entry Write queue for both RAM and I/O registers,
see:<br/>
[Write queue](memorymap.md#write-queue)<br/>
Any read access from RAM or I/O registers or filling more than 4 entries into
the write queue will stall the CPU until the DMA is finished. For a read, the
stall happens when an opcode uses the loaded value; a load whose result is not
used does not stall the opcodes after it.<br/>
A DMA6 transfer takes a few cycles to start after the CHCR write that starts
it: an I/O read issued within 3 cycles of that write still goes through first,
and the next RAM read waits for the whole transfer.<br/>
Additionally, the CPU operation resumes during periods when DMA gets
interrupted, ie. after SyncMode 1 blocks, after SyncMode 2 list entries, or in
SyncMode 0 with Chopping enabled.<br/>
With Chopping, the channel alternates between moving 1 << N words (CHCR bits
16-18), at one cycle per word, and leaving the bus to the CPU for 1 << N cycles
(bits 20-22), plus an overhead of about 6 to 7 cycles per chunk, for 4-word and
16-word chunks alike. A 1024-word RAM to GPU transfer that takes about 1100 cycles
as a plain burst takes about 3700 with 4-word / 4-cycle windows and about 19000
with 4-word / 64-cycle windows, so the CPU time gained costs transfer time.
DMA6 cannot chop: its CHCR does not store bits 8 and 16-22.<br/>

#### Address Bus during DMA
DMA transfers to the GPU and MDEC, and DMA6, do not touch A0..A23: the
address of the last CPU access to the external bus stays there. The other
channels put a fixed address on the bus for the whole transfer, in either
direction. It stays the same across words and across the 8bit or 16bit units
of a word, where a CPU access steps A0..A1:
```
  DMA3 CDROM  1F801802h  (writes too, not the 1F801801h WRDATA port)
  DMA4 SPU    1F801DB0h  (not the 1F801DA8h data port)
  DMA5 PIO    The DEV0 base address, all bits, see 1F801000h
```
<br/>

#### PS2 IOP DMA
The PS2's IOP has an extended DMA unit with more channels, new control registers
and an additional chain mode (SyncMode=3). For more details, see:<br/>
[ps2tek - IOP DMA](https://psi-rockin.github.io/ps2tek/#iopdma)<br/>
